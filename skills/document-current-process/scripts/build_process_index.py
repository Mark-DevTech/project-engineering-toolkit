#!/usr/bin/env python3
"""Build a schema-v1 process index with guarded, atomic replacement."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

sys.dont_write_bytecode = True
from process_index_validation import index_entry, index_shape, scan_records


def build(root: Path) -> dict:
    root = root.resolve()
    records = scan_records(root)
    entries = [index_entry(root, path, data) for path, data in records.values()]
    return {'schema_version': 1, 'processes': entries}


def atomic_write(destination: Path, payload: str) -> None:
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='\n',
                                         dir=destination.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        if destination.exists():
            os.chmod(temporary, stat.S_IMODE(destination.stat().st_mode))
        os.replace(temporary, destination)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def output_path(root: Path, output: Path | None) -> Path:
    path = Path(os.path.abspath(output or root / 'index.json'))
    if (not path.is_relative_to(root) or path.suffix.lower() != '.json'
            or path.name.lower() == 'process.json'):
        raise ValueError('Index output must be a JSON file inside the process root')
    if any(p.is_symlink() or getattr(p, 'is_junction', lambda: False)()
           for p in (path, *path.parents) if p != root and p.is_relative_to(root)):
        raise ValueError('Index output must not traverse links')
    if not path.resolve().is_relative_to(root):
        raise ValueError('Index output escapes the process root')
    return path


def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('process_root', type=Path)
    parser.add_argument('--output', type=Path, help='Index path within the process root')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true', help='Print the proposed index')
    mode.add_argument('--check', action='store_true', help='Check without writing')
    parser.add_argument('--replace', action='store_true', help='Authorize replacement of an existing index')
    parser.add_argument('--allow-removals', action='store_true',
                        help='Authorize dropping existing IDs, including clearing the index')
    args = parser.parse_args()
    try:
        root = args.process_root.resolve()
        output = output_path(root, args.output)
        proposed = build(root)
        problems = index_shape(proposed)
        if problems:
            raise ValueError('; '.join(problems))
        payload = json.dumps(proposed, indent=2, ensure_ascii=False) + '\n'
        if args.dry_run:
            print(payload, end='')
        elif args.check:
            if not output.is_file() or output.read_text(encoding='utf-8') != payload:
                print(f'Stale or missing index: {output}')
                return 1
            print(f'Index current: {output}')
        else:
            if output.exists():
                if not args.replace:
                    raise ValueError('Index exists; use --replace only when replacement is authorized')
                existing = json.loads(output.read_text(encoding='utf-8'))
                problems = index_shape(existing)
                if problems:
                    raise ValueError('Refusing to replace an unrecognized index: ' + '; '.join(problems)
                                     + '. Preserve the file and migrate to a new index path.')
                if not existing['processes'] and output.name.lower() != 'index.json':
                    raise ValueError('An empty index at a nonstandard path is ambiguous; use index.json')
                previous_ids = {entry['id'] for entry in existing['processes']}
                next_ids = {entry['id'] for entry in proposed['processes']}
                if previous_ids - next_ids and not args.allow_removals:
                    raise ValueError('Replacement would remove process IDs; inspect the preview and use '
                                     '--allow-removals only when authorized')
            atomic_write(output, payload)
            print(f'Wrote index: {output}')
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
