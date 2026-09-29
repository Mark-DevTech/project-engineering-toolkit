#!/usr/bin/env python3
"""Rank process-index entries for a text query using deterministic lexical signals."""
from __future__ import annotations
import argparse, json, re
from pathlib import Path

TOKEN_RE = re.compile(r"[A-Za-z0-9_./:-]+")

def toks(s):
    return {x.lower() for x in TOKEN_RE.findall(s or "") if len(x) > 1}

def flatten(v):
    if v is None: return []
    if isinstance(v, str): return [v]
    if isinstance(v, list):
        out=[]
        for x in v: out += flatten(x)
        return out
    if isinstance(v, dict):
        out=[]
        for k,x in v.items(): out += [str(k)] + flatten(x)
        return out
    return [str(v)]

def score(entry, q, qt):
    s=0.0
    title=(entry.get('title') or '').lower()
    aliases=[str(x).lower() for x in entry.get('aliases',[])]
    if q == title: s += 50
    if q in aliases: s += 45
    if q and q in title: s += 20
    if any(q and q in a for a in aliases): s += 16
    weighted=[
        (entry.get('domains',[]), 5),
        (entry.get('keywords',[]), 4),
        (entry.get('roles',[]), 3),
        (entry.get('entry_points',[]), 8),
        (entry.get('sources',[]), 8),
        (entry.get('related_processes',[]), 2),
        (entry.get('layers',[]), 1),
    ]
    for val,w in weighted:
        et=toks(' '.join(flatten(val)))
        s += len(qt & et)*w
    return s

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('index')
    ap.add_argument('query')
    ap.add_argument('--limit', type=int, default=5)
    args=ap.parse_args()
    data=json.loads(Path(args.index).read_text(encoding='utf-8'))
    entries=data.get('processes', data if isinstance(data,list) else [])
    q=args.query.lower().strip(); qt=toks(q)
    ranked=[]
    for e in entries:
        sc=score(e,q,qt)
        if sc>0: ranked.append((sc,e))
    ranked.sort(key=lambda x:(-x[0], str(x[1].get('title',''))))
    for sc,e in ranked[:args.limit]:
        print(json.dumps({
            'score': round(sc,2), 'id':e.get('id'), 'title':e.get('title'),
            'status':e.get('status'), 'path':e.get('path'),
            'last_verified':e.get('last_verified')
        }, ensure_ascii=False))

if __name__=='__main__': main()
