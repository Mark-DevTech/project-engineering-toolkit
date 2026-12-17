#!/usr/bin/env python3
"""Measure bounded legacy discovery on a synthetic temporary library."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import tempfile
import time

sys.dont_write_bytecode = True
from discover_process_docs import discover


def populate(root: Path, count: int) -> None:
    source = root / 'src/handlers.py'
    source.parent.mkdir()
    source.write_text('def handle():\n    return True\n', encoding='utf-8')
    for number in range(count):
        topic = 'dispatch' if number % 20 == 0 else 'collection'
        folder = root / 'docs' / f'process-{number:05}'
        nested = folder / 'documentation' / 'details'
        nested.mkdir(parents=True)
        name = '_dependencies.md' if number % 11 == 10 else 'overview.md'
        shared = 'docs/process-00010/documentation/details/_dependencies.md'
        link = f'\n[Shared dependencies]({shared})\n' if count > 10 and number != 10 else ''
        (nested / name).write_text(
            f'# {topic.title()} {number:05}\n\nSynthetic {topic} workflow. Café 中文. `src/handlers.py`\n{link}',
            encoding='utf-8')
        if number % 4 != 3 and name != '_dependencies.md':
            record = {'schema_version': 99 if number % 4 == 1 else 1,
                      'id': f'process-{number}', 'title': f'{topic.title()} {number:05}',
                      'status': 'current', 'aliases': [topic],
                      'sources': [{'path': 'src/handlers.py', 'symbols': ['handle']}],
                      'documents': {'overview': f'documentation/details/{name}'},
                      'last_verified': {'date': '2026-01-01', 'evidence': ['Synthetic source review']}
                      if number % 4 == 0 else None}
            (folder / 'process.json').write_text(json.dumps(record), encoding='utf-8')


def measure(count: int, limit: int) -> dict:
    if not 1 <= count <= 10000 or limit < 1:
        raise ValueError('Use 1-10000 documents and a positive result limit')
    with tempfile.TemporaryDirectory(prefix='toolkit-benchmark-') as tmp:
        root = Path(tmp)
        populate(root, count)
        full_metrics, focused_metrics = {}, {}
        start = time.perf_counter()
        full = discover(root, ['docs'], max_files=count, metrics=full_metrics)
        full_seconds = time.perf_counter() - start
        start = time.perf_counter()
        focused = discover(root, ['docs'], max_files=count, query='dispatch', limit=limit,
                           compact=True, metrics=focused_metrics)
        query_seconds = time.perf_counter() - start
        size = lambda value: len(json.dumps(value, ensure_ascii=False).encode('utf-8'))
        return {'documents': count, 'discovered': len(full['proposals']),
                'returned': len(focused['proposals']), 'full_bytes': size(full),
                'focused_bytes': size(focused), 'full_seconds': round(full_seconds, 4),
                'focused_seconds': round(query_seconds, 4), 'full_metrics': full_metrics,
                'focused_metrics': focused_metrics, 'warnings': full['warning_count'],
                'focused_warnings': focused['warning_count'],
                'errors': 0,
                'matching_results': bool(focused['proposals']) and all(
                    'dispatch' in r['title'].lower() for r in focused['proposals']),
                'note': 'Both modes parse selected files. Sizes are UTF-8 JSON bytes, not model tokens.'}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--documents', type=int, default=120)
    parser.add_argument('--limit', type=int, default=5)
    args = parser.parse_args()
    try:
        print(json.dumps(measure(args.documents, args.limit), indent=2))
    except (OSError, ValueError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
