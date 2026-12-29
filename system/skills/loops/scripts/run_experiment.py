#!/usr/bin/env python3
from __future__ import annotations

import argparse
import configparser
import hashlib
import math
import os
import re
import signal
import subprocess
import sys
from pathlib import Path


class ExperimentError(Exception):
    pass


def run(cmd: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=str(cwd), check=check, text=True, capture_output=True)


def read_config(path: Path) -> dict[str, str]:
    text = "[experiment]\n" + path.read_text(encoding="utf-8")
    parser = configparser.ConfigParser(interpolation=None)
    parser.read_string(text)
    data = {key: value.strip() for key, value in parser["experiment"].items()}
    for required in ("target", "evaluate_cmd", "metric", "metric_direction"):
        if required not in data or not data[required]:
            raise ExperimentError(f"missing config value: {required}")
    if data["metric_direction"] not in {"lower", "higher"}:
        raise ExperimentError("metric_direction must be lower or higher")
    return data


def current_branch(root: Path) -> str:
    result = run(["git", "branch", "--show-current"], root)
    return result.stdout.strip()


def ensure_safe_branch(root: Path, experiment: str) -> None:
    branch = current_branch(root)
    expected = f"autoresearch/{experiment}"
    if branch != expected:
        raise ExperimentError(f"refusing to run on branch `{branch}`; expected `{expected}`")


def parse_metric(output: str, metric: str) -> float:
    values = re.findall(rf"(?<!\S){re.escape(metric)}\s*[:=]\s*(\S+)", output)
    if len(values) != 1:
        raise ExperimentError(f"expected exactly one metric `{metric}`")
    value = float(values[0])
    if not math.isfinite(value):
        raise ExperimentError("metric must be finite")
    return value


def best_metric(results: Path, direction: str) -> float | None:
    if not results.exists():
        return None
    best: float | None = None
    for line in results.read_text(encoding="utf-8").splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) < 3 or parts[2] not in {"keep", "baseline"}:
            continue
        try:
            metric = float(parts[1])
        except ValueError:
            continue
        if not math.isfinite(metric):
            continue
        if best is None:
            best = metric
        elif direction == "lower" and metric < best:
            best = metric
        elif direction == "higher" and metric > best:
            best = metric
    return best


def is_improvement(value: float, best: float | None, direction: str) -> bool:
    if best is None:
        return True
    return value < best if direction == "lower" else value > best


def append_result(results: Path, candidate: str, metric: str, status: str, description: str) -> None:
    if results.is_symlink() or (results.exists() and (not results.is_file() or results.stat().st_nlink != 1)):
        raise ExperimentError("results must be a private regular file")
    with results.open("a", encoding="utf-8") as handle:
        if handle.tell() == 0:
            handle.write("candidate\tmetric\tstatus\tdescription\n")
        handle.write(f"{candidate}\t{metric}\t{status}\t{' '.join(description.split())}\n")


def evaluate(command: str, root: Path, timeout: int) -> str:
    # The host must approve the exact evaluator. Keep its process group bounded.
    process = subprocess.Popen(command, cwd=root, shell=True, text=True, start_new_session=True,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        output, _ = process.communicate(timeout=timeout)
    except (subprocess.TimeoutExpired, KeyboardInterrupt):
        try:
            if hasattr(os, "killpg"):
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
        except ProcessLookupError:
            pass
        process.wait()
        process.stdout.close()
        raise
    if process.returncode:
        raise ExperimentError("evaluator failed")
    return output


def run_single(root: Path, experiment: str, description: str, timeout: int = 300) -> int:
    if not re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_-]+", experiment) or timeout <= 0:
        raise ExperimentError("supply a domain/name and a positive remaining timeout")
    exp_dir = root / ".autoresearch" / experiment
    config_path = exp_dir / "config.cfg"
    results = exp_dir / "results.tsv"
    if not config_path.is_file() or config_path.resolve() != config_path:
        raise ExperimentError(f"experiment config not found: {config_path}")
    if results.is_symlink() or (results.exists() and not results.is_file()):
        raise ExperimentError("unsafe results path")
    ensure_safe_branch(root, experiment)
    config = read_config(config_path)
    target = root / config["target"]
    if not target.is_file() or target.resolve() != target or not target.is_relative_to(root):
        raise ExperimentError(f"target not found: {target}")

    diff = run(["git", "diff", "--name-only", "HEAD"], root).stdout.splitlines()
    if config["target"] not in diff:
        raise ExperimentError(f"target `{config['target']}` has no working-tree changes to evaluate")
    unsafe = [path for path in diff if path != config["target"]]
    if unsafe:
        raise ExperimentError(f"refusing to evaluate unrelated changed files: {', '.join(unsafe)}")

    candidate = hashlib.sha256(target.read_bytes()).hexdigest()
    config_bytes = config_path.read_bytes()
    best = best_metric(results, config["metric_direction"])
    try:
        value = parse_metric(evaluate(config["evaluate_cmd"], root, timeout), config["metric"])
        status = "keep" if is_improvement(value, best, config["metric_direction"]) else "discard"
    except (ExperimentError, ValueError, subprocess.TimeoutExpired):
        value, status = None, "crash"
    ensure_safe_branch(root, experiment)
    if (target.resolve() != target or hashlib.sha256(target.read_bytes()).hexdigest() != candidate
            or config_path.resolve() != config_path or config_path.read_bytes() != config_bytes):
        raise ExperimentError("target or configuration changed during evaluation; inspect before resuming")
    append_result(results, candidate, str(value), status, description)
    print(f"{status.upper()} {config['metric']}={value} candidate={candidate} (decision only)")
    return {"keep": 0, "discard": 1, "crash": 2}[status]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run one safe autoresearch experiment evaluation.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--single", action="store_true", help="Evaluate one change without committing or reverting it")
    parser.add_argument("--timeout-seconds", type=int, default=300, help="Positive remaining evaluation time")
    parser.add_argument("--description", default="single change")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if not args.single:
            raise ExperimentError("only --single is currently supported")
        return run_single(Path(args.root).resolve(), args.experiment, args.description, args.timeout_seconds)
    except (ExperimentError, subprocess.CalledProcessError, configparser.Error, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
