#!/usr/bin/env python3
"""Preview provisional process metadata from explicitly selected Markdown roots."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys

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
    if any(p.is_symlink() for p in (absolute, *absolute.parents) if p != repo and p.is_relative_to(repo)):
        return None
    if not absolute.resolve().is_relative_to(repo):
        return None
    return absolute


def discover(repo: Path, roots: list[str], max_depth: int = 4, max_files: int = 500) -> dict:
    repo = repo.resolve()
    if not repo.is_dir() or not roots or not 0 <= max_depth <= 20 or not 1 <= max_files <= 10000:
        raise ValueError('Provide a repository, explicit roots, depth 0-20 and file limit 1-10000')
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
    proposals = []
    for path in sorted(files):
        rel = path.relative_to(repo).as_posix()
        try:
            # Bound reads to keep unusually large documents out of the discovery pass.
            if path.stat().st_size > 1_000_000:
                warnings.append(f'Skipped large document: {rel}')
                continue
            content = path.read_text(encoding='utf-8')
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
        slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-') or 'process'
        shared = path.stem.startswith('_') or 'dependenc' in path.stem.lower()
        is_map = path.name.lower() == 'readme.md' and len(links) > 1 and not sources
        proposals.append({
            'document': rel, 'kind': 'shared' if shared else 'map' if is_map else 'candidate',
            'headings': headings, 'proposed': {
                'schema_version': 1, 'id': slug, 'title': title, 'status': 'unverified',
                'aliases': [], 'domains': [], 'roles': [], 'layers': [], 'keywords': [],
                'entry_points': [], 'related_processes': [],
                'sources': [{'path': p, 'symbols': []} for p in sorted(sources)],
                'documents': {'overview': path.name},
                'last_verified': {'commit': None, 'date': None},
            },
            'linked_documents': sorted(links), 'missing_references': sorted(missing),
        })
    return {'proposals': proposals, 'warnings': warnings}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo_root', type=Path)
    parser.add_argument('docs', nargs='+', help='Repository-relative Markdown files or directories')
    parser.add_argument('--max-depth', type=int, default=4)
    parser.add_argument('--max-files', type=int, default=500)
    args = parser.parse_args()
    try:
        result = discover(args.repo_root, args.docs, args.max_depth, args.max_files)
    except (OSError, ValueError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
