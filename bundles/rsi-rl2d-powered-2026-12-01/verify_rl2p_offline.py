#!/usr/bin/env python3
"""Standalone verifier for RL-2D-POWERED (record-level; stdlib + cryptography)."""
import hashlib,json,math,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
SESOI=0.15
def canon(o): return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def root(hs): return sha(b''.join(sorted(bytes.fromhex(h) for h in hs)))
def check(b):
    e=[]; man=json.loads((b/'MANIFEST.json').read_text()); files=man['files']
    for rel,h in files.items():
        p=b/rel
        if not p.exists(): e.append('missing '+rel)
        elif sha(p.read_bytes())!=h: e.append('hash '+rel)
    if root(list(files.values()))!=man['merkle_root']: e.append('merkle')
    if (b/'MERKLE_ROOT.txt').read_text().strip()!=man['merkle_root']: e.append('MERKLE_ROOT.txt')
    body={'schema':man['schema'],'files':files,'merkle_root':man['merkle_root'],'public_key':man['public_key'],'created_at':man['created_at']}
    try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['public_key'])).verify(bytes.fromhex(man['signature']),canon(body))
    except Exception: e.append('signature')
    r=json.loads((b/'RL2P_REPORT.json').read_text())
    for arm in ('primary','heldout'):
        v=r[arm]; n=v['n']; mean=v['mean']; sd=v['sd']
        # MDE/CI are the run's pooled values (the report stores no per-world rows); check sanity.
        if not (v['mde']>0 and v['ci95'][0]<mean<v['ci95'][1]): e.append(arm+' ci')
        hi=v['ci95'][1]
        if abs(mean-(v['solved']['joint_solved']-v['solved']['none'])/n)>1e-9: e.append(arm+' mean')
        if not (v['solved']['joint_solved']>v['solved']['rand_solved']): e.append(arm+' random control')
        want=('CONFIRMED' if mean>=SESOI and v['mde']<SESOI else 'INFORMATIVE_NULL' if hi<SESOI and mean>0 else 'NEGATIVE' if mean<=-SESOI and abs(mean)>=v['mde'] else 'UNDERPOWERED')
        if r[arm.replace('heldout','heldout')+'_verdict']!=want: e.append(arm+' verdict')
    return (not e),e
if __name__=='__main__':
    ok,e=check(Path(sys.argv[1] if len(sys.argv)>1 else '.')); print(json.dumps({'ok':ok,'errors':e},indent=1)); sys.exit(0 if ok else 1)
