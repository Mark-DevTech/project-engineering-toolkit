"""Portable validation shared by process-index tools and standalone skills."""
from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path, PurePosixPath
import re

FIELDS = ('id', 'title', 'status', 'aliases', 'domains', 'roles', 'layers',
          'keywords', 'entry_points', 'related_processes', 'sources', 'documents', 'last_verified')
STATUSES = {'current', 'stale', 'unverified', 'deprecated'}
EXCLUDED = {'.git', '.venv', 'venv', 'node_modules', 'vendor', 'dist', 'build',
            'coverage', '__pycache__', '.aws', '.ssh', 'secrets', 'credentials'}
ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')


def relative_path(value) -> bool:
    if (not isinstance(value, str) or not value or '\\' in value or ':' in value
            or any(ord(char) < 32 for char in value)):
        return False
    path = PurePosixPath(value)
    return not path.is_absolute() and all(part not in ('', '.', '..') for part in value.split('/'))


def document_path(base: Path, value) -> Path:
    if not relative_path(value):
        raise ValueError(f'Invalid relative document path: {value!r}')
    target = base / value
    if not target.resolve().is_relative_to(base.resolve()):
        raise ValueError(f'Document path escapes its scope: {value!r}')
    if any(p.is_symlink() or getattr(p, 'is_junction', lambda: False)()
           for p in (target, *target.parents) if p != base and p.is_relative_to(base)):
        raise ValueError(f'Symlink document path: {value!r}')
    return target


def metadata_files(root: Path):
    def fail(error):
        raise error

    for directory, dirs, files in os.walk(root, followlinks=False, onerror=fail):
        base = Path(directory)
        dirs[:] = sorted(d for d in dirs if d.lower() not in EXCLUDED and not d.lower().startswith('.env'))
        for name in dirs:
            path = base / name
            if path.is_symlink() or getattr(path, 'is_junction', lambda: False)():
                raise ValueError(f'Cannot safely scan linked directory: {path}')
        if 'process.json' in files:
            path = base / 'process.json'
            if path.is_symlink():
                raise ValueError(f'Cannot safely read linked metadata: {path}')
            yield path


def check_entry(entry, *, indexed=False) -> list[str]:
    if not isinstance(entry, dict):
        return ['process entry must be an object']
    errors = []
    if (not indexed or 'schema_version' in entry) and (
            type(entry.get('schema_version')) is not int or entry['schema_version'] != 1):
        errors.append('unsupported process metadata schema_version')
    if not isinstance(entry.get('id'), str) or not ID.fullmatch(entry['id']):
        errors.append('invalid process id; use lowercase kebab-case')
    if not isinstance(entry.get('title'), str) or not entry['title'].strip():
        errors.append('missing process title')
    if not isinstance(entry.get('status'), str) or entry['status'] not in STATUSES:
        errors.append('invalid process status')
    documents = entry.get('documents')
    if not isinstance(documents, dict) or not relative_path(documents.get('overview')):
        errors.append('invalid documents.overview')
    elif any(not relative_path(value) for value in documents.values()):
        errors.append('invalid document reference')
    for field in ('aliases', 'domains', 'roles', 'layers', 'keywords', 'entry_points', 'related_processes'):
        value = entry.get(field)
        if value is not None and (not isinstance(value, list) or any(not isinstance(x, str) for x in value)):
            errors.append(f'invalid {field}')
    sources = entry.get('sources')
    if sources is not None and (not isinstance(sources, list) or any(
            not isinstance(s, dict) or not relative_path(s.get('path')) or
            ('symbols' in s and (not isinstance(s['symbols'], list) or
                                 any(not isinstance(x, str) for x in s['symbols']))) for s in sources)):
        errors.append('invalid sources')
    verified = entry.get('last_verified')
    if verified is not None:
        if not isinstance(verified, dict):
            errors.append('invalid last_verified')
        else:
            for field in ('commit', 'date'):
                value = verified.get(field)
                if value is not None and (not isinstance(value, str) or not value.strip()):
                    errors.append(f'invalid last_verified.{field}')
            value = verified.get('date')
            if isinstance(value, str):
                try:
                    if date.fromisoformat(value).isoformat() != value:
                        raise ValueError()
                except ValueError:
                    errors.append('invalid last_verified.date; use YYYY-MM-DD')
            evidence = verified.get('evidence')
            if evidence is not None and (not isinstance(evidence, list) or any(
                    not isinstance(item, str) or not item.strip() for item in evidence)):
                errors.append('invalid last_verified.evidence')
    return errors


def verification_warnings(entry: dict) -> list[str]:
    """Qualify recorded evidence without asserting current source or runtime correctness."""
    if entry.get('status') != 'current':
        return []
    verified = entry.get('last_verified') or {}
    if not isinstance(verified, dict):
        verified = {}
    warnings = []
    if not entry.get('sources'):
        warnings.append('current record has no source references')
    if not verified.get('date'):
        warnings.append('current record has no verification date')
    if not (verified.get('commit') or verified.get('evidence')):
        warnings.append('current record has no verification revision or alternative evidence')
    return warnings


def knowledge_confidence(entry: dict) -> str:
    """Describe metadata evidence only. Source and runtime checks remain separate."""
    if entry.get('status') != 'current':
        return entry.get('status', 'unverified')
    return 'incomplete' if verification_warnings(entry) else 'evidence-recorded'


def record_errors(path: Path, data) -> list[str]:
    errors = check_entry(data)
    if errors:
        return errors
    for value in data['documents'].values():
        try:
            if not document_path(path.parent, value).is_file():
                errors.append(f'missing document {value}')
        except (ValueError, OSError, RuntimeError) as exc:
            errors.append(str(exc))
    return errors


def scan_records(root: Path) -> dict:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError('Process root does not exist')
    records, owners = {}, {}
    for path in metadata_files(root):
        data = json.loads(path.read_text(encoding='utf-8'))
        errors = record_errors(path, data)
        if errors:
            raise ValueError(f'{path}: {"; ".join(errors)}')
        pid = data['id']
        if pid in records:
            raise ValueError(f'duplicate process id: {pid}')
        overview = document_path(path.parent, data['documents']['overview']).resolve()
        if overview in owners:
            raise ValueError(f'Conflicting overview ownership: {path} and {owners[overview]}')
        owners[overview] = path
        records[pid] = (path, data)
    return records


def index_entry(root: Path, path: Path, data: dict) -> dict:
    entry = {key: data.get(key) for key in FIELDS}
    entry['path'] = (path.parent / data['documents']['overview']).relative_to(root).as_posix()
    return entry


def index_shape(data) -> list[str]:
    if not isinstance(data, dict) or set(data) != {'schema_version', 'processes'}:
        return ['expected a schema_version and processes index object']
    if type(data['schema_version']) is not int or data['schema_version'] != 1:
        return ['unsupported process index schema_version']
    if not isinstance(data['processes'], list):
        return ['processes must be an array']
    errors, ids = [], set()
    for entry in data['processes']:
        problems = check_entry(entry, indexed=True)
        if isinstance(entry, dict):
            if not set(FIELDS).issubset(entry):
                problems.append('missing index entry fields')
            path = entry.get('path')
            if not relative_path(path):
                problems.append('invalid indexed path')
            elif isinstance(entry.get('documents'), dict):
                overview = entry['documents'].get('overview')
                if relative_path(overview) and not (path == overview or path.endswith('/' + overview)):
                    problems.append('indexed path does not match overview')
            pid = entry.get('id')
            if isinstance(pid, str):
                if pid in ids:
                    problems.append('duplicate process id')
                ids.add(pid)
        errors.extend(problems)
    return errors


def validate_index(data, root: Path, records: dict) -> list[str]:
    errors = index_shape(data)
    if errors:
        return errors
    root = root.resolve()
    indexed = {entry['id']: entry for entry in data['processes']}
    if set(records) - set(indexed):
        errors.append('index missing IDs: ' + ', '.join(sorted(set(records) - set(indexed))))
    if set(indexed) - set(records):
        errors.append('index has orphan IDs: ' + ', '.join(sorted(set(indexed) - set(records))))
    for pid, entry in indexed.items():
        try:
            if not document_path(root, entry['path']).is_file():
                errors.append(f'{pid}: indexed document missing')
        except ValueError as exc:
            errors.append(f'{pid}: {exc}')
        if pid in records:
            path, record = records[pid]
            if entry != index_entry(root, path, record):
                errors.append(f'{pid}: index differs from structured metadata or document path')
    return errors
