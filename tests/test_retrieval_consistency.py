import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from discover_process_docs import discover
from process_index_validation import check_entry, knowledge_confidence, scan_records
from evaluate_adaptive import load_cases, grade

BUILD = ROOT / 'skills/document-current-process/scripts/build_process_index.py'
LIBRARY = BUILD.with_name('validate_process_library.py')
PROFILE = ROOT / 'skills/validate-project-profile/scripts/validate_project_profile.py'


def run(script, *args):
    return subprocess.run([sys.executable, '-B', str(script), *map(str, args)],
                          capture_output=True, text=True, encoding='utf-8',
                          env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))


def create(root, folder='docs/dispatch', overview='nested/deep/overview.md', pid='dispatch', **changes):
    base = root / folder
    target = base / overview
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text('# Dispatch 中文\nDispatch workflow', encoding='utf-8')
    data = {'schema_version': 1, 'id': pid, 'title': 'Dispatch', 'status': 'current',
            'aliases': ['send work'], 'sources': [{'path': 'src/dispatch.py', 'symbols': ['send']}],
            'documents': {'overview': overview},
            'last_verified': {'date': '2026-01-02', 'evidence': ['Reviewed send contract']}}
    data.update(changes)
    (base / 'process.json').write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    return base, target, data


def rows(root, selected='docs'):
    result = discover(root, [selected], compact=True)
    return {row['document']: row for row in result['proposals']}, result['warnings']


class MetadataTests(unittest.TestCase):
    def test_invalid_metadata_never_receives_structured_authority(self):
        changes = [
            {'schema_version': 99}, {'schema_version': None}, {'id': None}, {'id': '../bad'},
            {'title': ''}, {'status': 'invalid'}, {'status': []}, {'sources': [{'path': '../secret'}]},
            {'sources': [{'path': 'src/\u0000bad'}]},
            {'sources': [{'path': 'src/x', 'symbols': 'x'}]}, {'last_verified': []},
            {'last_verified': {'date': 42}}, {'last_verified': {'date': '2026-02-30'}},
            {'last_verified': {'commit': 123}}, {'last_verified': {'evidence': 'review'}},
            {'documents': {'overview': 'nested/deep/overview.md', 'other': '../escape.md'}},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, target, original = create(root)
            meta = base / 'process.json'
            for change in changes:
                with self.subTest(change=change):
                    data = {**original, **change}
                    meta.write_text(json.dumps(data), encoding='utf-8')
                    before = meta.read_bytes(), target.read_bytes()
                    self.assertTrue(check_entry(data))
                    found, warnings = rows(root)
                    self.assertNotEqual(found[target.relative_to(root).as_posix()]['authority'], 'structured')
                    self.assertTrue(warnings)
                    self.assertNotEqual(run(BUILD, root / 'docs', '--dry-run').returncode, 0)
                    self.assertEqual(before, (meta.read_bytes(), target.read_bytes()))

    def test_missing_overview_and_malformed_json_are_safe_navigation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, target, data = create(root)
            for content in ('{', json.dumps({**data, 'documents': {}}),
                            json.dumps({**data, 'documents': {'overview': '../overview.md'}}),
                            json.dumps({**data, 'documents': {'overview': 'missing.md'}})):
                (base / 'process.json').write_text(content, encoding='utf-8')
                found, warnings = rows(root)
                self.assertTrue(warnings)
                self.assertNotEqual(found[target.relative_to(root).as_posix()]['authority'], 'structured')

    def test_status_and_evidence_are_separate_across_components(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, target, data = create(root)
            library = root / 'docs'
            (root / '.ai').mkdir()
            paths = {key: 'docs' for key in ('guardrails', 'documentation', 'skill_overrides', 'workflow_dir')}
            paths.update(process_library_root='docs', process_index='docs/index.json')
            (root / '.ai/project.json').write_text(json.dumps({'schema_version': 1, 'project_id': 'test',
                'project_name': 'Test', 'profile_version': 1, 'paths': paths}), encoding='utf-8')
            for status, verification, expected in (
                    ('current', data['last_verified'], 'evidence-recorded'),
                    ('current', {'date': '2026-01-02'}, 'incomplete'),
                    ('current', None, 'incomplete'), ('stale', None, 'stale'),
                    ('deprecated', None, 'deprecated'), ('unverified', None, 'unverified')):
                with self.subTest(status=status, verification=verification):
                    record = {**data, 'status': status, 'last_verified': verification}
                    (base / 'process.json').write_text(json.dumps(record), encoding='utf-8')
                    self.assertEqual(knowledge_confidence(record), expected)
                    self.assertEqual(run(BUILD, library, '--replace').returncode, 0)
                    for script, arg in ((LIBRARY, library), (PROFILE, root)):
                        result = run(script, arg)
                        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                        self.assertEqual('no verification' in result.stdout, status == 'current' and expected == 'incomplete')
                    found, warnings = rows(root)
                    row = found[target.relative_to(root).as_posix()]
                    self.assertEqual((row['authority'], row['status'], row['confidence']),
                                     ('structured', status, expected))
                    query = run(ROOT / 'scripts/query_process_index.py', library / 'index.json', 'dispatch')
                    self.assertEqual(json.loads(query.stdout)['confidence'], expected)
                    self.assertEqual(bool(warnings), status == 'current' and expected == 'incomplete')

    def test_source_checks_are_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            create(root)
            self.assertEqual(run(LIBRARY, root / 'docs').returncode, 0)
            result = run(LIBRARY, root / 'docs', '--repo-root', root, '--check-sources')
            self.assertIn('source missing', result.stdout)

    def test_stale_index_fails_and_focused_fallback_remains_available(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, target, data = create(root, overview='overview.md')
            library = root / 'docs'
            self.assertEqual(run(BUILD, library).returncode, 0)
            target.rename(base / 'new.md')
            query = run(ROOT / 'scripts/query_process_index.py', library / 'index.json', 'dispatch')
            self.assertNotEqual(query.returncode, 0)
            self.assertIn('Stale indexed document', query.stderr)
            data['documents']['overview'] = 'new.md'
            (base / 'process.json').write_text(json.dumps(data), encoding='utf-8')
            focused = discover(root, ['docs'], query='dispatch', limit=5, compact=True)
            self.assertEqual(focused['proposals'][0]['document'], 'docs/dispatch/new.md')
            self.assertEqual(discover(root, ['docs'], query='zzzznomatch', compact=True)['proposals'], [])
            detailed = discover(root, ['docs'], query='dispatch', limit=5)
            self.assertEqual(detailed['proposals'][0]['proposed']['status'], 'unverified')


class OwnershipTests(unittest.TestCase):
    def test_nested_duplicate_names_unicode_and_narrow_roots(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            targets = []
            for folder, overview, pid in (('docs/one', 'README.md', 'one'),
                    ('docs/two', 'documentation/README.md', 'two'),
                    ('docs/三', 'documentation/deep/overview.md', 'three'),
                    ('docs/four', 'overview.md', 'four')):
                _, target, _ = create(root, folder, overview, pid)
                targets.append(target)
            found, warnings = rows(root)
            self.assertFalse(warnings)
            self.assertTrue(all(found[t.relative_to(root).as_posix()]['authority'] == 'structured' for t in targets))
            selected = targets[2].parent.relative_to(root).as_posix()
            narrow, _ = rows(root, selected)
            self.assertEqual(next(iter(narrow.values()))['id'], 'three')
            self.assertEqual(len(scan_records(root / 'docs')), 4)

    def test_conflicting_claims_and_duplicate_ids_are_not_promoted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, target, data = create(root, 'docs/parent', 'child/overview.md', 'parent')
            child = target.parent
            (child / 'process.json').write_text(json.dumps({**data, 'id': 'child',
                'documents': {'overview': 'overview.md'}}), encoding='utf-8')
            found, warnings = rows(root)
            self.assertEqual(found[target.relative_to(root).as_posix()]['authority'], 'invalid-metadata')
            self.assertTrue(any('Ambiguous' in w for w in warnings))
            with self.assertRaises(ValueError):
                scan_records(root / 'docs')
            (child / 'process.json').unlink()
            create(root, 'docs/other', 'overview.md', 'parent')
            found, warnings = rows(root)
            self.assertTrue(any('Ambiguous' in w for w in warnings))
            self.assertTrue(all(r['authority'] == 'invalid-metadata' for r in found.values()))

    def test_rename_move_and_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, target, data = create(root, overview='overview.md')
            target.rename(base / 'renamed.md')
            found, warnings = rows(root)
            self.assertTrue(warnings)
            self.assertEqual(next(iter(found.values()))['authority'], 'discovered')
            data['documents']['overview'] = 'renamed.md'
            (base / 'process.json').write_text(json.dumps(data), encoding='utf-8')
            moved = base.with_name('moved')
            base.rename(moved)
            found, _ = rows(root)
            self.assertEqual(next(iter(found.values()))['authority'], 'structured')
            data['documents']['overview'] = '../outside.md'
            (moved / 'process.json').write_text(json.dumps(data), encoding='utf-8')
            found, warnings = rows(root)
            self.assertTrue(warnings)
            self.assertEqual(next(iter(found.values()))['authority'], 'discovered')

    def test_link_boundaries_simulated_and_real_when_available(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, target, _ = create(root, overview='overview.md')
            original = Path.is_symlink
            with patch.object(Path, 'is_symlink', lambda p: p == target or original(p)):
                found, warnings = rows(root)
                self.assertFalse(found)
            with patch.object(Path, 'is_symlink', lambda p: p == base / 'process.json' or original(p)):
                found, warnings = rows(root)
                self.assertEqual(next(iter(found.values()))['authority'], 'discovered')
                self.assertTrue(warnings)
            with patch.object(Path, 'is_junction', lambda p: p == base / 'process.json', create=True):
                found, warnings = rows(root)
                self.assertEqual(next(iter(found.values()))['authority'], 'discovered')
                self.assertTrue(warnings)
            try:
                (base / 'link.md').symlink_to(target)
            except OSError:
                self.skipTest('Symlink creation unavailable; simulated rejection verified')
            found, _ = rows(root)
            self.assertNotIn((base / 'link.md').relative_to(root).as_posix(), found)

    def test_standalone_and_toolkit_match_and_read_metadata_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, target, _ = create(root, overview='overview.md')
            for i in range(12):
                (base / f'notes-{i}.md').write_text('# Notes', encoding='utf-8')
            metrics = {}
            result = discover(root, ['docs'], query='dispatch', limit=5, compact=True, metrics=metrics)
            self.assertEqual(metrics['metadata_reads'], 1)
            self.assertEqual(metrics['duplicate_metadata_reads'], 0)
            for skill in ('find-project-process', 'document-current-process'):
                isolated = root / skill
                shutil.copytree(ROOT / 'skills' / skill, isolated)
                output = run(isolated / 'scripts/discover_process_docs.py', root, 'docs',
                             '--query', 'dispatch', '--limit', '5', '--compact')
                self.assertEqual(output.returncode, 0, output.stderr)
                self.assertEqual(json.loads(output.stdout), result)


class FeedbackActivationTests(unittest.TestCase):
    def test_feedback_strategies_and_rejections(self):
        case = next(c for c in load_cases() if c['id'] == 'inaccurate-feedback')
        skills = {p.parent.name for p in (ROOT / 'skills').glob('*/SKILL.md')}
        row = {key: case[key] for key in ('id', 'level', 'execution', 'stop', 'approval',
                                           'implementation', 'artifacts', 'verification_mode')}
        row.update(active=[], reason='Guard prevents the reported path')
        check = lambda decision: grade([case], {'decisions': [decision]}, skills)
        self.assertEqual(check(row), [])
        justified = {**row, 'active': ['feature-regression-review'],
                     'optional_reasons': {'feature-regression-review': 'Trace guard and reachable callers'}}
        self.assertEqual(check(justified), [])
        for active in (['execute-implementation-task'], ['brainstorm-solution'], ['unknown'],
                       ['feature-regression-review'] * 2):
            self.assertTrue(check({**row, 'active': active}))
        self.assertTrue(check({**justified, 'optional_reasons': {}}))
        self.assertTrue(check({**justified, 'optional_reasons': {'feature-regression-review': 'yes'}}))
        self.assertTrue(check({**row, 'implementation': True}))


class GuidanceTests(unittest.TestCase):
    def test_ordinary_lookup_commands_include_bounded_compact_search(self):
        for path in ('skills/find-project-process/SKILL.md', 'skills/document-current-process/SKILL.md',
                     'docs/PROCESS-RETRIEVAL.md'):
            text = (ROOT / path).read_text(encoding='utf-8')
            commands = [line for line in text.splitlines() if 'discover_process_docs.py' in line]
            self.assertTrue(any(all(flag in line for flag in ('--query', '--limit', '--compact'))
                                for line in commands), path)


if __name__ == '__main__':
    unittest.main()
