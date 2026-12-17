#!/usr/bin/env python3
"""Validate structured process records and their index without changing files."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from build_process_index import build, metadata_files

REQUIRED = ['schema_version', 'id', 'title', 'status', 'aliases', 'domains', 'roles',
            'layers', 'keywords', 'entry_points', 'related_processes', 'sources',
            'documents', 'last_verified']
VALID_STATUS = {'current', 'stale', 'unverified', 'deprecated'}


def safe_reference(base: Path, value: str) -> Path | None:
    if not isinstance(value, str) or not value or Path(value).is_absolute() or '..' in Path(value).parts:
        return None
    target = (base / value).resolve()
    return target if target.is_relative_to(base.resolve()) else None


def validate(root: Path, repo: Path | None = None, check_sources: bool = False):
    root = root.resolve()
    errors, warnings, metas = [], [], {}
    if not root.is_dir():
        return ['Process root does not exist'], warnings, 0
    if check_sources and repo is None:
        return ['--check-sources requires --repo-root'], warnings, 0
    for path in metadata_files(root):
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(data, dict):
                raise ValueError('record must be an object')
            missing = [key for key in REQUIRED if key not in data]
            if missing:
                errors.append(f'{path}: missing fields: {", ".join(missing)}')
            pid = data.get('id')
            if not isinstance(pid, str) or not pid:
                errors.append(f'{path}: missing or invalid id')
                continue
            if pid in metas:
                errors.append(f'duplicate process id: {pid}')
            metas[pid] = (path, data)
            if data.get('status') not in VALID_STATUS:
                errors.append(f'{path}: invalid status')
            documents = data.get('documents') or {}
            if not isinstance(documents, dict) or not documents.get('overview'):
                errors.append(f'{path}: documents.overview is required')
            else:
                for name, value in documents.items():
                    target = safe_reference(path.parent, value)
                    if target is None or not target.is_file():
                        errors.append(f'{path}: missing or unsafe document {name}')
            for source in data.get('sources') or []:
                value = source.get('path') if isinstance(source, dict) else None
                target = safe_reference(repo, value) if repo else None
                if not isinstance(value, str) or not value or Path(value).is_absolute() or '..' in Path(value).parts:
                    errors.append(f'{path}: unsafe source path')
                elif check_sources and (target is None or not target.is_file()):
                    warnings.append(f'{path}: source missing or unsafe: {value}')
        except (OSError, ValueError, TypeError) as exc:
            errors.append(f'{path}: {exc}')
    for path, data in metas.values():
        for related in data.get('related_processes') or []:
            if not isinstance(related, str) or related not in metas:
                warnings.append(f'{path}: related process not found: {related}')
    index = root / 'index.json'
    if index.exists():
        try:
            if index.is_symlink():
                raise ValueError('symlink index is not supported')
            actual = json.loads(index.read_text(encoding='utf-8'))
            if actual != build(root):
                warnings.append(f'{index}: index differs from structured metadata; preview a rebuild')
        except (OSError, ValueError, TypeError, AttributeError) as exc:
            errors.append(f'{index}: {exc}')
    return errors, warnings, len(metas)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('process_root', type=Path)
    parser.add_argument('--repo-root', type=Path)
    parser.add_argument('--check-sources', action='store_true')
    args = parser.parse_args()
    errors, warnings, count = validate(args.process_root, args.repo_root.resolve() if args.repo_root else None,
                                       args.check_sources)
    for warning in warnings:
        print('WARNING:', warning)
    for error in errors:
        print('ERROR:', error)
    print(f'Validated {count} process records: {len(errors)} error(s), {len(warnings)} warning(s)')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
