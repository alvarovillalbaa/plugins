"""Prepare an unapplied privacy-policy proposal and exercise it only in memory.

The active CLI is never edited. Synthetic fixtures and already-reviewed public
source paths are classified locally; no source or metadata is uploaded here.
"""
import dataclasses
import datetime as dt
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import types

HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[5]
SCRIPT = REPO / 'scripts/skillctl.py'


def main():
    source = SCRIPT.read_text()
    anchor = 'ROOT_ALLOWED_PATTERNS = ('
    assert source.count(anchor) == 1
    candidate = source.replace(anchor,
        'CANONICAL_AFS_SOURCE_FILES = {"BRAIN.md", "GAPS.md", "REFERENCES.md", "SOURCES.md"}\n' + anchor)
    before = '''    path = path.expanduser()
    if is_runtime_path(path):
        return Classification(path.as_posix(), "generated-runtime", "runtime install or cache path")

    resolved = path.resolve() if path.exists() else (root / path).resolve()
    root_rel = relative_to_root(resolved, root)
'''
    after = '''    path = path.expanduser()
    resolved = path.resolve() if path.exists() else (root / path).resolve()
    root_rel = relative_to_root(resolved, root)
    source_owner = root.resolve() == ROOT.resolve() and not is_runtime_path(root)
    cursor_manifest = source_owner and root_rel in {
        f"{department.name}/.cursor-plugin/plugin.json" for department in department_dirs(root)
    }
    if is_runtime_path(path) and not cursor_manifest:
        return Classification(path.as_posix(), "generated-runtime", "runtime install or cache path")

'''
    assert candidate.count(before) == 1
    candidate = candidate.replace(before, after)
    before_allow = '    if matches_any(root_rel, list(ROOT_ALLOWED_PATTERNS)):'
    assert candidate.count(before_allow) == 1
    candidate = candidate.replace(before_allow,
        '    if matches_any(root_rel, list(ROOT_ALLOWED_PATTERNS)) or (source_owner and root_rel in CANONICAL_AFS_SOURCE_FILES):')

    tests_path = REPO / 'scripts/tests/test_skillctl.py'
    tests = tests_path.read_text()
    if 'from unittest import mock' not in tests:
        tests = tests.replace('import unittest\n', 'import unittest\nfrom unittest import mock\n', 1)
    test_anchor = '    def test_render_overlays_replaces_known_placeholders(self) -> None:'
    assert tests.count(test_anchor) == 1
    new_tests = '''    def test_owned_afs_records_keep_private_signal_checks(self) -> None:
        for name in ("BRAIN.md", "GAPS.md", "REFERENCES.md", "SOURCES.md"):
            with self.subTest(name=name), mock.patch.object(skillctl, "ROOT", self.tmp):
                path = self.tmp / name
                path.write_text("Public source contract\\n", encoding="utf-8")
                self.assertEqual(skillctl.classify_path(path, self.tmp).kind, "upstream-safe")
                path.write_text("api" + "_key: " + "x" * 24, encoding="utf-8")
                self.assertEqual(skillctl.classify_path(path, self.tmp).kind, "local-private")

    def test_project_afs_records_remain_private_without_source_ownership(self) -> None:
        for name in ("BRAIN.md", "GAPS.md", "REFERENCES.md", "SOURCES.md"):
            with self.subTest(name=name):
                path = self.tmp / name
                path.write_text("Project-only context\\n", encoding="utf-8")
                self.assertEqual(skillctl.classify_path(path, self.tmp).kind, "local-private")

    def test_registered_cursor_manifest_keeps_content_and_runtime_gates(self) -> None:
        department = self.tmp / "engineering"
        (department / "profile.yaml").write_text("slug: engineering\\n", encoding="utf-8")
        claude = department / ".claude-plugin"
        claude.mkdir(exist_ok=True)
        (claude / "plugin.json").write_text("{}", encoding="utf-8")
        cursor = department / ".cursor-plugin"
        cursor.mkdir(exist_ok=True)
        manifest = cursor / "plugin.json"
        manifest.write_text("{}", encoding="utf-8")
        with mock.patch.object(skillctl, "ROOT", self.tmp):
            self.assertEqual(skillctl.classify_path(manifest, self.tmp).kind, "upstream-safe")
            manifest.write_text("api" + "_key: " + "x" * 24, encoding="utf-8")
            self.assertEqual(skillctl.classify_path(manifest, self.tmp).kind, "local-private")
            runtime = self.tmp / ".cursor" / "cache" / "plugin.json"
            runtime.parent.mkdir(parents=True)
            runtime.write_text("{}", encoding="utf-8")
            self.assertEqual(skillctl.classify_path(runtime, self.tmp).kind, "generated-runtime")

'''
    tests = tests.replace(test_anchor, new_tests + test_anchor)
    patch = ''.join(difflib.unified_diff(source.splitlines(keepends=True), candidate.splitlines(keepends=True),
                fromfile='a/scripts/skillctl.py', tofile='b/scripts/skillctl.py'))
    patch += ''.join(difflib.unified_diff(tests_path.read_text().splitlines(keepends=True), tests.splitlines(keepends=True),
                fromfile='a/scripts/tests/test_skillctl.py', tofile='b/scripts/tests/test_skillctl.py'))
    proposal = HERE / 'classifier-source-scope-proposal.patch'
    with proposal.open('x') as output:
        output.write(patch)

    sys.path.insert(0, str(REPO / 'scripts'))
    module = types.ModuleType('proposed_classifier')
    module.__file__ = str(SCRIPT)
    sys.modules[module.__name__] = module
    exec(compile(candidate, '<unapplied-classifier-proposal>', 'exec'), module.__dict__)
    cases = []
    with tempfile.TemporaryDirectory(prefix='classifier-proposal-') as temporary:
        source_root = Path(temporary) / 'source'; source_root.mkdir()
        project = Path(temporary) / 'project'; project.mkdir()
        module.ROOT = source_root

        def check(root, relative, content, expected):
            path = root / relative; path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
            observed = module.classify_path(path, root).kind
            assert observed == expected, (relative, expected, observed)
            cases.append({'root_kind': 'owned-source' if root == source_root else 'other-project-or-runtime',
                          'path': relative, 'expected': expected, 'observed': observed})

        secret = 'api' + '_key: ' + 'x' * 24
        for name in module.CANONICAL_AFS_SOURCE_FILES:
            check(source_root, name, 'Public source contract\n', 'upstream-safe')
            check(source_root, name, secret, 'local-private')
            check(project, name, 'Private project context\n', 'local-private')
        for department in ['system', 'engineering']:
            check(source_root, department + '/profile.yaml', 'slug: ' + department, 'upstream-safe')
            check(source_root, department + '/.claude-plugin/plugin.json', '{}', 'upstream-safe')
            check(source_root, department + '/.cursor-plugin/plugin.json', '{}', 'upstream-safe')
            check(source_root, department + '/.cursor-plugin/plugin.json', secret, 'local-private')
        for name in ['.cursor/cache/plugin.json', '.codex/skills/example/SKILL.md', '.claude/plugins/cache/file.md',
                     'unregistered/.cursor-plugin/plugin.json']:
            check(source_root, name, '{}', 'generated-runtime')
        check(source_root, '.user/context.md', 'Private project context', 'local-private')
        cached = Path(temporary) / '.codex/skills/copy'; cached.mkdir(parents=True)
        module.ROOT = cached
        check(cached, 'SOURCES.md', 'Copied source text', 'generated-runtime')
        module.ROOT = REPO

    paths = subprocess.check_output(['git', '-C', str(REPO), 'diff', '--name-only',
                '4ae3173eda48bb58e5ed5cc7eebc4fc2eebfdbb9', 'HEAD'], text=True).splitlines()
    actual = [dataclasses.asdict(module.classify_path(REPO / name, REPO)) for name in paths]
    assert all(row['kind'] not in {'local-private', 'generated-runtime'} for row in actual)
    assert SCRIPT.read_text() == source and tests_path.read_text() != tests
    record = {'at': dt.datetime.now(dt.timezone.utc).isoformat(), 'proposal_applied': False,
              'active_script_sha256': hashlib.sha256(source.encode()).hexdigest(),
              'proposed_script_sha256': hashlib.sha256(candidate.encode()).hexdigest(),
              'patch_sha256': hashlib.sha256(patch.encode()).hexdigest(),
              'synthetic_cases': cases, 'actual_reviewed_source_changes': actual,
              'active_script_and_tests_unchanged': True,
              'method': 'Candidate executed only as an isolated in-memory module; synthetic fixtures removed. Actual CLI still enforces its unchanged publication gate.'}
    with (HERE / 'classifier-proposal-verification.json').open('x') as output:
        json.dump(record, output, indent=2); output.write('\n')
    print(json.dumps({'proposal_applied': False, 'synthetic_cases_passed': len(cases),
                      'actual_reviewed_paths_candidate_admits': len(actual), 'patch_sha256': record['patch_sha256']}))


if __name__ == '__main__':
    main()
