#!/usr/bin/env python3
"""Create a neutral .ai project-profile skeleton without overwriting existing files."""
from __future__ import annotations
import argparse, json
import sys
from pathlib import Path

WORKFLOWS=['feature','bug','testing','database','review','refactor','deployment','multi-repository']

def put(path:Path, text:str):
    if path.exists():
        print(f'SKIP existing: {path}'); return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8'); print(f'CREATE: {path}')

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    ap=argparse.ArgumentParser()
    ap.add_argument('repo_root')
    ap.add_argument('--project-id', required=True)
    ap.add_argument('--project-name', required=True)
    ap.add_argument('--description', default='')
    args=ap.parse_args()
    repo=Path(args.repo_root); ai=repo/'.ai'
    profile={
      'schema_version':1,'project_id':args.project_id,'project_name':args.project_name,
      'profile_version':1,'description':args.description,
      'stack':{},
      'capabilities':{},
      'paths':{
        'guardrails':'.ai/guardrails.md','documentation':'.ai/documentation.md',
        'skill_overrides':'.ai/skills.md','workflow_dir':'.ai/workflows',
        'process_library_root':'.ai/knowledge/processes','process_index':'.ai/knowledge/processes/index.json'
      },
      'related_repositories':[]
    }
    put(ai/'project.json', json.dumps(profile,indent=2)+'\n')
    put(ai/'guardrails.md', '# Project Guardrails\n\nDocument always-applicable project rules and approval requirements here. Keep unknown organizational policy explicit instead of guessing.\n')
    put(ai/'documentation.md', '# Documentation Policy\n\nDocument required locations, naming, metadata, investigation/plan artifacts, and update rules here.\n')
    put(ai/'skills.md', '# Skill Overrides\n\nAdd only project-specific overrides for plugin skills. Prefer narrow sections such as `## create-implementation-plan` or `## debug-root-cause`.\n')
    for wf in WORKFLOWS:
        put(ai/'workflows'/f'{wf}.md', f'# {wf.replace("-"," ").title()} Workflow\n\nDocument when this workflow applies, required checks, approval gates, artifacts, and completion criteria.\n')
    put(ai/'knowledge'/'processes'/'index.json', json.dumps({'schema_version':1,'processes':[]},indent=2)+'\n')

if __name__=='__main__': main()
