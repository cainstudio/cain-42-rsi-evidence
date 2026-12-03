#!/usr/bin/env python3
import hashlib,json,statistics,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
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
    rows=json.loads((b/'K3_ROWS.json').read_text()); rep=json.loads((b/'K3_REPORT.json').read_text())
    for k in ('base_sealed','k3_sealed'):
        v=statistics.fmean(r[k] for r in rows)
        if abs(rep[k]-v)>1e-9: e.append(k)
    want='K3_NESTING_FEASIBLE' if rep['k3_sealed']>=0.90 else ('K3_PARTIAL' if rep['k3_sealed']>=0.80 else 'K3_NOT_ESTABLISHED')
    if rep['verdict']!=want: e.append('verdict')
    for k in ('A_correct','B_correct','C_correct'):
        if rep[k]!=sum(1 for r in rows if r[k]): e.append(k)
    return (not e),e
if __name__=='__main__':
    ok,e=check(Path(sys.argv[1] if len(sys.argv)>1 else '.')); print(json.dumps({'ok':ok,'errors':e},indent=1)); sys.exit(0 if ok else 1)
