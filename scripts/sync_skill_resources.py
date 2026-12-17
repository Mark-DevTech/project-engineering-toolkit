#!/usr/bin/env python3
"""Synchronize declared standalone resources. Use --check for a read-only check."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

INVENTORY = 'scripts/skill_resource_inventory.json'


def digest(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def contained(base: Path, relative: str) -> Path:
    """Reject absolute paths, traversal and symlinks in generated paths."""
    path = Path(relative)
    if not relative or path.is_absolute() or '..' in path.parts or '\\' in relative or ':' in relative:
        raise ValueError(f'Invalid portable path: {relative!r}')
    target = base / path
    if any(p.is_symlink() or getattr(p, 'is_junction', lambda: False)()
           for p in (target, *target.parents) if p != base and p.is_relative_to(base)):
        raise ValueError(f'Symlink not allowed: {target}')
    if not target.resolve().is_relative_to(base.resolve()):
        raise ValueError(f'Path escapes {base}: {relative}')
    return target


def render(root: Path, source: str, transform: str) -> str:
    text = contained(root, source).read_text(encoding='utf-8')
    replacements = {
        'copy': (),
        'reference': (),
        'context': (
            ('See [host adapters](HOST-ADAPTERS.md).',
             'Packaging details are in `docs/HOST-ADAPTERS.md` in a full toolkit checkout; they are not required for standalone use.'),
            ('<toolkit-root>/scripts/', '<skill-root>/scripts/'),
        ),
        'retrieval': (
            ('<toolkit-root>/scripts/', '<skill-root>/scripts/'),
            ('Skill-local query commands are self-contained copies of the canonical utility synchronized by `scripts/sync_skill_resources.py`. Copy the whole skill folder for standalone use; retain the full toolkit tree for plugin workflows.',
             'The skill-local query command is self-contained. Its implementation is synchronized from the canonical toolkit utility.'),
        ),
        'contract': (
            ('[shared implementation orchestration](IMPLEMENTATION-ORCHESTRATION.md)', 'shared implementation orchestration'),
            ('[New Feature Workflow](../workflows/new-feature.md)', 'New Feature Workflow'),
            ('[Bug Fix Workflow](../workflows/bug-fix.md)', 'Bug Fix Workflow'),
        ),
    }
    if transform not in replacements:
        raise ValueError(f'Unknown resource transform: {transform}')
    for old, new in replacements[transform]:
        text = text.replace(old, new)
    if transform in ('context', 'retrieval', 'reference'):
        text = f'<!-- Generated from {source}; update the canonical source and run scripts/sync_skill_resources.py. -->\n\n' + text
    return text


def expected_resources(root: Path) -> dict[Path, str]:
    root = root.resolve()
    mapping = json.loads(contained(root, 'scripts/skill_resources.json').read_text(encoding='utf-8'))
    resources = {}
    for item in mapping['resources']:
        skill = item['skill']
        if not isinstance(skill, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', skill):
            raise ValueError(f'Invalid skill name: {skill!r}')
        folder = contained(root, f'skills/{skill}')
        if not (folder / 'SKILL.md').is_file() or (folder / 'SKILL.md').is_symlink():
            raise ValueError(f'Missing skill: {skill}')
        destination = item['destination']
        parts = Path(destination).parts
        if len(parts) < 2 or parts[0] not in ('references', 'scripts', 'assets'):
            raise ValueError('Generated resources must be inside references, scripts or assets')
        path = contained(folder, destination)
        if path.exists() and not path.is_file():
            raise ValueError(f'Resource destination is not a file: {path}')
        if path in resources:
            raise ValueError(f'Duplicate resource destination: {path}')
        resources[path] = render(root, item['source'], item.get('transform', 'copy'))
    return resources


def orphaned_resources(root: Path, expected: dict[Path, str]) -> list[Path]:
    """Report generated Markdown no longer owned by the mapping; never delete it."""
    found = []
    for path in (root / 'skills').glob('*/references/*.md'):
        if (any(p.is_symlink() for p in (path, path.parent, path.parent.parent))
                or not path.resolve().is_relative_to(root.resolve()) or path in expected):
            continue
        if path.read_text(encoding='utf-8').startswith('<!-- Generated from '):
            found.append(path)
    return sorted(found)


def owners(root: Path) -> dict[str, dict]:
    mapping = json.loads(contained(root, 'scripts/skill_resources.json').read_text(encoding='utf-8'))
    return {f"skills/{item['skill']}/{item['destination']}":
            {'source': item['source'], 'transform': item.get('transform', 'copy')}
            for item in mapping['resources']}


def inventory(root: Path) -> dict:
    path = contained(root, INVENTORY)
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or data.get('schema_version') != 1 or not isinstance(data.get('resources'), dict):
        raise ValueError('Invalid resource inventory')
    for name, entry in data['resources'].items():
        path = contained(root, name)
        if (not name.startswith('skills/') or len(Path(name).parts) < 4 or
                not isinstance(entry, dict) or not isinstance(entry.get('sha256'), str) or
                not isinstance(entry.get('source'), str) or not isinstance(entry.get('transform'), str)):
            raise ValueError(f'Invalid inventory entry: {name}')
    return data['resources']


def write_inventory(root: Path, expected: dict[Path, str], ownership: dict, preserve_actual=False) -> None:
    entries = {}
    for name, owner in sorted(ownership.items()):
        path = contained(root, name)
        content = path.read_text(encoding='utf-8') if preserve_actual and path.is_file() else expected[path]
        entries[name] = {**owner, 'sha256': digest(content)}
    payload = {'schema_version': 1, 'resources': entries}
    contained(root, INVENTORY).write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8', newline='\n')


def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--check', action='store_true', help='Report drift without writing')
    parser.add_argument('--record-inventory', action='store_true',
                        help='Record reviewed ownership changes without modifying resource files')
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        # Validate the entire mapping before creating or changing any files.
        expected = expected_resources(root)
        ownership = owners(root)
        prior = inventory(root)
        current = {name: {key: entry[key] for key in ('source', 'transform')} for name, entry in prior.items()}
        orphans = set(orphaned_resources(root, expected))
        orphans.update(contained(root, name) for name in prior if name not in ownership and contained(root, name).exists())
        for path in sorted(orphans):
            print(f'Orphan generated resource: {path}; review and remove manually if appropriate')
        if orphans:
            return 1
        if current != ownership:
            if not args.record_inventory:
                print('Resource ownership changed; review mappings and run --record-inventory')
                return 1
            for name in ownership:
                path = contained(root, name)
                if path.is_file():
                    actual = digest(path.read_text(encoding='utf-8'))
                    if actual != digest(expected[path]) and actual != prior.get(name, {}).get('sha256'):
                        raise ValueError(f'Refusing to adopt modified or unrelated file: {name}')
            if args.check:
                return 1
            write_inventory(root, expected, ownership, preserve_actual=True)
            print('Recorded resource ownership; run synchronization to update generated files')
            return 0
        if args.record_inventory:
            print('Ownership already matches the inventory')
            return 0
        stale = []
        inventory_stale = False
        for path, content in expected.items():
            name = path.relative_to(root).as_posix()
            actual = path.read_text(encoding='utf-8') if path.is_file() else None
            if actual == content:
                if digest(content) != prior[name]['sha256']:
                    inventory_stale = True
                continue
            if actual is not None and digest(actual) != prior[name]['sha256']:
                raise ValueError(f'Generated file was independently modified: {name}; review before replacing')
            stale.append(path)
        for path in stale:
            if args.check:
                print(f'Stale skill resource: {path}')
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(expected[path], encoding='utf-8', newline='\n')
                print(f'Synchronized: {path}')
        if (stale or inventory_stale) and not args.check:
            write_inventory(root, expected, ownership)
        if inventory_stale and args.check:
            print('Stale resource inventory hashes; run synchronization after review')
        return 1 if args.check and (stale or inventory_stale) else 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
