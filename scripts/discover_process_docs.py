#!/usr/bin/env python3
"""Preview provisional process metadata from explicitly selected Markdown roots."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
from process_index_validation import (document_path, knowledge_confidence, record_errors,
                                      verification_warnings)

EXCLUDED = {
    '.git', '.svn', '.cache', '.venv', 'venv', 'node_modules', 'vendor',
    'dist', 'build', 'coverage', '__pycache__', 'secrets', 'credentials',
    '.aws', '.ssh', '.env', 'storage', 'target',
}
LINK = re.compile(r'\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)|`([^`\n]+)`')
HEADING = re.compile(r'^#{1,6}\s+(.+?)\s*#*\s*$', re.M)
SOURCE_EXTENSIONS = {'.py', '.php', '.vue', '.ts', '.js', '.tsx', '.sql', '.rb', '.go', '.java', '.cs'}


def excluded(parts) -> bool:
    return any(part.lower() in EXCLUDED or part.lower().startswith(('.env.', 'credentials.', 'secrets.'))
               for part in parts)


def safe_path(repo: Path, path: Path) -> Path | None:
    # Check lexical components before resolving, including links within the repository.
    absolute = Path(os.path.abspath(path))
    if not absolute.is_relative_to(repo):
        return None
    relative = absolute.relative_to(repo)
    if excluded(relative.parts):
        return None
    if any(p.is_symlink() or getattr(p, 'is_junction', lambda: False)()
           for p in (absolute, *absolute.parents) if p != repo and p.is_relative_to(repo)):
        return None
    if not absolute.resolve().is_relative_to(repo):
        return None
    return absolute


def ownership(repo: Path, files: set[Path], warnings: list[str], metrics=None) -> dict:
    """Inspect only metadata in selected documents' ancestor directories."""
    directories = {parent for path in files for parent in path.parents if parent.is_relative_to(repo)}
    claims, ids = {}, {}
    for directory in sorted(directories):
        meta = directory / 'process.json'
        if not meta.exists() and not meta.is_symlink():
            continue
        name = meta.relative_to(repo).as_posix()
        if safe_path(repo, meta) is None:
            warnings.append(f'Unsafe metadata path: {name}')
            continue
        try:
            if metrics is not None:
                metrics['metadata_reads'] += 1
            data = json.loads(meta.read_text(encoding='utf-8'))
            errors = record_errors(meta, data)
            if errors:
                warnings.append(f'Invalid metadata {name}: {"; ".join(errors)}')
            overview = data.get('documents', {}).get('overview') if isinstance(data, dict) else None
            try:
                target = document_path(directory, overview)
            except (ValueError, OSError, RuntimeError):
                continue
            if safe_path(repo, target) is None or target not in files:
                continue
            claims.setdefault(target, []).append((name, data, errors))
            if not errors:
                ids.setdefault(data['id'], []).append(target)
                warnings.extend(f'{name}: {message}' for message in verification_warnings(data))
        except (OSError, ValueError, TypeError, AttributeError) as exc:
            warnings.append(f'Cannot inspect metadata {name}: {exc}')
    ambiguous_ids = {pid for pid, targets in ids.items() if len(targets) > 1}
    result = {}
    for target, owners in claims.items():
        if len(owners) > 1 or any(not errors and data['id'] in ambiguous_ids for _, data, errors in owners):
            names = ', '.join(name for name, _, _ in owners)
            warnings.append(f'Ambiguous metadata ownership for {target.relative_to(repo)}: {names}; resolve duplicate claims or IDs')
            result[target] = ('invalid-metadata', None, None)
        else:
            name, data, errors = owners[0]
            result[target] = ('invalid-metadata' if errors else 'structured', name, None if errors else data)
    return result


def discover(repo: Path, roots: list[str], max_depth: int = 4, max_files: int = 500,
             query: str | None = None, limit: int | None = None, compact: bool = False,
             metrics: dict | None = None) -> dict:
    repo = repo.resolve()
    if not repo.is_dir() or not roots or not 0 <= max_depth <= 20 or not 1 <= max_files <= 10000:
        raise ValueError('Provide a repository, explicit roots, depth 0-20 and file limit 1-10000')
    if limit is not None and limit < 1:
        raise ValueError('Result limit must be positive')
    files = set()
    warnings = []
    limited = False
    for value in roots:
        root = safe_path(repo, repo / value)
        if root is None or root == repo or not root.exists():
            raise ValueError(f'Invalid or missing documentation root: {value}')
        pending = [(root, 0)]
        while pending:
            path, depth = pending.pop()
            if path.is_file():
                if path.suffix.lower() == '.md' and path not in files:
                    if len(files) >= max_files:
                        limited = True
                        break
                    files.add(path)
                continue
            if not path.is_dir():
                continue
            children = []
            for child in sorted(path.iterdir(), key=lambda p: p.name):
                if safe_path(repo, child) is None:
                    continue
                if child.is_dir():
                    if depth < max_depth:
                        children.append((child, depth + 1))
                elif child.suffix.lower() == '.md':
                    children.append((child, depth))
            pending.extend(reversed(children))
    if limited:
        warnings.append('File limit reached; narrow the roots or increase --max-files.')
    if metrics is not None:
        metrics.update(selected=len(files), markdown_parsed=0, metadata_reads=0, duplicate_metadata_reads=0)
    owners = ownership(repo, files, warnings, metrics)
    proposals = []
    for path in sorted(files):
        rel = path.relative_to(repo).as_posix()
        try:
            # Bound reads to keep unusually large documents out of the discovery pass.
            if path.stat().st_size > 1_000_000:
                warnings.append(f'Skipped large document: {rel}')
                continue
            raw = path.read_bytes()
            content = raw.decode('utf-8')
            if metrics is not None:
                metrics['markdown_parsed'] += 1
        except (OSError, UnicodeError) as exc:
            warnings.append(f'Cannot read {rel}: {exc}')
            continue
        headings = HEADING.findall(content)
        title = headings[0] if headings else path.stem.replace('-', ' ').replace('_', ' ').title()
        sources, links, missing = set(), set(), set()
        for match in LINK.finditer(content):
            reference = (match.group(1) or match.group(2)).split('#', 1)[0]
            if not reference or '://' in reference or reference.startswith(('/', '\\')) or ':' in reference:
                continue
            candidate = Path(reference)
            if candidate.suffix.lower() not in SOURCE_EXTENSIONS | {'.md'}:
                continue
            options = [safe_path(repo, repo / candidate), safe_path(repo, path.parent / candidate)]
            target = next((p for p in options if p and p.is_file()), None)
            if target:
                name = target.relative_to(repo).as_posix()
                (links if target.suffix.lower() == '.md' else sources).add(name)
            elif any(p is not None for p in options):
                missing.add(reference)
        # Identity follows the repository-relative path, even when titles collide or change.
        slug = 'doc-' + hashlib.sha256(rel.encode('utf-8')).hexdigest()[:24]
        shared = path.stem.startswith('_') or 'dependenc' in path.stem.lower()
        is_map = path.name.lower() == 'readme.md' and len(links) > 1 and not sources
        row = {
            'document': rel, 'kind': 'shared' if shared else 'map' if is_map else 'candidate',
            'fingerprint': hashlib.sha256(raw).hexdigest(), 'authority': 'discovered',
            'headings': headings, 'proposed': {
                'schema_version': 1, 'id': slug, 'title': title, 'status': 'unverified',
                'aliases': [], 'domains': [], 'roles': [], 'layers': [], 'keywords': [],
                'entry_points': [], 'related_processes': [],
                'sources': [{'path': p, 'symbols': []} for p in sorted(sources)],
                'documents': {'overview': path.name},
                'last_verified': {'commit': None, 'date': None},
            },
            'linked_documents': sorted(links), 'missing_references': sorted(missing),
        }
        record = None
        row['confidence'] = 'unverified'
        if path in owners:
            authority, name, record = owners[path]
            row['authority'] = authority
            if name:
                row['metadata'] = name
            if record:
                row.update(structured_status=record['status'], structured_id=record['id'],
                           confidence=knowledge_confidence(record))
        if query is not None:
            sys.dont_write_bytecode = True
            from query_process_index import score
            searchable = {**(record or row['proposed']),
                          'keywords': [content, rel, *((record or {}).get('keywords') or [])]}
            row['score'] = score(searchable, query)
            if row['score'] <= 0:
                continue
        proposals.append(row)
    if query is not None:
        proposals.sort(key=lambda row: (-row['score'], row['document']))
    if limit is None and query is not None:
        limit = 5
    if limit is not None:
        proposals = proposals[:limit]
    if compact:
        proposals = [{
            'document': row['document'], 'id': row.get('structured_id') or row['proposed']['id'],
            'title': row['proposed']['title'], 'kind': row['kind'], 'authority': row['authority'],
            'status': row.get('structured_status') if row['authority'] == 'structured' else 'unverified',
            'confidence': row['confidence'],
            **({'score': row['score']} if 'score' in row else {}),
        } for row in proposals]
    scope = {'roots': sorted(str(safe_path(repo, repo / value).relative_to(repo).as_posix()) for value in roots),
             'max_depth': max_depth, 'max_files': max_files}
    warning_count = len(warnings)
    if compact and warning_count > 5:
        warnings = [*warnings[:5], f'{warning_count - 5} more warnings; omit --compact for details.']
    return {'proposals': proposals, 'warnings': warnings, 'scope': scope,
            'warning_count': warning_count,
            'complete': not warnings and query is None and limit is None and not compact}


def compare(previous: dict, current: dict) -> dict:
    """Compare complete snapshots of the same scope; hashes indicate possible renames."""
    if (not isinstance(previous, dict) or not previous.get('complete') or not current['complete']
            or previous.get('scope') != current['scope']):
        raise ValueError('Comparison requires complete, unfiltered snapshots with the same scope')
    def entries(snapshot):
        rows = snapshot.get('proposals')
        if not isinstance(rows, list):
            raise ValueError('Invalid snapshot proposals')
        result = {}
        for row in rows:
            if (not isinstance(row, dict) or not isinstance(row.get('document'), str)
                    or not isinstance(row.get('fingerprint'), str) or row['document'] in result):
                raise ValueError('Invalid or duplicate snapshot entry')
            result[row['document']] = row['fingerprint']
        return result
    old, new = entries(previous), entries(current)
    removed, added = set(old) - set(new), set(new) - set(old)
    renamed = []
    for src in sorted(removed):
        matches = [dst for dst in added if new[dst] == old[src]]
        if len(matches) == 1 and sum(old[p] == old[src] for p in removed) == 1:
            dst = matches[0]
            renamed.append({'from': src, 'to': dst})
    removed -= {r['from'] for r in renamed}
    added -= {r['to'] for r in renamed}
    return {'added': sorted(added), 'removed': sorted(removed),
            'changed': sorted(p for p in set(old) & set(new) if old[p] != new[p]), 'renamed': renamed}


def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo_root', type=Path)
    parser.add_argument('docs', nargs='+', help='Repository-relative Markdown files or directories')
    parser.add_argument('--max-depth', type=int, default=4)
    parser.add_argument('--max-files', type=int, default=500)
    parser.add_argument('--query', help='Rank matching documents')
    parser.add_argument('--limit', type=int, help='Maximum results; queries default to 5')
    parser.add_argument('--compact', action='store_true', help='Return paths and match information only')
    parser.add_argument('--compare', type=Path, help='Compare a complete prior JSON snapshot inside the repository')
    args = parser.parse_args()
    try:
        result = discover(args.repo_root, args.docs, args.max_depth, args.max_files,
                          args.query, args.limit, args.compact)
        if args.compare:
            repo = args.repo_root.resolve()
            snapshot = safe_path(repo, repo / args.compare)
            if snapshot is None or not snapshot.is_file():
                raise ValueError('Comparison snapshot must be inside the repository')
            previous = json.loads(snapshot.read_text(encoding='utf-8'))
            result['changes'] = compare(previous, result)
    except (OSError, ValueError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
