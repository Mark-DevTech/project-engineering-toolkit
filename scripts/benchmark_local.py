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


def measure(count: int, limit: int) -> dict:
    if not 1 <= count <= 10000 or limit < 1:
        raise ValueError('Use 1-10000 documents and a positive result limit')
    with tempfile.TemporaryDirectory(prefix='toolkit-benchmark-') as tmp:
        root = Path(tmp)
        docs = root / 'docs'
        docs.mkdir()
        for number in range(count):
            topic = 'dispatch' if number % 20 == 0 else 'collection'
            (docs / f'process-{number:05}.md').write_text(
                f'# {topic.title()} {number:05}\n\nSynthetic {topic} workflow.\n', encoding='utf-8')
        start = time.perf_counter()
        full = discover(root, ['docs'], max_files=count)
        full_seconds = time.perf_counter() - start
        start = time.perf_counter()
        focused = discover(root, ['docs'], max_files=count, query='dispatch', limit=limit, compact=True)
        query_seconds = time.perf_counter() - start
        size = lambda value: len(json.dumps(value, ensure_ascii=False).encode('utf-8'))
        return {'documents': count, 'discovered': len(full['proposals']),
                'returned': len(focused['proposals']), 'full_bytes': size(full),
                'focused_bytes': size(focused), 'full_seconds': round(full_seconds, 4),
                'focused_seconds': round(query_seconds, 4),
                'matching_results': all('dispatch' in r['title'].lower() for r in focused['proposals']),
                'note': 'Both modes parse the selected files; no persistent cache is used.'}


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
