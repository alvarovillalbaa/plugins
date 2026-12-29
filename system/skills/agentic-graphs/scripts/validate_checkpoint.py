#!/usr/bin/env python3
"""Replay a private, selected Work Graph episode without executing any node."""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

from validate_graph import _reject_constant, _strict_object, validate


def require(condition, message):
    if not condition:
        raise ValueError(message)


def label(value):
    return isinstance(value, str) and value and value == value.strip()


def fields(record, expected):
    require(isinstance(record, dict) and record.keys() == set(expected.split()),
            f"expected exactly these fields: {expected}")


def counters(values):
    fields(values, "runs seconds cost")
    require(all(type(v) is int and v >= 0 for v in values.values()),
            "counters must be non-negative integers")


def check_graph(graph):
    errors = validate(graph)
    if errors:
        raise ValueError(errors[0])


def affected_nodes(nodes, root):
    affected = {root}
    while True:
        downstream = {key for key, node in nodes.items() if affected.intersection(node["dependencies"])}
        if downstream <= affected:
            return affected
        affected.update(downstream)


def replay(record, previous=None):
    """Derive versions, spent limits and current state from an immutable plan and journal."""
    fields(record, "work_id definition_version event_id plan excluded limits carried events")
    if previous is not None:
        replay(previous)
        require(all(previous[key] == record[key] for key in previous if key != "events"),
                "the work identity, plan, limits and selection must remain unchanged")
        require(isinstance(record["events"], list) and
                record["events"][:len(previous["events"])] == previous["events"],
                "prior events must remain an unchanged prefix")
    require(all(label(record[k]) for k in ("work_id", "definition_version", "event_id")),
            "missing work, definition or event identity")
    graph = copy.deepcopy(record["plan"])
    check_graph(graph)
    require(graph["status"] == "planned" and not graph["revisions"],
            "start with a selected, planned v1 episode")
    nodes = {n["id"]: n for n in graph["nodes"]}
    for key, node in nodes.items():
        require(label(key) and all(label(d) for d in node["dependencies"]), "use canonical node IDs")
        require(not node["retry_count"] and not any(node["acceptance_results"])
                and node["handoff"] is None, "plan cannot contain prior attempts")
    excluded = record["excluded"]
    require(isinstance(excluded, dict) and not nodes.keys() & excluded.keys()
            and all(label(k) and label(v) for k, v in excluded.items()),
            "give reasons for excluded routes and keep them out of the selected plan")
    limits = record["limits"]
    counters(limits)
    counters(record["carried"])
    spent = record["carried"].copy()
    require(all(spent[k] <= limits[k] for k in limits), "carried budget exceeds limit")
    require(isinstance(record["events"], list), "events must be an array")
    accepted, effects, unknown, retry_keys = {}, {}, set(), {}
    seen_effects = set()
    attempts = {key: 0 for key in nodes}
    # Each successful handoff is identified by its immutable one-based event position.
    for position, event in enumerate(record["events"], 1):
        require(isinstance(event, dict), "expected an event object")
        kind = event.get("kind")
        base = "kind seconds cost "
        extra = {
            "start": "node inputs effect",
            "accept": "node results handoff",
            "reject": "node evidence",
            "unknown": "node evidence",
            "readback": "node evidence outcome",
            "invalidate": "node evidence",
            "finish": "inputs results verification",
        }
        require(isinstance(kind, str) and kind in extra, "unknown event kind")
        fields(event, base + extra[kind])
        for key in ("seconds", "cost"):
            require(type(event[key]) is int and spent[key] <= event[key] <= limits[key],
                    f"{key} must be cumulative and within budget")
            spent[key] = event[key]
        if "evidence" in event:
            require(label(event["evidence"]), "missing evidence reference")
        if "inputs" in event:
            require(isinstance(event["inputs"], dict) and
                    all(type(v) is int for v in event["inputs"].values()), "invalid input versions")
        if kind == "finish":
            require(graph["status"] != "complete" and event["inputs"] == accepted
                    and accepted.keys() == nodes.keys(), "finish requires all current results exactly once")
            graph.update(status="complete", global_acceptance_results=event["results"],
                         global_verification=event["verification"])
            check_graph(graph)
            current = {item for node in nodes.values() for item in node["handoff"]["verification_evidence"]}
            require(set(event["verification"]) <= current, "integration must cite current verification evidence")
            continue
        key = event["node"]
        require(label(key) and key in nodes, "unknown node")
        node = nodes[key]
        if kind == "invalidate":
            require(key in accepted, "only accepted evidence can be invalidated")
            affected = affected_nodes(nodes, key)
            for descendant in affected:
                target = nodes[descendant]
                require(target["status"] != "running", "reconcile affected attempts before reopening")
                accepted.pop(descendant, None)
                retry_keys.pop(descendant, None)
                target.update(status="planned", handoff=None,
                              acceptance_results=[False] * len(target["acceptance"]))
            graph.update(global_verification=[], global_acceptance_results=[False] * len(graph["global_acceptance"]))
        elif kind == "start":
            require(node["status"] in {"planned", "failed"}, "node is already accepted or in flight")
            require(spent["runs"] < limits["runs"] and spent["seconds"] < limits["seconds"]
                    and (limits["cost"] == 0 or spent["cost"] < limits["cost"]), "budget exhausted")
            deps = node["dependencies"]
            require(all(d in accepted for d in deps)
                    and event["inputs"] == {d: accepted[d] for d in deps}, "missing or stale join input")
            effect = event["effect"]
            require(label(effect), "missing intended effect")
            if key in retry_keys:
                require(retry_keys.pop(key) == effect, "retry must retain its effect key")
            else:
                require(effect not in seen_effects, "duplicate intended effect")
            seen_effects.add(effect)
            effects[key] = effect
            node.update(status="running", retry_count=attempts[key])
            attempts[key] += 1
            spent["runs"] += 1
        else:
            require(node["status"] == "running", "result requires a running attempt")
            if kind == "readback":
                require(key in unknown and event["outcome"] in ("applied", "absent"),
                        "readback requires an unknown effect and a definitive outcome")
                unknown.remove(key)
                if event["outcome"] == "absent":
                    node["status"] = "failed"
                    retry_keys[key] = effects[key]
            else:
                require(key not in unknown, "reconcile unknown effects before proceeding")
                if kind == "unknown":
                    unknown.add(key)
                elif kind == "reject":
                    node["status"] = "failed"
                else:
                    accepted[key] = position
                    node.update(status="complete", acceptance_results=event["results"], handoff=event["handoff"])
        graph["status"] = "running"
        check_graph(graph)

    return {"graph": graph, "versions": accepted, "unknown": sorted(unknown),
            "spent": spent, "remaining": {k: limits[k] - spent[k] for k in limits}}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_constant=_reject_constant,
                      object_pairs_hook=_strict_object)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("--previous", type=Path, help="trusted preceding checkpoint for continuity checks")
    args = parser.parse_args()
    try:
        result = replay(load(args.checkpoint), load(args.previous) if args.previous else None)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    result["status"] = result.pop("graph")["status"]
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
