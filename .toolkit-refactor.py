from pathlib import Path
import re

root = Path(__file__).resolve().parent
skills = root / 'skills'
context = '## Project context\n\nFollow [shared project context](../../docs/PROJECT-CONTEXT.md) before substantial work. Load only current-stage rules and relevant skill overrides.\n\n'
retrieval = '## Process retrieval\n\nFollow [shared process retrieval](../../docs/PROCESS-RETRIEVAL.md). Reuse validated evidence; scan only unresolved boundaries.\n\n'
for name in ('create-implementation-plan', 'debug-root-cause', 'document-current-process', 'refresh-process-documentation', 'find-project-process'):
    path = skills / name / 'SKILL.md'
    text = path.read_text(encoding='utf-8')
    text = re.sub(r'## Project context resolution\n.*?(?=\n## )', context.rstrip() + '\n', text, flags=re.S)
    text = re.sub(r'## Process-library retrieval\n.*?(?=\n## )', retrieval.rstrip() + '\n', text, flags=re.S)
    path.write_text(text, encoding='utf-8')

for name, method, heading in (('create-implementation-plan', 'plan-method.md', '## Workflow'), ('debug-root-cause', 'investigation-method.md', '## Workflow')):
    path = skills / name / 'SKILL.md'
    text = path.read_text(encoding='utf-8')
    start = text.index(heading)
    reference = path.parent / 'references' / method
    reference.parent.mkdir(exist_ok=True)
    reference.write_text('# ' + ('Implementation Planning Method' if name == 'create-implementation-plan' else 'Root-Cause Investigation Method') + '\n\nLoad when performing this skill; project context and retrieval are shared references.\n\n' + text[start:], encoding='utf-8')
    if name == 'create-implementation-plan':
        route = '''## Execute the skill

1. Normalize the request and confirm planning-only scope.
2. Resolve shared context and retrieve relevant process evidence.
3. Load [planning method](references/plan-method.md) to produce requirements, exact targets, STEP-* / TEST-* tasks, valid commands, risks and the executor contract.
4. Check requirement-to-step-to-verification coverage and material unresolved decisions.
5. Save the plan according to project documentation policy (fallback `docs/ai/plans/YYYY-MM-DD-<task-name>.md` when writes are authorized). Present readiness, approval status and limits; stop unless implementation is authorized.

A plan is not implementation approval. Optional dependency/write-set fields support scheduling without imposing a new schema. Never run approval-gated commands merely to write a plan.
'''
    else:
        route = '''## Execute the skill

1. Frame expected/actual behavior, environment and the original failure boundary.
2. Resolve shared context; retrieve relevant processes and prior investigations.
3. Load [investigation method](references/investigation-method.md) for runtime-faithful checks, causal hypotheses and confirmation criteria.
4. Report evidence, first failing boundary, cause/confidence, alternatives, proposed fix direction and original-failure verification.
5. Investigation is read-only by default. Implement only when authorized and required approval gates are satisfied; workflow callers may delegate implementation to `execute-implementation-task`.

No fix without root-cause evidence. Suspicious code or mocked success is not confirmation. If a fix fails the original reproduction, stop, mark the cause/fix incomplete or disproved, and return to investigation rather than stacking speculative patches.
'''
    path.write_text(text[:start] + route, encoding='utf-8')

canonical = root / 'scripts' / 'query_process_index.py'
canonical.write_text((skills / 'find-project-process' / 'scripts' / 'query_process_index.py').read_text(encoding='utf-8'), encoding='utf-8')
for name in ('find-project-process', 'debug-root-cause', 'create-implementation-plan'):
    (skills / name / 'scripts' / 'query_process_index.py').write_text('''#!/usr/bin/env python3
"""Compatibility entry point; implementation lives in toolkit scripts/."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parents[3] / "scripts" / "query_process_index.py"), run_name="__main__")
''', encoding='utf-8')

for name in ('feature-regression-review', 'execute-implementation-task'):
    path = skills / name / 'SKILL.md'
    text = path.read_text(encoding='utf-8')
    if name == 'feature-regression-review':
        text = re.sub(r'1\. Identify participating repository roots.*?\n2\.', '1. Follow [shared project context](../../docs/PROJECT-CONTEXT.md) for each participating repository; load only relevant rules.\n2.', text)
    else:
        text = re.sub(r'Use the shared toolkit context resolver.*?\n\nBefore editing,', 'Follow [shared project context](../../docs/PROJECT-CONTEXT.md). Use packet context as a starting point and verify target instructions and operation gates locally.\n\nBefore editing,', text, flags=re.S)
    path.write_text(text, encoding='utf-8')
