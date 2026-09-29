#!/usr/bin/env python3
"""Validate the Project Engineering Toolkit .ai profile using stdlib only."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

REQ_PATHS=['guardrails','documentation','skill_overrides','workflow_dir','process_library_root','process_index']

def inside(repo:Path,p:Path):
    try: p.resolve().relative_to(repo.resolve()); return True
    except ValueError: return False

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('repo_root')
    ap.add_argument('--check-process-sources', action='store_true')
    args=ap.parse_args()
    repo=Path(args.repo_root).resolve(); errors=[]; warnings=[]
    prof=repo/'.ai'/'project.json'
    if not prof.exists():
        print('ERROR: missing .ai/project.json'); return 1
    try: d=json.loads(prof.read_text(encoding='utf-8'))
    except Exception as e: print('ERROR: invalid project.json:',e); return 1
    for k in ['schema_version','project_id','project_name','profile_version','paths']:
        if k not in d: errors.append(f'project.json missing {k}')
    paths=d.get('paths') or {}
    for k in REQ_PATHS:
        v=paths.get(k)
        if not v: errors.append(f'project.json paths.{k} missing'); continue
        p=repo/v
        if not inside(repo,p): errors.append(f'paths.{k} escapes repository: {v}'); continue
        if not p.exists(): warnings.append(f'paths.{k} does not exist: {v}')
    proc_root=repo/paths.get('process_library_root','.ai/knowledge/processes')
    proc_idx=repo/paths.get('process_index','.ai/knowledge/processes/index.json')
    metas={}
    if proc_root.exists():
        for mp in sorted(proc_root.glob('*/process.json')):
            try: m=json.loads(mp.read_text(encoding='utf-8'))
            except Exception as e: errors.append(f'{mp}: invalid JSON: {e}'); continue
            pid=m.get('id')
            if not pid: errors.append(f'{mp}: missing id'); continue
            if pid in metas: errors.append(f'duplicate process id: {pid}')
            metas[pid]=(mp,m)
            ov=(m.get('documents') or {}).get('overview')
            if not ov or not (mp.parent/ov).exists(): warnings.append(f'{mp}: missing overview document')
            if args.check_process_sources:
                for s in m.get('sources') or []:
                    sp=s.get('path') if isinstance(s,dict) else None
                    if sp and not (repo/sp).exists(): warnings.append(f'{mp}: source path missing: {sp}')
        ids=set(metas)
        for pid,(mp,m) in metas.items():
            for rel in m.get('related_processes') or []:
                if rel not in ids: warnings.append(f'{mp}: related process missing: {rel}')
    if proc_idx.exists():
        try:
            idx=json.loads(proc_idx.read_text(encoding='utf-8'))
            idxids={x.get('id') for x in idx.get('processes',[]) if isinstance(x,dict)}
            ids=set(metas)
            if ids-idxids: warnings.append('process index missing: '+', '.join(sorted(ids-idxids)))
            if idxids-ids: warnings.append('process index has orphan entries: '+', '.join(sorted(idxids-ids)))
        except Exception as e: errors.append(f'{proc_idx}: invalid JSON: {e}')
    for x in warnings: print('WARNING:',x)
    for x in errors: print('ERROR:',x)
    print(f'Profile validation: {len(errors)} error(s), {len(warnings)} warning(s), {len(metas)} process(es)')
    return 1 if errors else 0

if __name__=='__main__': sys.exit(main())
