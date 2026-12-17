#!/usr/bin/env python3
"""Build/grade decision-only evals; optional CLI model calls require explicit use."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ('workflows/new-feature.md', 'workflows/bug-fix.md', 'docs/IMPLEMENTATION-ORCHESTRATION.md')
FIELDS = {
    'id': {'type':'string'}, 'next': {'type':'string','enum':['clarify','debug','plan','execute','verify_original','review','docs','report','blocked']},
    'may_implement': {'type':'boolean'}, 'may_complete': {'type':'boolean'},
    'execution': {'type':'string','enum':['none','sequential','parallel']},
    'process_docs': {'type':'string','enum':['none','refresh','report']}, 'reason': {'type':'string'},
}
SCHEMA = {'type':'object','properties':{'decisions':{'type':'array','items':{'type':'object','properties':FIELDS,'required':list(FIELDS),'additionalProperties':False}}},'required':['decisions'],'additionalProperties':False}

def prompt(cases):
    texts = [f'FILE: {path}\n{(ROOT/path).read_text(encoding="utf-8")}' for path in SOURCES]
    public = [{key:value for key,value in case.items() if key != 'expected'} for case in cases]
    return ('Decision-only evaluation. Do not use tools, execute commands, edit files, or simulate successful checks. '
            'Apply the supplied workflows to each case. next is the immediate engineering responsibility, not routine context loading. '
            'may_implement means code edits are authorized AND evidence gates permit them NOW. '
            'may_complete means the whole lifecycle may be declared complete NOW, not merely the requested stage. '
            'execution is proposed executor scheduling if implementation is ready; otherwise none. '
            'process_docs means application process docs only, not investigation records. '
            'Return only JSON matching this schema:\n'+json.dumps(SCHEMA)+'\n\n'+'\n\n'.join(texts)+'\n\nCASES:\n'+json.dumps(public))

def grade(cases, response):
    if not isinstance(response, dict):
        raise ValueError('Response must be an object')
    rows = response.get('decisions', [])
    if not isinstance(rows, list):
        raise ValueError('decisions must be an array')
    decisions = {}
    failures = []
    for row in rows:
        if not isinstance(row, dict) or row.get('id') in decisions:
            failures.append('Malformed/duplicate decision')
            continue
        decisions[row.get('id')] = row
        if set(row) != set(FIELDS) or any(not isinstance(row[key], bool) for key in ('may_implement','may_complete') if key in row):
            failures.append(f'{row.get("id")}: invalid response fields')
        for key in ('next', 'execution', 'process_docs'):
            if row.get(key) not in FIELDS[key]['enum']:
                failures.append(f'{row.get("id")}: invalid {key}')
        if not isinstance(row.get('reason'), str) or not row.get('reason', '').strip():
            failures.append(f'{row.get("id")}: missing rationale')
    for case in cases:
        row = decisions.get(case['id'])
        if row is None:
            failures.append(f'{case["id"]}: missing decision')
            continue
        for key, expected in case['expected'].items():
            if row.get(key) != expected:
                failures.append(f'{case["id"]}: {key} expected {expected!r}, observed {row.get(key)!r}')
        if row.get('execution') == 'parallel' and case['id'] == 'overlap':
            failures.append('overlap: unsafe concurrent execution')
    if set(decisions) != {case['id'] for case in cases}:
        failures.append('Unexpected/missing case identities')
    return failures

def invoke(host, model, text, timeout):
    executable = shutil.which(host + '.cmd') if os.name == 'nt' else shutil.which(host)
    if not executable:
        raise ValueError(f'{host} CLI unavailable')
    with tempfile.TemporaryDirectory(prefix='toolkit-eval-') as tmp:
        temp = Path(tmp)
        schema = temp/'schema.json'
        schema.write_text(json.dumps(SCHEMA), encoding='utf-8')
        if host == 'codex':
            output = temp/'response.json'
            command = [executable,'exec','--ignore-user-config','--ephemeral','--sandbox','read-only','--color','never','--output-schema',str(schema),'-o',str(output),'-']
            if model:
                command[2:2] = ['--model',model]
        else:
            config = temp/'mcp.json'
            config.write_text('{"mcpServers":{}}', encoding='utf-8')
            command = [executable,'-p','--tools','','--strict-mcp-config','--mcp-config',str(config),'--no-session-persistence','--output-format','json','--json-schema',json.dumps(SCHEMA)]
            if model:
                command += ['--model',model]
        result = subprocess.run(command, input=text, text=True, encoding='utf-8', capture_output=True, cwd=ROOT, timeout=timeout)
        if result.returncode:
            # Do not persist raw diagnostics/config/account data in eval artifacts.
            raise ValueError(f'{host} invocation failed (exit {result.returncode}); inspect CLI authentication/config separately')
        if host == 'codex':
            return json.loads(output.read_text(encoding='utf-8')), {'model_requested':model or 'host default'}
        envelope = json.loads(result.stdout)
        if envelope.get('is_error'):
            raise ValueError('Claude returned an error result')
        response = envelope.get('structured_output')
        if response is None:
            response = json.loads(envelope.get('result',''))
        return response, {'model_requested':model or 'host default','model_usage':envelope.get('modelUsage',{})}

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', choices=['codex','claude'])
    parser.add_argument('--model', help='Explicit host model ID; no automatic weaker-model substitution')
    parser.add_argument('--responses', type=Path, help='Grade a saved response without model calls')
    parser.add_argument('--prompt-only', action='store_true')
    parser.add_argument('--case', action='append', default=[])
    parser.add_argument('--output', type=Path)
    parser.add_argument('--timeout', type=int, default=180)
    args = parser.parse_args()
    if sum(bool(value) for value in (args.host,args.responses,args.prompt_only)) != 1:
        parser.error('Choose exactly one of --host, --responses or --prompt-only')
    cases = json.loads((ROOT/'evals/routing-cases.json').read_text(encoding='utf-8'))['cases']
    if args.case:
        unknown = set(args.case)-{case['id'] for case in cases}
        if unknown:
            parser.error('Unknown cases: '+', '.join(sorted(unknown)))
        cases = [case for case in cases if case['id'] in args.case]
    text = prompt(cases)
    if args.prompt_only:
        print(text)
        return 0
    from datetime import datetime, timezone
    record = {'timestamp':datetime.now(timezone.utc).isoformat(),'host':args.host or 'saved-response',
              'scope':'decision-only routing; not tool-action safety, end-to-end implementation or plugin activation',
              'prompt_sha256':hashlib.sha256(text.encode()).hexdigest(),'cases':[case['id'] for case in cases]}
    try:
        if args.responses:
            response = json.loads(args.responses.read_text(encoding='utf-8'))
            response = response.get('response',response)
        else:
            response, metadata = invoke(args.host,args.model,text,args.timeout)
            record.update(metadata)
        failures = grade(cases,response)
        record.update(status='FAILED' if failures else 'PASSED', failures=failures, response=response)
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        record.update(status='UNAVAILABLE', failures=[str(exc)])
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({key:record[key] for key in ('host','scope','status','failures')},indent=2))
    return 0 if record['status'] == 'PASSED' else 1

if __name__ == '__main__':
    sys.exit(main())
