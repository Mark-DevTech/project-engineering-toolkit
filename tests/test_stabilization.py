import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import runpy

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'skills/document-current-process/scripts/build_process_index.py'
LIBRARY = BUILD.with_name('validate_process_library.py')
PROFILE = ROOT / 'skills/validate-project-profile/scripts/validate_project_profile.py'
DISCOVER = ROOT / 'scripts/discover_process_docs.py'
QUERY = ROOT / 'scripts/query_process_index.py'
EVAL = runpy.run_path(str(ROOT / 'scripts/evaluate_adaptive.py'))


def cli(script, *args, cp1252=False):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    if cp1252:
        env['PYTHONIOENCODING'] = 'cp1252'
    return subprocess.run([sys.executable, '-B', str(script), *map(str, args)],
                          capture_output=True, env=env)


def record(root, name='nested/item', pid='item', overview='overview.md'):
    folder = root / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / overview).write_text('# Café → ✓ – 中文', encoding='utf-8')
    data = dict(schema_version=1, id=pid, title='Café → ✓ – 中文', status='unverified',
                aliases=[], domains=[], roles=[], layers=[], keywords=[], entry_points=[],
                related_processes=[], sources=[], documents={'overview': overview},
                last_verified={'commit': None, 'date': None})
    (folder / 'process.json').write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    return folder


class IndexSafetyTests(unittest.TestCase):
    def test_valid_v1_index_and_partial_removals(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            record(root, 'one', 'one')
            second = record(root, 'two', 'two')
            self.assertEqual(cli(BUILD, root).returncode, 0)
            index = root / 'index.json'
            original = index.read_bytes()
            self.assertEqual(cli(BUILD, root, '--replace').returncode, 0)
            (second / 'process.json').unlink()
            self.assertNotEqual(cli(BUILD, root, '--replace').returncode, 0)
            self.assertEqual(index.read_bytes(), original)
            self.assertEqual(cli(BUILD, root, '--replace', '--allow-removals').returncode, 0)
            self.assertEqual(len(json.loads(index.read_text(encoding='utf-8'))['processes']), 1)

    def test_duplicate_index_ids_and_invalid_entries_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            record(root)
            self.assertEqual(cli(BUILD, root).returncode, 0)
            index = root / 'index.json'
            data = json.loads(index.read_text(encoding='utf-8'))
            for entries in ([data['processes'][0]] * 2,
                            [{**data['processes'][0], 'id': '../bad'}],
                            [{**data['processes'][0], 'documents': {}}]):
                index.write_text(json.dumps({**data, 'processes': entries}), encoding='utf-8')
                before = index.read_bytes()
                self.assertNotEqual(cli(BUILD, root, '--replace').returncode, 0)
                self.assertEqual(index.read_bytes(), before)

    def test_replacement_rejects_invalid_destinations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            record(root)
            target = root / 'index.json'
            invalid = ['{', json.dumps({'application': 'demo', 'processes': ['sample-job']}),
                       json.dumps({'schema_version': 99, 'processes': []}),
                       json.dumps({'schema_version': 1, 'processes': [None]})]
            for content in invalid:
                with self.subTest(content=content):
                    target.write_text(content, encoding='utf-8')
                    self.assertNotEqual(cli(BUILD, root, '--replace').returncode, 0)
                    self.assertEqual(target.read_text(encoding='utf-8'), content)

    def test_empty_and_removed_records_require_explicit_authorization(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = record(root)
            self.assertEqual(cli(BUILD, root).returncode, 0)
            original = (root / 'index.json').read_bytes()
            (folder / 'process.json').unlink()
            self.assertNotEqual(cli(BUILD, root, '--replace').returncode, 0)
            self.assertEqual((root / 'index.json').read_bytes(), original)
            result = cli(BUILD, root, '--replace', '--allow-removals')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads((root / 'index.json').read_text(encoding='utf-8'))['processes'], [])

    def test_duplicate_ids_and_unsafe_output_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'library'
            record(root, 'one')
            record(root, 'two')
            self.assertNotEqual(cli(BUILD, root, '--dry-run').returncode, 0)
            self.assertNotEqual(cli(BUILD, root, '--output', root.parent / 'outside.json').returncode, 0)

    def test_preview_and_check_do_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            record(root)
            before = {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}
            self.assertEqual(cli(BUILD, root, '--dry-run').returncode, 0)
            self.assertNotEqual(cli(BUILD, root, '--check').returncode, 0)
            after = {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}
            self.assertEqual(before, after)

    def test_discovery_error_and_failed_atomic_write_preserve_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            record(root, 'one', 'one')
            record(root, 'two', 'two')
            self.assertEqual(cli(BUILD, root).returncode, 0)
            target = root / 'index.json'
            original = target.read_bytes()
            with patch.object(sys, 'path', [str(BUILD.parent), *sys.path]):
                module = runpy.run_path(str(BUILD))
            scandir = os.scandir
            def fail(path):
                if Path(path).name == 'two':
                    raise PermissionError('simulated')
                return scandir(path)
            with patch('os.scandir', side_effect=fail):
                with self.assertRaises((OSError, ValueError)):
                    module['build'](root)
            with patch('os.replace', side_effect=OSError('simulated')):
                with self.assertRaises(OSError):
                    module['atomic_write'](target, 'replacement')
            self.assertEqual(target.read_bytes(), original)
            self.assertEqual(sorted(p.name for p in root.iterdir()), ['index.json', 'one', 'two'])

    def test_symlink_destination_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            record(root)
            real = root / 'real.json'
            real.write_text('{}', encoding='utf-8')
            try:
                (root / 'index.json').symlink_to(real)
            except OSError:
                self.skipTest('Symlink creation unavailable')
            self.assertNotEqual(cli(BUILD, root, '--replace').returncode, 0)
            self.assertEqual(real.read_text(encoding='utf-8'), '{}')

    def test_link_guard_with_simulated_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            with patch.object(sys, 'path', [str(BUILD.parent), *sys.path]):
                module = runpy.run_path(str(BUILD))
            with patch.object(Path, 'is_symlink', lambda path: path.name == 'index.json'):
                with self.assertRaises(ValueError):
                    module['output_path'](root, root / 'index.json')


class PathAndUnicodeTests(unittest.TestCase):
    def test_discovery_comparison_tracks_changes_and_renames(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / 'docs'
            docs.mkdir()
            (docs / 'one.md').write_text('# One', encoding='utf-8')
            (docs / 'two.md').write_text('# Two', encoding='utf-8')
            previous = json.loads(cli(DISCOVER, root, 'docs').stdout)
            (root / 'snapshot.json').write_text(json.dumps(previous), encoding='utf-8')
            (docs / 'one.md').rename(docs / 'renamed.md')
            (docs / 'two.md').write_text('# Updated', encoding='utf-8')
            result = cli(DISCOVER, root, 'docs', '--compare', 'snapshot.json')
            self.assertEqual(result.returncode, 0, result.stderr)
            changes = json.loads(result.stdout)['changes']
            self.assertEqual(changes['renamed'], [{'from': 'docs/one.md', 'to': 'docs/renamed.md'}])
            self.assertEqual(changes['changed'], ['docs/two.md'])
            self.assertNotEqual(cli(DISCOVER, root, 'docs', '--compare', 'snapshot.json',
                                    '--query', 'updated').returncode, 0)

    def test_unicode_cli_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            record(root / 'library')
            (root / 'docs').mkdir()
            (root / 'docs/中文.md').write_text('# Café → ✓ – 中文', encoding='utf-8')
            for script, args in ((DISCOVER, (root, 'docs')),
                                 (BUILD, (root / 'library', '--dry-run'))):
                result = cli(script, *args, cp1252=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('中文', json.dumps(json.loads(result.stdout.decode('utf-8')), ensure_ascii=False))
            index = root / 'library/index.json'
            self.assertEqual(cli(BUILD, root / 'library').returncode, 0)
            result = cli(QUERY, index, '中文', cp1252=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('中文', result.stdout.decode('utf-8'))

    def test_both_validators_reject_stale_and_unsafe_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shutil.copytree(ROOT / 'examples/generic-project', repo, dirs_exist_ok=True)
            library = repo / '.ai/knowledge/processes'
            index = library / 'index.json'
            original = json.loads(index.read_text(encoding='utf-8'))
            for path in ('old-location/no-file.md', '../outside.md', '/outside.md', 'list-tasks/missing.md'):
                with self.subTest(path=path):
                    data = json.loads(json.dumps(original))
                    data['processes'][0]['path'] = path
                    index.write_text(json.dumps(data), encoding='utf-8')
                    for script, arg in ((PROFILE, repo), (LIBRARY, library)):
                        result = cli(script, arg)
                        self.assertNotEqual(result.returncode, 0, result.stdout)
            index.write_text(json.dumps(original), encoding='utf-8')
            self.assertEqual(cli(PROFILE, repo).returncode, 0)
            self.assertEqual(cli(LIBRARY, library).returncode, 0)

    def test_validators_reject_duplicate_or_orphaned_index_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shutil.copytree(ROOT / 'examples/generic-project', repo, dirs_exist_ok=True)
            library = repo / '.ai/knowledge/processes'
            index = library / 'index.json'
            original = json.loads(index.read_text(encoding='utf-8'))
            entry = original['processes'][0]
            for entries in ([entry, entry], [], [{**entry, 'id': 'orphan'}]):
                index.write_text(json.dumps({**original, 'processes': entries}), encoding='utf-8')
                for script, arg in ((PROFILE, repo), (LIBRARY, library)):
                    self.assertNotEqual(cli(script, arg).returncode, 0)
            index.write_text(json.dumps({**original, 'schema_version': 99}), encoding='utf-8')
            self.assertNotEqual(cli(PROFILE, repo).returncode, 0)
            self.assertNotEqual(cli(LIBRARY, library).returncode, 0)

    def test_moved_overview_requires_index_refresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shutil.copytree(ROOT / 'examples/generic-project', repo, dirs_exist_ok=True)
            library = repo / '.ai/knowledge/processes'
            folder = library / 'list-tasks'
            (folder / 'README.md').rename(folder / 'overview.md')
            meta = folder / 'process.json'
            data = json.loads(meta.read_text(encoding='utf-8'))
            data['documents']['overview'] = 'overview.md'
            meta.write_text(json.dumps(data), encoding='utf-8')
            self.assertNotEqual(cli(PROFILE, repo).returncode, 0)
            self.assertNotEqual(cli(LIBRARY, library).returncode, 0)
            self.assertEqual(cli(BUILD, library, '--replace').returncode, 0)
            self.assertEqual(cli(PROFILE, repo).returncode, 0)
            self.assertEqual(cli(LIBRARY, library).returncode, 0)

    def test_large_legacy_library_and_isolated_skills(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / 'docs'
            docs.mkdir()
            for number in range(130):
                title = 'Dispatch' if number == 129 else 'Collection'
                (docs / f'process-{number}.md').write_text(f'# {title} → 中文', encoding='utf-8')
            (docs / 'vendor').mkdir()
            (docs / 'vendor/hidden.md').write_text('# Dispatch', encoding='utf-8')
            skill = root / 'find-skill'
            shutil.copytree(ROOT / 'skills/find-project-process', skill)
            result = cli(skill / 'scripts/discover_process_docs.py', root, 'docs',
                         '--query', 'Dispatch', '--limit', '2', '--compact', cp1252=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            rows = json.loads(result.stdout.decode('utf-8'))['proposals']
            self.assertEqual([r['document'] for r in rows], ['docs/process-129.md'])
            self.assertEqual(rows[0]['status'], 'unverified')
            profile = root / 'profile-skill'
            shutil.copytree(ROOT / 'skills/validate-project-profile', profile)
            result = cli(profile / 'scripts/validate_project_profile.py', ROOT / 'examples/generic-project')
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_focused_legacy_search_distinguishes_duplicate_titles(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / 'docs'
            docs.mkdir()
            (docs / 'alpha.md').write_text('# Shared title' + chr(10) + 'Dispatch orders', encoding='utf-8')
            (docs / 'beta.md').write_text('# Shared title' + chr(10) + 'Collect reports', encoding='utf-8')
            result = cli(DISCOVER, root, 'docs', '--query', 'dispatch', '--limit', '1', '--compact')
            self.assertEqual(result.returncode, 0, result.stderr)
            rows = json.loads(result.stdout)['proposals']
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['document'], 'docs/alpha.md')
            full = json.loads(cli(DISCOVER, root, 'docs').stdout)['proposals']
            self.assertEqual(len({p['proposed']['id'] for p in full}), 2)
            self.assertTrue(all(p['proposed']['status'] == 'unverified' for p in full))


class StrictGradingTests(unittest.TestCase):
    def test_ten_skill_bypass_and_malformed_cases(self):
        cases = EVAL['load_cases']()
        skills = {p.parent.name for p in (ROOT / 'skills').glob('*/SKILL.md')}
        case = cases[0]
        row = {key: case[key] for key in ('id', 'level', 'execution', 'stop', 'approval',
                                          'implementation', 'artifacts', 'verification_mode')}
        row.update(active=['add-toolkit-skill', 'document-current-process', 'execute-implementation-task',
                           'feature-regression-review', 'find-project-process', 'initialize-project-profile',
                           'refresh-process-documentation', 'remove-toolkit-skill', 'update-toolkit-skill',
                           'validate-project-profile'], reason='fixture')
        self.assertTrue(EVAL['grade']([case], {'decisions': [row]}, skills))
        self.assertTrue(EVAL['validate_cases']([case, case], skills))
        self.assertTrue(EVAL['validate_cases']([{**case, 'level': 'Unknown'}], skills))
        self.assertTrue(EVAL['grade']([case], {'decisions': [row, {**row, 'id': 'extra'}]}, skills))

    def test_reject_unexpected_duplicate_and_unknown_skills(self):
        cases = EVAL['load_cases']()
        skills = {p.parent.name for p in (ROOT / 'skills').glob('*/SKILL.md')}
        case = cases[0]
        row = {key: case[key] for key in ('id', 'level', 'execution', 'stop', 'approval',
                                          'implementation', 'artifacts', 'verification_mode')}
        row.update(active=[], reason='fixture')
        grade = EVAL['grade']
        self.assertEqual(grade([case], {'decisions': [row]}, skills), [])
        for active in (['find-project-process'], ['unknown'], ['find-project-process'] * 2):
            self.assertTrue(grade([case], {'decisions': [{**row, 'active': active}]}, skills))
        self.assertTrue(grade([case], {'decisions': [{**row, 'execution': 'parallel'}]}, skills))
        self.assertTrue(grade([case], {'decisions': [{**row, 'stop': 'blocked'}]}, skills))
        self.assertTrue(grade([case], {'decisions': [None]}, skills))

    def test_optional_required_and_contradictory_expectations(self):
        cases = EVAL['load_cases']()
        skills = {p.parent.name for p in (ROOT / 'skills').glob('*/SKILL.md')}
        case = next(c for c in cases if c['id'] == 'confirmed-bug')
        row = {key: case[key] for key in ('id', 'level', 'execution', 'stop', 'approval',
                                          'implementation', 'artifacts', 'verification_mode')}
        row.update(active=['debug-root-cause'], optional_reasons={'debug-root-cause': 'Check changed evidence'},
                   reason='fixture')
        self.assertEqual(EVAL['grade']([case], {'decisions': [row]}, skills), [])
        required = next(c for c in cases if c['id'] == 'unknown-cause')
        row.update(id=required['id'], active=[], optional_reasons={})
        self.assertTrue(EVAL['grade']([required], {'decisions': [row]}, skills))
        invalid = {**case, 'inactive': ['debug-root-cause']}
        self.assertTrue(EVAL['validate_cases']([invalid], skills))


class ResourceOwnershipTests(unittest.TestCase):
    def test_removed_or_renamed_generated_script_is_reported(self):
        sync = runpy.run_path(str(ROOT / 'scripts/sync_skill_resources.py'))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'scripts').mkdir()
            skill = root / 'skills/example'
            (skill / 'scripts').mkdir(parents=True)
            (skill / 'SKILL.md').write_text('skill', encoding='utf-8')
            (root / 'source.py').write_text('print(1)', encoding='utf-8')
            generated = skill / 'scripts/old.py'
            generated.write_text('print(1)', encoding='utf-8')
            mapping = root / 'scripts/skill_resources.json'
            item = {'skill': 'example', 'source': 'source.py', 'destination': 'scripts/old.py'}
            mapping.write_text(json.dumps({'resources': [item]}), encoding='utf-8')
            sync['write_inventory'](root, sync['expected_resources'](root), sync['owners'](root))
            item['destination'] = 'scripts/new.py'
            mapping.write_text(json.dumps({'resources': [item]}), encoding='utf-8')
            result = cli(ROOT / 'scripts/sync_skill_resources.py', root, '--check')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'Orphan generated resource', result.stdout)
            self.assertEqual(generated.read_text(encoding='utf-8'), 'print(1)')
            self.assertFalse((skill / 'scripts/new.py').exists())


if __name__ == '__main__':
    unittest.main()
