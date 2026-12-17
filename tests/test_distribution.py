import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ManifestValidationTests(unittest.TestCase):
    def validate(self, change):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'toolkit'
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('.git', '__pycache__'))
            change(root)
            return subprocess.run(
                [sys.executable, str(root / 'scripts/validate_toolkit.py'), str(root)],
                capture_output=True, text=True,
            )

    def test_claude_version_drift_is_rejected(self):
        def change(root):
            path = root / '.claude-plugin/plugin.json'
            manifest = json.loads(path.read_text(encoding='utf-8'))
            manifest['version'] = '99.0.0'
            path.write_text(json.dumps(manifest), encoding='utf-8')
        result = self.validate(change)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('Manifest version mismatch', result.stdout)
        self.assertIn('.claude-plugin/plugin.json', result.stdout)

    def test_missing_claude_manifest_is_rejected(self):
        result = self.validate(lambda root: (root / '.claude-plugin/plugin.json').unlink())
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('Missing required file', result.stdout)

    def test_current_version_needs_changelog_entry(self):
        result = self.validate(lambda root: (root / 'CHANGELOG.md').write_text('# Changelog\n', encoding='utf-8'))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('CHANGELOG.md', result.stdout)

    def test_stale_local_resource_is_rejected(self):
        def change(root):
            path = root / 'skills/debug-root-cause/references/project-context.md'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('Stale guidance\n', encoding='utf-8')
        result = self.validate(change)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('Stale skill resource', result.stdout)


class StandaloneSkillTests(unittest.TestCase):
    def test_each_skill_keeps_local_links_inside_its_folder(self):
        for source in sorted((ROOT / 'skills').iterdir()):
            if not source.is_dir():
                continue
            with self.subTest(skill=source.name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / source.name
                shutil.copytree(source, root)
                for document in root.rglob('*.md'):
                    for link in re.findall(r'\[[^\]]*\]\(([^)]+)\)', document.read_text(encoding='utf-8')):
                        if '://' in link or link.startswith('#'):
                            continue
                        target = (document.parent / link.split('#', 1)[0]).resolve()
                        self.assertTrue(target.is_relative_to(root.resolve()), f'{document}: {link} escapes skill')
                        self.assertTrue(target.is_file(), f'{document}: {link} missing')

    def test_query_scripts_work_without_the_toolkit(self):
        index = ROOT / 'examples/generic-project/.ai/knowledge/processes/index.json'
        expected = subprocess.run(
            [sys.executable, str(ROOT / 'scripts/query_process_index.py'), str(index), 'list tasks', '--limit', '1'],
            check=True, capture_output=True, text=True,
        ).stdout
        for name in ('find-project-process', 'debug-root-cause', 'create-implementation-plan'):
            with self.subTest(skill=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / name
                shutil.copytree(ROOT / 'skills' / name, root)
                result = subprocess.run(
                    [sys.executable, str(root / 'scripts/query_process_index.py'), str(index), 'list tasks', '--limit', '1'],
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, expected)


if __name__ == '__main__':
    unittest.main()
