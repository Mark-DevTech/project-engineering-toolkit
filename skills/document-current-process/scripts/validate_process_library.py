#!/usr/bin/env python3
"""Validate process records and their index without modifying files."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from process_index_validation import document_path, scan_records, validate_index, verification_warnings


def validate(root: Path, repo: Path | None = None, check_sources: bool = False):
    root = root.resolve()
    errors, warnings = [], []
    if check_sources and repo is None:
        return ['--check-sources requires --repo-root'], warnings, 0
    if repo is not None and not root.is_relative_to(repo.resolve()):
        return ['Process root escapes repository'], warnings, 0
    try:
        records = scan_records(root)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        return [str(exc)], warnings, 0
    for pid, (path, data) in records.items():
        warnings.extend(f'{path}: {message}' for message in verification_warnings(data))
        for related in data.get('related_processes') or []:
            if related not in records:
                warnings.append(f'{path}: related process not found: {related}')
        if check_sources:
            for source in data.get('sources') or []:
                try:
                    target = document_path(repo.resolve(), source['path'])
                    if not target.is_file():
                        warnings.append(f'{path}: source missing: {source["path"]}')
                except ValueError as exc:
                    errors.append(f'{path}: {exc}')
    index = root / 'index.json'
    if index.is_symlink():
        errors.append('Unsafe index symlink')
    elif index.exists():
        try:
            data = json.loads(index.read_text(encoding='utf-8'))
            errors.extend(validate_index(data, root, records))
        except (OSError, ValueError, TypeError) as exc:
            errors.append(f'invalid index: {exc}')
    return errors, warnings, len(records)


def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('process_root', type=Path)
    parser.add_argument('--repo-root', type=Path)
    parser.add_argument('--check-sources', action='store_true')
    args = parser.parse_args()
    errors, warnings, count = validate(args.process_root, args.repo_root, args.check_sources)
    for warning in warnings:
        print('WARNING:', warning)
    for error in errors:
        print('ERROR:', error)
    print(f'Validated {count} process records: {len(errors)} error(s), {len(warnings)} warning(s)')
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(main())
