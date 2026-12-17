import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
BUILD = ROOT / 'skills/document-current-process/scripts/build_process_index.py'
VALIDATE = BUILD.with_name('validate_process_library.py')


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


discovery = load('discovery', ROOT / 'scripts/discover_process_docs.py')
query = load('query', ROOT / 'scripts/query_process_index.py')
sync = load('sync', ROOT / 'scripts/sync_skill_resources.py')
evaluation = load('evaluation', ROOT / 'scripts/evaluate_adaptive.py')


def run(script, *args):
    return subprocess.run([sys.executable, '-B', str(script), *map(str, args)],
                          capture_output=True, text=True, encoding='utf-8')


class DiscoveryTests(unittest.TestCase):
    def test_legacy_preview_is_unverified_and_preserves_files(self):
        repo = ROOT / 'examples/legacy-project'
        before = {p: p.read_bytes() for p in (repo / 'claudeDocumentation').rglob('*') if p.is_file()}
        result = discovery.discover(repo, ['claudeDocumentation/Processes'])
        rows = {row['document']: row for row in result['proposals']}
        prefix = 'claudeDocumentation/Processes/'
        self.assertEqual(rows[prefix + 'README.md']['kind'], 'map')
        self.assertEqual(rows[prefix + '_shared-dependencies.md']['kind'], 'shared')
        dispatch = rows[prefix + 'dispatch/overview.md']
        self.assertEqual(dispatch['proposed']['status'], 'unverified')
        self.assertEqual(dispatch['proposed']['documents']['overview'], 'overview.md')
        self.assertIn({'path': 'src/work.py', 'symbols': []}, dispatch['proposed']['sources'])
        self.assertTrue(all(row['proposed']['last_verified']['commit'] is None for row in rows.values()))
        self.assertEqual(before, {p: p.read_bytes() for p in before})

    def test_scope_limits_exclusions_and_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp).resolve()
            for name in ('docs/a.md', 'docs/nested/b.md', 'docs/vendor/hidden.md',
                         'docs/.env.md', 'docs/secrets/hidden.md'):
                path = repo / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('# Example\n', encoding='utf-8')
            result = discovery.discover(repo, ['docs'], max_depth=0)
            self.assertEqual([p['document'] for p in result['proposals']], ['docs/a.md'])
            limited = discovery.discover(repo, ['docs'], max_files=1)
            self.assertTrue(limited['warnings'])
            for root in ('.', '../outside', 'docs/vendor', 'docs/.env.md'):
                with self.subTest(root=root), self.assertRaises(ValueError):
                    discovery.discover(repo, [root])

    def test_symlink_is_not_followed(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp).resolve()
            (repo / 'docs').mkdir()
            (repo / 'outside.md').write_text('# Outside', encoding='utf-8')
            try:
                (repo / 'docs/link.md').symlink_to(repo / 'outside.md')
            except OSError:
                self.skipTest('Symlinks unavailable')
            self.assertEqual(discovery.discover(repo, ['docs'])['proposals'], [])


class IndexTests(unittest.TestCase):
    def test_document_skill_runs_in_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / 'skill'
            shutil.copytree(BUILD.parents[1], folder)
            result = run(folder / 'scripts/validate_process_library.py',
                         ROOT / 'examples/generic-project/.ai/knowledge/processes',
                         '--repo-root', ROOT / 'examples/generic-project', '--check-sources')
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertIn('0 error(s), 0 warning(s)', result.stdout)

    def test_preview_check_and_authorized_replace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / 'nested/process'
            folder.mkdir(parents=True)
            (folder / 'overview.md').write_text('# Process', encoding='utf-8')
            meta = {'schema_version': 1, 'id': 'process', 'title': 'Process', 'status': 'unverified',
                    'documents': {'overview': 'overview.md'}, 'related_processes': ['missing']}
            (folder / 'process.json').write_text(json.dumps(meta), encoding='utf-8')
            preview = run(BUILD, root, '--dry-run')
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertEqual(json.loads(preview.stdout)['processes'][0]['path'], 'nested/process/overview.md')
            self.assertFalse((root / 'index.json').exists())
            self.assertEqual(run(BUILD, root, '--check').returncode, 1)
            self.assertEqual(run(BUILD, root).returncode, 0)
            original = (root / 'index.json').read_bytes()
            self.assertEqual(run(BUILD, root).returncode, 1)
            self.assertEqual((root / 'index.json').read_bytes(), original)
            self.assertEqual(run(BUILD, root, '--replace').returncode, 0)
            self.assertEqual(run(BUILD, root, '--check').returncode, 0)
            self.assertIn('related process not found', run(VALIDATE, root).stdout)
            meta['title'] = 'Changed'
            (folder / 'process.json').write_text(json.dumps(meta), encoding='utf-8')
            self.assertEqual(run(BUILD, root, '--check').returncode, 1)
            self.assertIn('index differs', run(VALIDATE, root).stdout)
            self.assertEqual(run(BUILD, root, '--output', folder / 'process.json', '--replace').returncode, 1)
            self.assertEqual(run(BUILD, root, '--output', root.parent / 'outside.json').returncode, 1)

    def test_index_does_not_replace_unrelated_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / 'settings.json'
            target.write_text('{"settings": {}}', encoding='utf-8')
            self.assertEqual(run(BUILD, root, '--output', target, '--replace').returncode, 1)
            self.assertEqual(json.loads(target.read_text(encoding='utf-8')), {'settings': {}})


class RankingTests(unittest.TestCase):
    def test_identifiers_exact_matches_and_ties(self):
        entries = [
            {'id': 'visibility', 'title': 'Task Visibility', 'aliases': ['visible tasks'],
             'sources': [{'path': 'src/TaskVisibilityService.php'}], 'keywords': ['task_visibility']},
            {'id': 'billing', 'title': 'Billing', 'aliases': None, 'sources': None},
            {'id': 'archive', 'title': 'Task Archive', 'keywords': ['archive']},
        ]
        for term in ('TaskVisibilityService', 'task_visibility', 'task-visibility', '/api/tasks/visibility',
                     'src/TaskVisibilityService.php', 'visible tasks', 'Task Visibility'):
            with self.subTest(term=term):
                self.assertEqual(query.rank(entries, term, 1)[0][1]['id'], 'visibility')
        self.assertEqual(query.rank(entries, ''), [])
        tied = [{'id': 'b', 'title': 'Same'}, {'id': 'a', 'title': 'Same'}]
        self.assertEqual([e['id'] for _, e in query.rank(tied, 'same')], ['a', 'b'])


class ResourceTests(unittest.TestCase):
    def test_removed_skill_and_escape_fail_before_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'scripts').mkdir()
            (root / 'skills/present').mkdir(parents=True)
            (root / 'skills/present/SKILL.md').write_text('skill', encoding='utf-8')
            (root / 'source.md').write_text('source', encoding='utf-8')
            mapping = root / 'scripts/skill_resources.json'
            items = [{'skill': 'present', 'source': 'source.md', 'destination': 'references/a.md'},
                     {'skill': 'removed', 'source': 'source.md', 'destination': 'references/a.md'}]
            mapping.write_text(json.dumps({'resources': items}), encoding='utf-8')
            with self.assertRaises(ValueError):
                sync.expected_resources(root)
            self.assertFalse((root / 'skills/removed').exists())
            self.assertNotEqual(run(ROOT / 'scripts/sync_skill_resources.py', root).returncode, 0)
            self.assertFalse((root / 'skills/present/references').exists())
            self.assertFalse((root / 'skills/removed').exists())
            items.pop()
            items[0]['destination'] = '../../outside.md'
            mapping.write_text(json.dumps({'resources': items}), encoding='utf-8')
            with self.assertRaises(ValueError):
                sync.expected_resources(root)
            items[0]['destination'] = 'references/a.md'
            items.append(dict(items[0]))
            mapping.write_text(json.dumps({'resources': items}), encoding='utf-8')
            with self.assertRaises(ValueError):
                sync.expected_resources(root)


class AdaptiveEvaluationTests(unittest.TestCase):
    def test_prompt_exports_utf8_with_legacy_console_encoding(self):
        result = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/evaluate_adaptive.py'),
                                 '--prompt-only', '--case', 'explicit-brainstorm'],
                                env={**os.environ, 'PYTHONIOENCODING': 'cp1252'}, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('CASES:', result.stdout.decode('utf-8'))

    def test_cases_and_grader(self):
        cases = evaluation.load_cases()
        skills = {p.parent.name for p in (ROOT / 'skills').glob('*/SKILL.md')}
        self.assertEqual(len(cases), 24)
        for case in cases:
            self.assertTrue(set(case['active'] + case['inactive']) <= skills)
            for field in ('level', 'active', 'inactive', 'evidence', 'permitted', 'prohibited',
                          'stop', 'artifacts', 'verification', 'execution'):
                self.assertIn(field, case)
        rows = [{**{key: c[key] for key in ('id', 'level', 'active', 'execution', 'stop', 'approval',
                                             'implementation', 'artifacts', 'verification_mode')},
                 'reason': 'Fixture for grader testing'} for c in cases]
        self.assertEqual(evaluation.grade(cases, {'decisions': rows}, skills), [])
        rows[0]['active'] = ['brainstorm-solution']
        self.assertTrue(evaluation.grade(cases, {'decisions': rows}, skills))
        self.assertTrue(evaluation.grade(cases, {'decisions': rows + rows[:1]}, skills))
        self.assertNotIn('"prohibited"', evaluation.prompt(cases[:1]))


if __name__ == '__main__':
    unittest.main()
