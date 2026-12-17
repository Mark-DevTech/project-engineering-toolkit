#!/usr/bin/env python3
"""Build a version-1 process index from structured metadata, with safe previews."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

FIELDS = ['id', 'title', 'status', 'aliases', 'domains', 'roles', 'layers',
          'keywords', 'entry_points', 'related_processes', 'sources', 'documents', 'last_verified']
EXCLUDED = {'.git', '.venv', 'venv', 'node_modules', 'vendor', 'dist', 'build',
            'coverage', '__pycache__', '.aws', '.ssh', 'secrets', 'credentials'}


def metadata_files(root: Path):
    for directory, dirs, files in os.walk(root, followlinks=False):
        base = Path(directory)
        dirs[:] = sorted(d for d in dirs if d.lower() not in EXCLUDED
                         and not d.lower().startswith('.env') and not (base / d).is_symlink())
        if 'process.json' in files and not (base / 'process.json').is_symlink():
            yield base / 'process.json'


def build(root: Path) -> dict:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError('Process root does not exist')
    entries, ids = [], set()
    for meta in metadata_files(root):
        data = json.loads(meta.read_text(encoding='utf-8'))
        pid = data.get('id')
        if not isinstance(pid, str) or not pid or pid in ids:
            raise ValueError(f'Missing or duplicate process id in {meta}')
        ids.add(pid)
        overview = (data.get('documents') or {}).get('overview', 'README.md')
        if not isinstance(overview, str) or Path(overview).is_absolute() or '..' in Path(overview).parts:
            raise ValueError(f'Invalid overview path in {meta}')
        document = meta.parent / overview
        if document.is_symlink() or not document.resolve().is_relative_to(root) or not document.is_file():
            raise ValueError(f'Missing or unsafe overview in {meta}')
        entry = {key: data.get(key) for key in FIELDS}
        entry['path'] = document.relative_to(root).as_posix()
        entries.append(entry)
    return {'schema_version': 1, 'processes': entries}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('process_root', type=Path)
    parser.add_argument('--output', type=Path, help='Index path within the process root')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true', help='Print proposed index')
    mode.add_argument('--check', action='store_true', help='Check index without writing')
    parser.add_argument('--replace', action='store_true', help='Authorize replacing an existing index')
    args = parser.parse_args()
    try:
        root = args.process_root.resolve()
        output = args.output or root / 'index.json'
        absolute = output.absolute()
        if (any(p.is_symlink() for p in (absolute, *absolute.parents) if p.is_relative_to(root))
                or not output.resolve().is_relative_to(root)
                or output.suffix.lower() != '.json' or output.name.lower() == 'process.json'):
            raise ValueError('Index output must be a non-symlink file inside the process root')
        payload = json.dumps(build(root), indent=2, ensure_ascii=False) + '\n'
        if args.dry_run:
            print(payload, end='')
        elif args.check:
            if not output.is_file() or output.read_text(encoding='utf-8') != payload:
                print(f'Stale or missing index: {output}')
                return 1
            print(f'Index current: {output}')
        else:
            if output.exists() and not args.replace:
                raise ValueError('Index exists; use --replace only when replacement is authorized')
            if output.exists():
                existing = json.loads(output.read_text(encoding='utf-8'))
                if not isinstance(existing, dict) or not isinstance(existing.get('processes'), list):
                    raise ValueError('Refusing to replace a file that is not a process index')
            output.write_text(payload, encoding='utf-8', newline='\n')
            print(f'Wrote index: {output}')
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
