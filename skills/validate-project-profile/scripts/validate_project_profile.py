#!/usr/bin/env python3
"""Validate a project profile without following paths outside the repository."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

REQ_PATHS = ('guardrails', 'documentation', 'skill_overrides', 'workflow_dir',
             'process_library_root', 'process_index')
EXCLUDED = {'.git', '.venv', 'venv', 'node_modules', 'vendor', 'dist', 'build',
            'coverage', '__pycache__', '.aws', '.ssh', 'secrets', 'credentials'}


def inside(base: Path, value) -> Path | None:
    if not isinstance(value, str) or not value or Path(value).is_absolute() or '..' in Path(value).parts:
        return None
    target = (base / value).resolve()
    return target if target.is_relative_to(base.resolve()) else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo_root', type=Path)
    parser.add_argument('--check-process-sources', action='store_true')
    args = parser.parse_args()
    repo = args.repo_root.resolve()
    errors, warnings, metas = [], [], {}
    profile = inside(repo, '.ai/project.json')
    if profile is None or not profile.is_file():
        print('ERROR: missing or unsafe .ai/project.json')
        return 1
    try:
        data = json.loads(profile.read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise ValueError('profile must be an object')
    except (OSError, ValueError) as exc:
        print('ERROR: invalid project.json:', exc)
        return 1
    if data.get('schema_version') != 1:
        errors.append('unsupported profile schema_version')
    for key in ('project_id', 'project_name', 'profile_version'):
        if key not in data:
            errors.append(f'project.json missing {key}')
    paths = data.get('paths')
    if not isinstance(paths, dict):
        paths = {}
    resolved = {}
    for key in REQ_PATHS:
        path = inside(repo, paths.get(key))
        if path is None:
            errors.append(f'paths.{key} missing or unsafe')
        else:
            resolved[key] = path
            if not path.exists():
                warnings.append(f'paths.{key} does not exist')
    root = resolved.get('process_library_root')
    if root and root.is_dir():
        for directory, dirs, files in os.walk(root, followlinks=False):
            base = Path(directory)
            dirs[:] = sorted(d for d in dirs if d.lower() not in EXCLUDED
                             and not d.lower().startswith('.env') and not (base / d).is_symlink())
            if 'process.json' not in files or (base / 'process.json').is_symlink():
                continue
            path = base / 'process.json'
            try:
                record = json.loads(path.read_text(encoding='utf-8'))
                pid = record.get('id')
                if not isinstance(pid, str) or not pid:
                    raise ValueError('missing id')
                if pid in metas:
                    errors.append(f'duplicate process id: {pid}')
                metas[pid] = (path, record)
                overview = inside(base, (record.get('documents') or {}).get('overview'))
                if overview is None or not overview.is_file():
                    warnings.append(f'{path}: missing or unsafe overview')
                for source in record.get('sources') or []:
                    value = source.get('path') if isinstance(source, dict) else None
                    target = inside(repo, value)
                    if target is None:
                        errors.append(f'{path}: unsafe source path')
                    elif args.check_process_sources and not target.is_file():
                        warnings.append(f'{path}: source missing: {value}')
            except (OSError, ValueError, TypeError, AttributeError) as exc:
                errors.append(f'{path}: {exc}')
    for path, record in metas.values():
        for rel in record.get('related_processes') or []:
            if not isinstance(rel, str) or rel not in metas:
                warnings.append(f'{path}: related process missing: {rel}')
    index = resolved.get('process_index')
    if index and index.is_file():
        try:
            contents = json.loads(index.read_text(encoding='utf-8'))
            entries = contents.get('processes', [])
            ids = {entry['id'] for entry in entries}
            if len(ids) != len(entries):
                errors.append('process index has duplicate IDs')
            if set(metas) - ids:
                warnings.append('process index missing: ' + ', '.join(sorted(set(metas) - ids)))
            if ids - set(metas):
                warnings.append('process index has orphan entries: ' + ', '.join(sorted(ids - set(metas))))
            indexed_fields = ('id', 'title', 'status', 'aliases', 'domains', 'roles', 'layers',
                              'keywords', 'entry_points', 'related_processes', 'sources', 'documents', 'last_verified')
            for entry in entries:
                record = metas.get(entry['id'])
                if record and any(entry.get(key) != record[1].get(key) for key in indexed_fields):
                    warnings.append(f'process index record is stale: {entry["id"]}')
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            errors.append(f'invalid process index: {exc}')
    for warning in warnings:
        print('WARNING:', warning)
    for error in errors:
        print('ERROR:', error)
    print(f'Profile validation: {len(errors)} error(s), {len(warnings)} warning(s), {len(metas)} process(es)')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
