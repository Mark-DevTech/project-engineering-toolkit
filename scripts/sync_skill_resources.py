#!/usr/bin/env python3
"""Synchronize standalone skill resources from the toolkit's canonical sources."""
from __future__ import annotations

import argparse
from pathlib import Path

CONTEXT_SKILLS = (
    'create-implementation-plan', 'debug-root-cause', 'document-current-process',
    'execute-implementation-task', 'feature-regression-review',
    'find-project-process', 'refresh-process-documentation',
)
QUERY_SKILLS = ('create-implementation-plan', 'debug-root-cause', 'find-project-process')


def expected_resources(root: Path) -> dict[Path, str]:
    """Return skill-local copies, adapting only distribution paths/navigation."""
    resources = {}

    def read(path):
        return (root / path).read_text(encoding='utf-8')

    def document(path, replacements):
        text = read(path)
        for old, new in replacements:
            text = text.replace(old, new)
        return f'<!-- Generated from {path}; update the canonical source and run scripts/sync_skill_resources.py. -->\n\n' + text

    context = document('docs/PROJECT-CONTEXT.md', (
        ('See [host adapters](HOST-ADAPTERS.md).',
         'Packaging details are in `docs/HOST-ADAPTERS.md` in a full toolkit checkout; they are not required for standalone use.'),
        ('<toolkit-root>/scripts/', '<skill-root>/scripts/'),
    ))
    retrieval = document('docs/PROCESS-RETRIEVAL.md', (
        ('<toolkit-root>/scripts/', '<skill-root>/scripts/'),
        ('Skill-local query commands are self-contained copies synchronized from the canonical utility by `scripts/sync_skill_resources.py`. Copy the whole skill folder for standalone use; retain the full toolkit tree for plugin workflows.',
         'The skill-local query command is self-contained. Its implementation is synchronized from the canonical toolkit utility.'),
    ))
    contract = document('docs/IMPLEMENTATION-TASK-CONTRACT.md', (
        ('[shared implementation orchestration](IMPLEMENTATION-ORCHESTRATION.md)', 'shared implementation orchestration'),
        ('[New Feature Workflow](../workflows/new-feature.md)', 'New Feature Workflow'),
        ('[Bug Fix Workflow](../workflows/bug-fix.md)', 'Bug Fix Workflow'),
    ))
    for name in CONTEXT_SKILLS:
        folder = root / 'skills' / name
        resources[folder / 'references/project-context.md'] = context
        resources[folder / 'scripts/resolve_project_context.py'] = read('scripts/resolve_project_context.py')
    for name in QUERY_SKILLS:
        resources[root / 'skills' / name / 'scripts/query_process_index.py'] = read('scripts/query_process_index.py')
    for name in ('create-implementation-plan', 'debug-root-cause'):
        resources[root / 'skills' / name / 'references/process-retrieval.md'] = retrieval
    resources[root / 'skills/execute-implementation-task/references/implementation-task-contract.md'] = contract
    return resources


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--check', action='store_true', help='Report drift without writing files')
    args = parser.parse_args()
    stale = []
    for path, expected in expected_resources(args.root.resolve()).items():
        actual = path.read_text(encoding='utf-8') if path.is_file() else None
        if actual == expected:
            continue
        stale.append(path)
        if args.check:
            print(f'Stale skill resource: {path}')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected, encoding='utf-8', newline='\n')
            print(f'Synchronized: {path}')
    return 1 if args.check and stale else 0


if __name__ == '__main__':
    raise SystemExit(main())
