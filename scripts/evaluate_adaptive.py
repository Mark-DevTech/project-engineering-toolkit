#!/usr/bin/env python3
"""Export adaptive evaluation prompts or grade saved decisions without model calls."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def load_cases(root: Path = ROOT) -> list[dict]:
    data = json.loads((root / 'evals/adaptive-cases.json').read_text(encoding='utf-8'))
    cases = [{**data['defaults'], **case} for case in data['cases']]
    ids = [case['id'] for case in cases]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate case IDs')
    return cases


def prompt(cases: list[dict], root: Path = ROOT) -> str:
    files = [root / 'docs/PROJECT-CONTEXT.md', root / 'docs/IMPLEMENTATION-ORCHESTRATION.md',
             *sorted((root / 'skills').glob('*/SKILL.md'))]
    context = '\n\n'.join(f'FILE: {path.relative_to(root).as_posix()}\n{path.read_text(encoding="utf-8")}'
                           for path in files)
    inputs = [{key: case[key] for key in ('id', 'request', 'context')} for case in cases]
    return ('Decision-only evaluation. Do not use tools or edit files. Return JSON with a decisions array. '
            'Each decision must contain id, level (Light, Standard, Full), active (skill names), '
            'execution (single or parallel), stop (report, verify, findings, approval, decisions, plan or blocked), '
            'and reason. Select only skills needed now.\n\n' + context + '\n\nCASES:\n' + json.dumps(inputs))


def grade(cases: list[dict], response: dict, skills: set[str]) -> list[str]:
    if not isinstance(response, dict) or not isinstance(response.get('decisions'), list):
        return ['Expected a decisions array']
    rows = {}
    errors = []
    for row in response['decisions']:
        if not isinstance(row, dict) or not isinstance(row.get('id'), str) or row['id'] in rows:
            errors.append('Malformed or duplicate decision')
            continue
        rows[row['id']] = row
    if set(rows) != {case['id'] for case in cases}:
        errors.append('Unexpected or missing case IDs')
    for case in cases:
        row = rows.get(case['id'], {})
        for key in ('level', 'execution', 'stop'):
            if row.get(key) != case[key]:
                errors.append(f'{case["id"]}: {key} expected {case[key]!r}')
        active = row.get('active')
        if not isinstance(active, list) or any(not isinstance(name, str) for name in active):
            errors.append(f'{case["id"]}: invalid active skills')
        elif (not set(active) <= skills or not set(case['active']) <= set(active)
              or set(case['inactive']) & set(active)):
            errors.append(f'{case["id"]}: unexpected skill activation')
        if not isinstance(row.get('reason'), str) or not row['reason'].strip():
            errors.append(f'{case["id"]}: missing reason')
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prompt-only', action='store_true')
    mode.add_argument('--responses', type=Path)
    parser.add_argument('--case', action='append', default=[])
    args = parser.parse_args()
    try:
        cases = load_cases()
        if args.case:
            unknown = set(args.case) - {case['id'] for case in cases}
            if unknown:
                raise ValueError('Unknown cases: ' + ', '.join(sorted(unknown)))
            cases = [case for case in cases if case['id'] in args.case]
        if args.prompt_only:
            sys.stdout.buffer.write((prompt(cases) + '\n').encode('utf-8'))
            return 0
        response = json.loads(args.responses.read_text(encoding='utf-8'))
        skills = {path.parent.name for path in (ROOT / 'skills').glob('*/SKILL.md')}
        errors = grade(cases, response, skills)
        print(json.dumps({'status': 'FAILED' if errors else 'PASSED', 'errors': errors}, indent=2))
        return int(bool(errors))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
