#!/usr/bin/env python3
"""Build index.json from process.json files using only the Python standard library."""
from __future__ import annotations
import argparse, json
from pathlib import Path

FIELDS = ['id','title','status','aliases','domains','roles','layers','keywords','entry_points','related_processes','sources','documents','last_verified']

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('process_root', help='Directory containing process folders')
    ap.add_argument('--output', default=None)
    args=ap.parse_args()
    root=Path(args.process_root)
    out=Path(args.output) if args.output else root/'index.json'
    entries=[]
    for meta in sorted(root.glob('*/process.json')):
        data=json.loads(meta.read_text(encoding='utf-8'))
        entry={k:data.get(k) for k in FIELDS}
        entry['path']=str(meta.parent.relative_to(root).as_posix() + '/README.md')
        entries.append(entry)
    payload={'schema_version':1,'processes':entries}
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print(f'Wrote {len(entries)} processes to {out}')

if __name__=='__main__': main()
