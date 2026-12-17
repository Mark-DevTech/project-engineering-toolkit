#!/usr/bin/env python3
"""Read-only project path inventory. Does not decide instruction authority."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

DEFAULT_PATHS = {
    'guardrails': '.ai/guardrails.md', 'documentation': '.ai/documentation.md',
    'skill_overrides': '.ai/skills.md', 'workflow_dir': '.ai/workflows',
    'process_library_root': '.ai/knowledge/processes',
    'process_index': '.ai/knowledge/processes/index.json',
}
INSTRUCTION_NAMES = ('AGENTS.md', 'AGENTS.override.md', 'CLAUDE.md', 'CLAUDE.local.md', '.claude/CLAUDE.md')

def inside(root: Path, value: str) -> Path:
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f'Path escapes repository: {value}')
    return path

def resolve(repo: Path, workflows=(), skill=None, targets=()):
    root = repo.resolve()
    if not root.is_dir():
        raise ValueError('Repository root is not a directory')
    profile_path = inside(root, '.ai/project.json')
    profile = json.loads(profile_path.read_text(encoding='utf-8')) if profile_path.exists() else {}
    if not isinstance(profile, dict) or not isinstance(profile.get('paths', {}), dict):
        raise ValueError('Profile and paths must be objects')
    if profile_path.exists() and profile.get('schema_version') != 1:
        raise ValueError('Unsupported profile schema_version; do not reinterpret it')
    paths = dict(DEFAULT_PATHS)
    for key in DEFAULT_PATHS:
        if key in profile.get('paths', {}):
            value = profile['paths'][key]
            if not isinstance(value, str) or not value:
                raise ValueError(f'paths.{key} must be a nonempty string')
            paths[key] = value
    resolved = {key: inside(root, value) for key, value in paths.items()}
    workflow_files = []
    for name in workflows:
        if not name or name in ('.', '..') or '/' in name or '\\' in name:
            raise ValueError('Workflow must be a basename, not a path')
        workflow_files.append(inside(root, str(resolved['workflow_dir'] / (name if name.endswith('.md') else name + '.md'))))
    directories = {root}
    for target in targets:
        path = inside(root, target)
        directory = path if path.is_dir() else path.parent
        while directory.is_relative_to(root):
            directories.add(directory)
            if directory == root:
                break
            directory = directory.parent
    candidates = []
    for directory in sorted(directories, key=lambda p: (len(p.parts), str(p))):
        for name in INSTRUCTION_NAMES:
            path = inside(root, str(directory / name))
            if path.is_file():
                candidates.append(str(path))
    return {
        'repository': str(root), 'profile': str(profile_path) if profile_path.exists() else None,
        'paths': {key: str(value) for key, value in resolved.items()},
        'workflow_files': [str(path) for path in workflow_files], 'skill_section': skill,
        'instruction_candidates': candidates,
        'host_rule_directory_candidates': [str(root / '.claude/rules')] if (root / '.claude/rules').is_dir() else [],
        'missing': [str(path) for path in (*resolved.values(), *workflow_files) if not path.exists()],
        'limits': ['Inventory only: host/global and ancestor rules remain host responsibilities.',
                   'Read applicable rules to determine permissions; missing rules do not grant approval.'],
    }

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo_root', type=Path)
    parser.add_argument('--workflow', action='append', default=[])
    parser.add_argument('--skill')
    parser.add_argument('--target', action='append', default=[])
    args = parser.parse_args()
    try:
        result = resolve(args.repo_root, args.workflow, args.skill, args.target)
    except (ValueError, OSError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0

if __name__ == '__main__':
    sys.exit(main())
