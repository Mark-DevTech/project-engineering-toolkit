#!/usr/bin/env python3
"""Rank process-index entries using deterministic lexical and identifier signals."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
from process_index_validation import document_path, index_shape, knowledge_confidence

STOP = {'the', 'a', 'an', 'to', 'of', 'for', 'and', 'in', 'is', 'on', 'how', 'does', 'what'}


def words(value: str) -> list[str]:
    value = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1 \2', value)
    value = re.sub(r'([a-z0-9])([A-Z])', r'\1 \2', value)
    return [word.casefold() for word in re.findall(r'[^\W_]+', value, re.UNICODE)
            if word.casefold() not in STOP]


def flatten(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [part for item in value for part in flatten(item)]
    if isinstance(value, dict):
        return [part for item in value.values() for part in flatten(item)]
    return []


def score(entry: dict, query: str) -> float:
    q = query.strip().lower()
    qt = set(words(query))
    if not q or not qt:
        return 0
    title = str(entry.get('title') or '')
    aliases = flatten(entry.get('aliases'))
    result = 0.0
    if q == title.lower():
        result += 100
    if any(q == alias.lower() for alias in aliases):
        result += 90
    if q == str(entry.get('id') or '').lower():
        result += 90
    if q in title.lower():
        result += 20
    if any(q in alias.lower() for alias in aliases):
        result += 16
    normalized_query = words(query)
    fields = (
        ([title], 10), (aliases, 9), (flatten(entry.get('id')), 7),
        (flatten(entry.get('entry_points')), 7), (flatten(entry.get('sources')), 7),
        (flatten(entry.get('domains')), 5), (flatten(entry.get('keywords')), 4),
        (flatten(entry.get('roles')), 3), (flatten(entry.get('related_processes')), 2),
        (flatten(entry.get('layers')), 1),
    )
    for values, weight in fields:
        tokens = set()
        for value in values:
            parts = words(value)
            tokens.update(parts)
            if parts == normalized_query:
                result += weight
        result += len(qt & tokens) * weight
    return result


def rank(data, query: str, limit: int = 5) -> list[tuple[float, dict]]:
    entries = data if isinstance(data, list) else data.get('processes', [])
    ranked = [(score(entry, query), entry) for entry in entries if isinstance(entry, dict)]
    ranked = [(value, entry) for value, entry in ranked if value > 0]
    ranked.sort(key=lambda item: (-item[0], str(item[1].get('title') or ''), str(item[1].get('id') or '')))
    return ranked[:max(0, limit)]


def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('index', type=Path)
    parser.add_argument('query')
    parser.add_argument('--limit', type=int, default=5)
    parser.add_argument('--process-root', type=Path, help='Process library root for a relocated index')
    args = parser.parse_args()
    try:
        data = json.loads(args.index.read_text(encoding='utf-8'))
        if isinstance(data, dict):
            problems = index_shape(data)
            if problems:
                raise ValueError('; '.join(problems))
        ranked = rank(data, args.query, args.limit)
        if isinstance(data, dict):
            root = (args.process_root or args.index.parent).resolve()
            for _, entry in ranked:
                if not document_path(root, entry['path']).is_file():
                    raise ValueError(f'Stale indexed document: {entry["path"]}; validate the index or use focused discovery')
        for value, entry in ranked:
            print(json.dumps({
                'score': round(value, 2), 'id': entry.get('id'), 'title': entry.get('title'),
                'status': entry.get('status'), 'path': entry.get('path'),
                'last_verified': entry.get('last_verified'),
                'confidence': knowledge_confidence(entry) if isinstance(data, dict) else 'unverified',
            }, ensure_ascii=False))
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
