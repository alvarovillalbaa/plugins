"""Generate an unapplied Git-byte privacy proposal and test synthetic fixtures.

The rejected first experiment remains in Git history and its original artifacts.
This program never edits the active classifier or its unit tests.
"""
import dataclasses
import datetime as dt
import difflib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[5]
SCRIPT = REPO / 'scripts/skillctl.py'

HELPER = '''def classify_owned_source_diff(relative: str, root: Path, base: str, head: str) -> Classification | None:
    """Classify only committed own-package AFS records and registered Cursor manifests.

    Source exceptions inspect both Git versions, including removed bytes. They
    never trust runtime aliases, copied tools, or unreadable/missing Git inputs.
    Other paths retain the existing classifier and its provenance checks.
    """
    names = {"BRAIN.md", "GAPS.md", "REFERENCES.md", "SOURCES.md"}
    parts = Path(relative).parts
    if Path(relative).is_absolute() or ".." in parts:
        return None
    manifests = {f"{department.name}/.cursor-plugin/plugin.json" for department in department_dirs(root)}
    if relative not in names and relative not in manifests:
        return None
    if root.resolve() != ROOT.resolve():
        return None
    if is_runtime_path(root) or ".agents" in root.parts or ".agents" in root.resolve().parts:
        return Classification(relative, "generated-runtime", "runtime copy is not the source owner")
    try:
        top = run(["git", "rev-parse", "--show-toplevel"], cwd=root).stdout.strip()
        origin = run(["git", "config", "--get", "remote.origin.url"], cwd=root).stdout.strip()
        # These exceptions belong to this source package, never a derived fork identity.
        source_repository = "alvarovillalbaa/plugins"
        origins = {f"https://github.com/{source_repository}", f"https://github.com/{source_repository}.git",
                   f"git@github.com:{source_repository}", f"git@github.com:{source_repository}.git",
                   f"ssh://git@github.com/{source_repository}", f"ssh://git@github.com/{source_repository}.git"}
        if Path(top).resolve() != root.resolve() or origin not in origins:
            return Classification(relative, "local-private", "source repository provenance does not match canonical owner")
        lexical = root.resolve() / relative
        if lexical.is_symlink() or lexical.resolve() != lexical:
            return Classification(relative, "local-private", "source alias is not an admitted regular path")
        if lexical.exists() and not lexical.is_file():
            return Classification(relative, "local-private", "source path is not a regular file")
    except (SkillctlError, OSError, ValueError, RuntimeError, subprocess.CalledProcessError):
        return Classification(relative, "local-private", "cannot verify source path identity")
    blocker = compared_source_blocker(relative, root, base, head, strict_text=True)
    if blocker:
        return Classification(relative, "local-private", blocker)
    return Classification(relative, "upstream-safe", "own-package source; both Git versions inspected")


def compared_source_blocker(relative: str, root: Path, base: str, head: str, strict_text: bool = False) -> str | None:
    """Inspect the bytes exported by both Git endpoints, including removals."""
    try:
        seen = False
        for ref in dict.fromkeys((base, head)):
            commit = run(["git", "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}"], cwd=root).stdout.strip()
            if not re.fullmatch(r"[0-9a-f]{40,64}", commit):
                raise ValueError("Invalid commit identity")
            entries = run(["git", "ls-tree", "-z", commit, "--", relative], cwd=root).stdout
            if not entries:
                continue
            entry, terminator, remainder = entries.partition("\\0")
            metadata, separator, name = entry.partition("\\t")
            fields = metadata.split()
            if not terminator or remainder or not separator or name != relative or len(fields) != 3:
                raise ValueError("Unexpected Git entry")
            mode, kind, oid = fields
            if not re.fullmatch(r"[0-9a-f]{40,64}", oid):
                raise ValueError("Invalid Git object identity")
            if not strict_text and mode == "160000" and kind == "commit":
                seen = True  # A gitlink exports its object id, not nested file bytes.
                continue
            modes = {"100644", "100755"} if strict_text else {"100644", "100755", "120000"}
            if mode not in modes or kind != "blob":
                raise ValueError("Unexpected Git source entry")
            raw = subprocess.run(["git", "cat-file", "blob", oid], cwd=str(root), check=True, capture_output=True).stdout
            text = raw.decode("utf-8", errors="strict" if strict_text else "ignore")
            if strict_text and "\\0" in text:
                raise ValueError("Source Git blob is not readable text")
            if any(re.search(pattern, text) for pattern in PRIVATE_PATTERNS):
                return "private signal in compared Git source bytes"
            seen = True
        if not seen:
            raise ValueError("No committed source bytes")
        return None
    except (SkillctlError, OSError, ValueError, UnicodeError, RuntimeError, subprocess.CalledProcessError):
        return "cannot verify compared source Git bytes"


'''


def write_new(path, value):
    with path.open('x') as output:
        if isinstance(value, str): output.write(value)
        else: json.dump(value, output, indent=2); output.write('\n')


def main():
    source = SCRIPT.read_text()
    anchor = 'def diff_classify(args: argparse.Namespace) -> int:'
    assert source.count(anchor) == 1
    candidate = source.replace(anchor, HELPER + anchor)
    before = '    classifications = [classify_path(root / file, root) for file in files]'
    after = '''    classifications = []
    for file in files:
        classification = classify_owned_source_diff(file, root, args.base, args.head)
        if classification is None:
            classification = classify_path(root / file, root)
            if classification.kind in {"upstream-safe", "personalization-template"}:
                blocker = compared_source_blocker(file, root, args.base, args.head)
                if blocker:
                    classification = Classification(file, "local-private", blocker)
        classifications.append(classification)'''
    assert candidate.count(before) == 1
    candidate = candidate.replace(before, after)
    enumeration = '    files.extend(git_changed_files(root, args.base, args.head))'
    assert candidate.count(enumeration) == 1
    candidate = candidate.replace(enumeration, '''    files.extend(run(["git", "diff", "--no-renames", "--name-only", args.base, args.head], cwd=root).stdout.splitlines())''')

    test_path = REPO / 'scripts/tests/test_skillctl.py'
    test_source = test_path.read_text()
    test_candidate = test_source
    if 'from unittest import mock' not in test_candidate:
        test_candidate = test_candidate.replace('import unittest\n', 'import unittest\nfrom unittest import mock\n', 1)
    test_anchor = '    def test_render_overlays_replaces_known_placeholders(self) -> None:'
    new_tests = '''    def test_owned_source_diff_blocks_runtime_roots_and_missing_git(self) -> None:
        for name in ("BRAIN.md", "GAPS.md", "REFERENCES.md", "SOURCES.md"):
            with self.subTest(name=name), mock.patch.object(skillctl, "ROOT", self.tmp):
                result = skillctl.classify_owned_source_diff(name, self.tmp, "missing-base", "missing-head")
                self.assertEqual(result.kind, "local-private")
        runtime = self.tmp / ".agents" / "runtime-support"
        runtime.mkdir(parents=True)
        with mock.patch.object(skillctl, "ROOT", runtime):
            result = skillctl.classify_owned_source_diff("SOURCES.md", runtime, "HEAD", "HEAD")
            self.assertEqual(result.kind, "generated-runtime")

    def test_owned_source_diff_does_not_admit_runtime_alias(self) -> None:
        runtime = self.tmp / ".cursor" / "cache" / "alias"
        runtime.parent.mkdir(parents=True)
        runtime.symlink_to(self.skill / "SKILL.md")
        with mock.patch.object(skillctl, "ROOT", self.tmp):
            result = skillctl.classify_owned_source_diff(str(runtime.relative_to(self.tmp)), self.tmp, "HEAD", "HEAD")
            result = result or skillctl.classify_path(runtime, self.tmp)
            self.assertEqual(result.kind, "generated-runtime")

    def test_owned_source_diff_rejects_symlinked_afs_record(self) -> None:
        (self.tmp / "SOURCES.md").symlink_to(self.skill / "SKILL.md")
        with mock.patch.object(skillctl, "ROOT", self.tmp):
            result = skillctl.classify_owned_source_diff("SOURCES.md", self.tmp, "HEAD", "HEAD")
            self.assertEqual(result.kind, "local-private")

    def test_owned_source_diff_scans_deleted_and_committed_git_bytes(self) -> None:
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.tmp), *args], stderr=subprocess.PIPE, text=True).strip()
        git("init")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.com")
        git("config", "commit.gpgsign", "false")
        git("remote", "add", "origin", "https://github.com/" + skillctl.CANONICAL_REPO + ".git")
        (self.tmp / "BRAIN.md").write_text("Public historical source\\n")
        (self.tmp / "SOURCES.md").write_text("api" + "_key: " + "x" * 24)
        git("add", "BRAIN.md", "SOURCES.md")
        git("commit", "-m", "synthetic source baseline")
        base = git("rev-parse", "HEAD")
        (self.tmp / "BRAIN.md").unlink()
        (self.tmp / "SOURCES.md").unlink()
        git("add", "-u")
        git("commit", "-m", "synthetic removed source bytes")
        head = git("rev-parse", "HEAD")
        (self.tmp / "SOURCES.md").write_text("Public working copy\\n")
        with mock.patch.object(skillctl, "ROOT", self.tmp):
            self.assertEqual(skillctl.classify_owned_source_diff("BRAIN.md", self.tmp, base, head).kind, "upstream-safe")
            self.assertEqual(skillctl.classify_owned_source_diff("SOURCES.md", self.tmp, base, head).kind, "local-private")
        (self.tmp / "SOURCES.md").write_text("api" + "_key: " + "x" * 24)
        git("add", "SOURCES.md")
        git("commit", "-m", "synthetic private committed head")
        private_head = git("rev-parse", "HEAD")
        (self.tmp / "SOURCES.md").write_text("Public working copy\\n")
        with mock.patch.object(skillctl, "ROOT", self.tmp):
            self.assertEqual(skillctl.classify_owned_source_diff("SOURCES.md", self.tmp, head, private_head).kind, "local-private")

    def test_diff_classifier_inspects_both_rename_endpoints(self) -> None:
        for old_name in ("BRAIN.md", "README.md"):
            with self.subTest(old_name=old_name):
                root = self.tmp / old_name.removesuffix(".md")
                root.mkdir()
                def git(*args):
                    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE, text=True).strip()
                git("init")
                git("config", "user.name", "Test")
                git("config", "user.email", "test@example.com")
                git("config", "commit.gpgsign", "false")
                git("config", "diff.renames", "true")
                git("remote", "add", "origin", "https://github.com/" + skillctl.CANONICAL_REPO + ".git")
                body = "Public source line\\n" * 100
                (root / old_name).write_text(body + "api" + "_key: " + "x" * 24)
                git("add", old_name)
                git("commit", "-m", "synthetic private rename source")
                base = git("rev-parse", "HEAD")
                git("mv", old_name, "SOURCES.md")
                (root / "SOURCES.md").write_text(body)
                git("add", "SOURCES.md")
                git("commit", "-m", "synthetic renamed public destination")
                head = git("rev-parse", "HEAD")
                self.assertTrue(git("diff", "--name-status", base, head).startswith("R"))
                args = skillctl.argparse.Namespace(root=str(root), file=[], base=base, head=head, fail_on_private=True)
                with mock.patch.object(skillctl, "ROOT", root), mock.patch("sys.stdout"), mock.patch("sys.stderr"):
                    self.assertEqual(skillctl.diff_classify(args), 1)

    def test_copied_source_tool_requires_canonical_repository_provenance(self) -> None:
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.tmp), *args], stderr=subprocess.PIPE, text=True).strip()
        git("init")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.com")
        git("config", "commit.gpgsign", "false")
        (self.tmp / "SOURCES.md").write_text("Unrelated project source record\\n")
        git("add", "SOURCES.md")
        git("commit", "-m", "synthetic unrelated project")
        for origin in (None, "https://github.com/other/project.git"):
            if origin:
                git("remote", "add", "origin", origin)
            with self.subTest(origin=origin), mock.patch.object(skillctl, "ROOT", self.tmp):
                result = skillctl.classify_owned_source_diff("SOURCES.md", self.tmp, "HEAD", "HEAD")
                self.assertEqual(result.kind, "local-private")

    def test_copied_cli_startup_does_not_trust_derived_repository_identity(self) -> None:
        root = self.tmp / "copied-source"
        scripts = root / "scripts"
        scripts.mkdir(parents=True)
        for name in ("skillctl.py", "generate_discovery_catalog.py", "component_graph.py", "project_installer.py", "runtime_context.py"):
            (scripts / name).write_bytes((Path(skillctl.__file__).parent / name).read_bytes())
        def git(*args):
            return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE, text=True).strip()
        git("init")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.com")
        git("config", "commit.gpgsign", "false")
        git("remote", "add", "origin", "https://github.com/other/project.git")
        (root / "SOURCES.md").write_text("Unrelated project source record\\n")
        git("add", "SOURCES.md")
        git("commit", "-m", "synthetic unrelated copied CLI")
        result = subprocess.run([sys.executable, "-B", "-E", str(scripts / "skillctl.py"),
                                 "diff-classify", "--root", str(root), "--base", "HEAD", "--head", "HEAD",
                                 "--file", "SOURCES.md", "--fail-on-private"], cwd=root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("SOURCES.md\\tlocal-private\\t", result.stdout)

'''
    assert test_candidate.count(test_anchor) == 1
    test_candidate = test_candidate.replace(test_anchor, new_tests + test_anchor)
    patch = ''.join(difflib.unified_diff(source.splitlines(keepends=True), candidate.splitlines(keepends=True),
                    fromfile='a/scripts/skillctl.py', tofile='b/scripts/skillctl.py', n=0))
    patch += ''.join(difflib.unified_diff(test_source.splitlines(keepends=True), test_candidate.splitlines(keepends=True),
                    fromfile='a/scripts/tests/test_skillctl.py', tofile='b/scripts/tests/test_skillctl.py', n=0))
    write_new(HERE / 'classifier-git-scope-proposal-v7.patch', patch)

    sys.path.insert(0, str(REPO / 'scripts'))
    module = types.ModuleType('proposed_git_classifier'); module.__file__ = str(SCRIPT)
    sys.modules[module.__name__] = module
    exec(compile(candidate, '<unapplied-git-classifier-proposal>', 'exec'), module.__dict__)
    unit_namespace = {'unittest': unittest, 'mock': mock, 'skillctl': module, 'Path': Path, 'sys': sys,
                      'subprocess': subprocess, 'tempfile': tempfile}
    unit_source = '''class ProposedClassifierTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="proposed-classifier-unit-")
        self.tmp = Path(self.temporary.name)
        self.skill = self.tmp / "engineering/skills/fixture"
        self.skill.mkdir(parents=True)
        (self.skill / "SKILL.md").write_text("Public fixture")
    def tearDown(self):
        self.temporary.cleanup()
''' + new_tests
    exec(compile(unit_source, '<proposed-classifier-unit-fixtures>', 'exec'), unit_namespace)
    unit_stream = io.StringIO()
    with tempfile.TemporaryDirectory(prefix='classifier-candidate-source-') as temporary_source:
        candidate_directory = Path(temporary_source)
        (candidate_directory / 'skillctl.py').write_text(candidate)
        for name in ('generate_discovery_catalog.py', 'component_graph.py', 'project_installer.py', 'runtime_context.py'):
            (candidate_directory / name).write_bytes((SCRIPT.parent / name).read_bytes())
        with mock.patch.object(module, '__file__', str(candidate_directory / 'skillctl.py')):
            unit_result = unittest.TextTestRunner(stream=unit_stream, verbosity=1).run(
                unittest.defaultTestLoader.loadTestsFromTestCase(unit_namespace['ProposedClassifierTests']))
    assert unit_result.wasSuccessful(), unit_stream.getvalue()
    cases = []
    names = ['BRAIN.md', 'GAPS.md', 'REFERENCES.md', 'SOURCES.md']
    secret = 'api' + '_key: ' + 'x' * 24

    def git(root, *args):
        return subprocess.check_output(['git', '-C', str(root), *args], stderr=subprocess.PIPE, text=True).strip()

    def init(root):
        root.mkdir(); git(root, 'init'); git(root, 'config', 'user.name', 'Test')
        git(root, 'config', 'user.email', 'test@example.com'); git(root, 'config', 'commit.gpgsign', 'false')
        git(root, 'remote', 'add', 'origin', 'https://github.com/' + module.CANONICAL_REPO + '.git')

    def commit(root, title):
        git(root, 'add', '.'); git(root, 'commit', '--allow-empty', '-m', title)
        return git(root, 'rev-parse', 'HEAD')

    def check(root, relative, base, head, expected, label):
        result = module.classify_owned_source_diff(relative, root, base, head) or module.classify_path(root / relative, root)
        assert result.kind == expected, (label, expected, result.kind)
        cases.append({'case': label, 'path': relative, 'expected': expected, 'observed': result.kind})

    with tempfile.TemporaryDirectory(prefix='classifier-git-proposal-') as temporary:
        parent = Path(temporary); root = parent / 'source'; init(root); module.ROOT = root
        for name in names: (root / name).write_text('Public source contract\n')
        (root / 'AGENTS.md').write_text('Public source guidance\n')
        for department in ['system', 'engineering']:
            d = root / department; d.mkdir(); (d / 'profile.yaml').write_text('slug: ' + department)
            for client in ['.claude-plugin', '.cursor-plugin']:
                (d / client).mkdir(); (d / client / 'plugin.json').write_text('{}')
        base = commit(root, 'public source fixture')
        (root / 'BRAIN.md').unlink(); (root / 'SOURCES.md').write_text('Updated public source contract\n')
        head = commit(root, 'public migration fixture')
        for name in names: check(root, name, base, head, 'upstream-safe', 'public-base-and-head')
        for department in ['system', 'engineering']:
            check(root, department + '/.cursor-plugin/plugin.json', base, head, 'upstream-safe', 'registered-cursor-source')
        alias = root / '.cursor/cache/alias'; alias.parent.mkdir(parents=True)
        alias.symlink_to(root / 'engineering/.cursor-plugin/plugin.json')
        check(root, '.cursor/cache/alias', base, head, 'generated-runtime', 'runtime-symlink-alias')
        (root / 'SOURCES.md').unlink(); (root / 'SOURCES.md').symlink_to(root / 'AGENTS.md')
        check(root, 'SOURCES.md', base, head, 'local-private', 'source-record-symlink')
        (root / 'SOURCES.md').unlink()
        for name in names: (root / name).write_text(secret)
        private_base = commit(root, 'synthetic private source fixture')
        for name in names: (root / name).unlink()
        private_head = commit(root, 'synthetic removed private bytes')
        for name in names:
            check(root, name, private_base, private_head, 'local-private', 'deleted-private-Git-bytes')
            (root / name).write_text('Worktree does not expose committed content\n')
            check(root, name, private_base, private_head, 'local-private', 'worktree-cannot-hide-private-base')
        for name in names: (root / name).write_text('Public worktree\n')
        original_subprocess = module.subprocess.run
        def unreadable(args, *a, **kw):
            if args[:3] == ['git', 'cat-file', 'blob']: raise module.SkillctlError('Synthetic unreadable Git object')
            return original_subprocess(args, *a, **kw)
        with mock.patch.object(module.subprocess, 'run', side_effect=unreadable):
            check(root, 'SOURCES.md', base, head, 'local-private', 'unreadable-Git-object')
        check(root, 'SOURCES.md', 'missing-ref', head, 'local-private', 'invalid-Git-ref')
        project = parent / 'project'; project.mkdir()
        for name in names:
            (project / name).write_text('Private project context\n')
            check(project, name, base, head, 'local-private', 'unowned-project-record')
        for relative in ['.agents/runtime-support', '.codex/skills/copy', '.cursor/cache']:
            copied = parent / relative; copied.mkdir(parents=True); module.ROOT = copied
            (copied / 'SOURCES.md').write_text('Copied source text\n')
            check(copied, 'SOURCES.md', 'HEAD', 'HEAD', 'generated-runtime', 'runtime-copy-root')
        empty = parent / 'empty'; init(empty); module.ROOT = empty
        empty_head = commit(empty, 'empty fixture')
        check(empty, 'SOURCES.md', empty_head, empty_head, 'local-private', 'missing-both-Git-entries')
        module.ROOT = root
        manifest = root / 'engineering/.cursor-plugin/plugin.json'; manifest.write_text(secret)
        secret_head = commit(root, 'synthetic private cursor bytes'); manifest.write_text('{}')
        check(root, 'engineering/.cursor-plugin/plugin.json', head, secret_head, 'local-private', 'private-cursor-head-hidden-by-worktree')
        module.ROOT = REPO

    paths = subprocess.check_output(['git', '-C', str(REPO), 'diff', '--no-renames', '--name-only',
             '4ae3173eda48bb58e5ed5cc7eebc4fc2eebfdbb9', 'HEAD'], text=True).splitlines()
    actual = []
    for name in paths:
        classification = module.classify_owned_source_diff(name, REPO, '4ae3173eda48bb58e5ed5cc7eebc4fc2eebfdbb9', 'HEAD')
        if classification is None:
            classification = module.classify_path(REPO / name, REPO)
            if classification.kind in {'upstream-safe', 'personalization-template'}:
                blocker = module.compared_source_blocker(name, REPO, '4ae3173eda48bb58e5ed5cc7eebc4fc2eebfdbb9', 'HEAD')
                if blocker: classification = module.Classification(name, 'local-private', blocker)
        actual.append(dataclasses.asdict(classification))
    assert all(row['kind'] not in {'local-private', 'generated-runtime'} for row in actual)
    assert SCRIPT.read_text() == source and test_path.read_text() == test_source
    record = {'at': dt.datetime.now(dt.timezone.utc).isoformat(), 'proposal_applied': False,
              'active_script_sha256': hashlib.sha256(source.encode()).hexdigest(),
              'active_tests_sha256': hashlib.sha256(test_source.encode()).hexdigest(),
              'proposed_script_sha256': hashlib.sha256(candidate.encode()).hexdigest(),
              'patch_sha256': hashlib.sha256(patch.encode()).hexdigest(), 'patch_context_lines': 0,
              'application_requires_unidiff_zero_and_exact_input_hashes': True,
              'synthetic_cases': cases, 'actual_reviewed_source_changes': actual,
              'proposed_unit_methods_passed': unit_result.testsRun,
              'active_script_and_tests_unchanged': True,
              'method': 'Candidate executed in memory and disposable source fixtures, including fresh copied CLI startup; base/head Git blobs inspected using task-owned temporary Git fixtures, all torn down. Active CLI publication policy remains unchanged.'}
    write_new(HERE / 'classifier-git-proposal-verification-v7.json', record)
    print(json.dumps({'proposal_applied': False, 'synthetic_cases_passed': len(cases),
                      'actual_reviewed_paths_candidate_admits': len(actual), 'patch_sha256': record['patch_sha256']}))


if __name__ == '__main__': main()
