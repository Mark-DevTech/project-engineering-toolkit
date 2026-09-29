#!/usr/bin/env python3
"""Validate process-library structure, relationships, documents, and optionally source paths."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

REQUIRED=['schema_version','id','title','status','aliases','domains','roles','layers','keywords','entry_points','related_processes','sources','documents','last_verified']
VALID_STATUS={'current','stale','unverified','deprecated'}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('process_root')
    ap.add_argument('--repo-root')
    ap.add_argument('--check-sources', action='store_true')
    args=ap.parse_args()
    root=Path(args.process_root)
    repo=Path(args.repo_root).resolve() if args.repo_root else None
    errors=[]; warnings=[]; metas={}
    for p in sorted(root.glob('*/process.json')):
        try: d=json.loads(p.read_text(encoding='utf-8'))
        except Exception as e:
            errors.append(f'{p}: invalid JSON: {e}'); continue
        missing=[k for k in REQUIRED if k not in d]
        if missing: errors.append(f'{p}: missing fields: {", ".join(missing)}')
        pid=d.get('id')
        if not pid: continue
        if pid in metas: errors.append(f'duplicate process id: {pid}')
        metas[pid]=(p,d)
        if d.get('status') not in VALID_STATUS: errors.append(f'{p}: invalid status {d.get("status")!r}')
        docs=d.get('documents') or {}
        if 'overview' not in docs: errors.append(f'{p}: documents.overview is required')
        for name,rel in docs.items():
            target=p.parent/str(rel)
            if not target.exists(): errors.append(f'{p}: missing document {name}: {target}')
        if args.check_sources:
            if not repo: errors.append('--check-sources requires --repo-root')
            else:
                for s in d.get('sources') or []:
                    sp=s.get('path') if isinstance(s,dict) else None
                    if sp and not (repo/sp).exists(): warnings.append(f'{p}: source path missing: {sp}')
    ids=set(metas)
    for pid,(p,d) in metas.items():
        for rel in d.get('related_processes') or []:
            if rel not in ids: warnings.append(f'{p}: related process not found: {rel}')
    idx=root/'index.json'
    if idx.exists():
        try:
            data=json.loads(idx.read_text(encoding='utf-8'))
            idx_ids={x.get('id') for x in data.get('processes',[]) if isinstance(x,dict)}
            missing=ids-idx_ids; extra=idx_ids-ids
            if missing: warnings.append('index missing ids: '+', '.join(sorted(missing)))
            if extra: warnings.append('index has orphan ids: '+', '.join(sorted(extra)))
        except Exception as e: errors.append(f'{idx}: invalid JSON: {e}')
    for w in warnings: print('WARNING:',w)
    for e in errors: print('ERROR:',e)
    print(f'Validated {len(metas)} process records: {len(errors)} error(s), {len(warnings)} warning(s)')
    return 1 if errors else 0

if __name__=='__main__': sys.exit(main())
