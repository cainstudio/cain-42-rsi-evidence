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
    rows=json.loads((b/'R6B_ROWS.json').read_text()); rep=json.loads((b/'R6B_REPORT.json').read_text())
    base=statistics.fmean(r['base_sealed'] for r in rows)
    for a in ('b0','b60','b120','b240','prior','oracle'):
        v=statistics.fmean(r['arms'][a]['sealed'] for r in rows)
        if abs(rep['arms'][a]-v)>1e-9: e.append('arm '+a)
    if abs(rep['base']-base)>1e-9: e.append('base')
    h=rep['hypotheses']
    want=[rep['arms']['b240']-base>=0.10, rep['arms']['b120']-base>=0.10, (rep['arms']['b240']-rep['arms']['b120'])<=0.03, rep['arms']['prior']-base>=0.10, all(statistics.fmean(r['arms']['b240']['sealed']-r['base_sealed'] for r in rows if r['salt']==s)>=0.10 for s in rep['salts']), rep['arms']['oracle']-rep['arms']['b240']<=0.05]
    for i,w in enumerate(want):
        if i==5 and len(h)<=5: continue
        if i<len(h) and bool(h[i]['supported'])!=bool(w): e.append(f'H{i+1}')
    if rep['verdict']!='LABEL_BUDGET_CURVE_SUPPORTED': e.append('verdict')
    return (not e),e
if __name__=='__main__':
    ok,e=check(Path(sys.argv[1] if len(sys.argv)>1 else '.')); print(json.dumps({'ok':ok,'errors':e},indent=1)); sys.exit(0 if ok else 1)
