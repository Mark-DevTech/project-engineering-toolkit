#!/usr/bin/env python3
"""Validate a project profile and its process index within repository boundaries."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from process_index_validation import document_path, scan_records, validate_index, verification_warnings

REQ_PATHS = ('guardrails', 'documentation', 'skill_overrides', 'workflow_dir',
             'process_library_root', 'process_index')


def validate(repo: Path, check_sources=False):
    repo = repo.resolve()
    errors, warnings = [], []
    try:
        profile = document_path(repo, '.ai/project.json')
        data = json.loads(profile.read_text(encoding='utf-8'))
        if not isinstance(data, dict) or type(data.get('schema_version')) is not int or data['schema_version'] != 1:
            raise ValueError('unsupported or invalid project profile')
        for key in ('project_id', 'project_name', 'profile_version'):
            if key not in data:
                errors.append(f'project.json missing {key}')
        paths = data.get('paths')
        if not isinstance(paths, dict):
            raise ValueError('profile paths must be an object')
        resolved = {}
        for key in REQ_PATHS:
            try:
                path = document_path(repo, paths.get(key))
                resolved[key] = path
                if not path.exists():
                    warnings.append(f'paths.{key} does not exist')
            except ValueError as exc:
                errors.append(f'paths.{key}: {exc}')
        root = resolved.get('process_library_root')
        index = resolved.get('process_index')
        records = scan_records(root) if root and root.is_dir() else {}
        if index and index.is_file():
            if not root or not root.is_dir():
                errors.append('Cannot validate index without its process library')
            else:
                contents = json.loads(index.read_text(encoding='utf-8'))
                errors.extend(validate_index(contents, root, records))
        for pid, (path, record) in records.items():
            warnings.extend(f'{path}: {message}' for message in verification_warnings(record))
            for related in record.get('related_processes') or []:
                if related not in records:
                    warnings.append(f'{path}: related process missing: {related}')
            if check_sources:
                for source in record.get('sources') or []:
                    target = document_path(repo, source['path'])
                    if not target.is_file():
                        warnings.append(f'{path}: source missing: {source["path"]}')
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
        errors.append(str(exc))
        records = {}
    return errors, warnings, len(records)


def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo_root', type=Path)
    parser.add_argument('--check-process-sources', action='store_true')
    args = parser.parse_args()
    errors, warnings, count = validate(args.repo_root, args.check_process_sources)
    for warning in warnings:
        print('WARNING:', warning)
    for error in errors:
        print('ERROR:', error)
    print(f'Profile validation: {len(errors)} error(s), {len(warnings)} warning(s), {count} process(es)')
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(main())
