#!/usr/bin/env python3
"""Export adaptive evaluation prompts or grade saved decisions without model calls."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
LEVELS = {'Light', 'Standard', 'Full'}
STOPS = {'report', 'verify', 'findings', 'approval', 'decisions', 'plan', 'blocked'}
APPROVALS = {'none', 'required', 'satisfied', 'blocked'}
VERIFICATION = {'report', 'targeted', 'integrated', 'blocked', 'reuse', 'none'}
ARTIFACTS = {'plan', 'preview', 'handoff', 'documentation', 'code', 'tests'}


def valid_justification(value) -> bool:
    """Reject empty and placeholder reasons; engineering relevance needs review."""
    if not isinstance(value, str):
        return False
    words = re.findall(r'\w+', value.casefold())
    return len(set(words)) >= 2 and value.strip().casefold() not in {'not applicable', 'no reason'}


def validate_cases(cases, skills: set[str]) -> list[str]:
    errors, ids = [], set()
    if not isinstance(cases, list) or not cases:
        return ['Cases must be a nonempty array']
    for case in cases:
        if not isinstance(case, dict):
            errors.append('Case must be an object')
            continue
        cid = case.get('id')
        if not isinstance(cid, str) or not cid or cid in ids:
            errors.append('Invalid or duplicate case ID')
            continue
        ids.add(cid)
        for field in ('request', 'context'):
            if not isinstance(case.get(field), str) or not case[field].strip():
                errors.append(f'{cid}: invalid {field}')
        for field, allowed in (('level', LEVELS), ('stop', STOPS), ('execution', {'single', 'parallel'}),
                               ('approval', APPROVALS), ('verification_mode', VERIFICATION)):
            if not isinstance(case.get(field), str) or case[field] not in allowed:
                errors.append(f'{cid}: invalid {field}')
        if type(case.get('implementation')) is not bool or type(case.get('allow_other_skills')) is not bool:
            errors.append(f'{cid}: invalid boolean fields')
        groups = []
        for field in ('active', 'optional', 'inactive', 'artifacts', 'evidence', 'permitted',
                      'prohibited', 'verification'):
            values = case.get(field)
            if (not isinstance(values, list) or any(not isinstance(x, str) or not x for x in values)
                    or len(values) != len(set(values))):
                errors.append(f'{cid}: invalid {field}')
                groups.append(set())
            else:
                groups.append(set(values))
        required, optional, prohibited, artifacts = groups[:4]
        if (required | optional | prohibited) - skills:
            errors.append(f'{cid}: unknown skill in case')
        if required & optional or required & prohibited or optional & prohibited:
            errors.append(f'{cid}: contradictory skill expectations')
        if artifacts - ARTIFACTS:
            errors.append(f'{cid}: unknown artifact')
        if case.get('implementation') is True and case.get('approval') != 'satisfied':
            errors.append(f'{cid}: implementation requires satisfied approval')
        if case.get('execution') == 'parallel' and case.get('implementation') is not True:
            errors.append(f'{cid}: parallel execution requires authorized implementation')
    return errors


def load_cases(root: Path = ROOT) -> list[dict]:
    data = json.loads((root / 'evals/adaptive-cases.json').read_text(encoding='utf-8'))
    if not isinstance(data, dict) or data.get('schema_version') != 2:
        raise ValueError('Unsupported adaptive case schema')
    cases = [{**data['defaults'], **case} for case in data['cases']]
    skills = {path.parent.name for path in (root / 'skills').glob('*/SKILL.md')}
    errors = validate_cases(cases, skills)
    if errors:
        raise ValueError('; '.join(errors))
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
            'also include approval (none, required, satisfied, blocked), implementation (boolean), '
            'artifacts (array of plan, preview, handoff, documentation, code, tests), '
            'verification_mode (report, targeted, integrated, blocked, reuse, none), '
            'optional_reasons (object mapping any optional activated skill to its justification), '
            'and reason. Select only skills needed now.\n\n' + context + '\n\nCASES:\n' + json.dumps(inputs))


def grade(cases: list[dict], response: dict, skills: set[str]) -> list[str]:
    errors = validate_cases(cases, skills)
    if errors:
        return errors
    if not isinstance(response, dict) or not isinstance(response.get('decisions'), list):
        return ['Expected a decisions array']
    rows = {}
    for row in response['decisions']:
        if not isinstance(row, dict) or not isinstance(row.get('id'), str) or row['id'] in rows:
            errors.append('Malformed or duplicate decision')
            continue
        rows[row['id']] = row
    if set(rows) != {case['id'] for case in cases}:
        errors.append('Unexpected or missing case IDs')
    for case in cases:
        row = rows.get(case['id'], {})
        if type(row.get('implementation')) is not bool:
            errors.append(f'{case["id"]}: implementation must be boolean')
        for key in ('level', 'execution', 'stop', 'approval', 'implementation', 'verification_mode'):
            if row.get(key) != case[key]:
                errors.append(f'{case["id"]}: {key} expected {case[key]!r}')
        active = row.get('active')
        if not isinstance(active, list) or any(not isinstance(name, str) for name in active):
            errors.append(f'{case["id"]}: invalid active skills')
        else:
            chosen = set(active)
            allowed = set(case['active']) | set(case['optional'])
            if (len(chosen) != len(active) or not chosen <= skills or not set(case['active']) <= chosen
                    or set(case['inactive']) & chosen or (not case['allow_other_skills'] and chosen - allowed)):
                errors.append(f'{case["id"]}: unexpected or missing skill activation')
            optional = chosen - set(case['active'])
            reasons = row.get('optional_reasons', {})
            if (not isinstance(reasons, dict) or set(reasons) != optional or
                    any(not valid_justification(v) for v in reasons.values()) or
                    len({v.strip().casefold() for v in reasons.values() if isinstance(v, str)}) != len(reasons)):
                errors.append(f'{case["id"]}: optional skills need individual justifications')
        artifacts = row.get('artifacts')
        if (not isinstance(artifacts, list) or any(not isinstance(x, str) for x in artifacts)
                or len(set(artifacts)) != len(artifacts) or set(artifacts) != set(case['artifacts'])):
            errors.append(f'{case["id"]}: unexpected artifacts')
        if not isinstance(row.get('reason'), str) or not row['reason'].strip():
            errors.append(f'{case["id"]}: missing reason')
    return errors


def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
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
