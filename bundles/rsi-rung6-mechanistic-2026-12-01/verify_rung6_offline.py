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
    rows=json.loads((b/'RUNG6_ROWS.json').read_text()); rep=json.loads((b/'RUNG6_REPORT.json').read_text())
    bs=statistics.fmean(r['base_sealed'] for r in rows); cs=statistics.fmean(r['comp_sealed'] for r in rows)
    ex=sum(1 for r in rows if r['comp_sealed']>=0.99); gap=statistics.fmean(r['comp_dev']-r['comp_sealed'] for r in rows)
    gains={s:statistics.fmean(r['comp_sealed']-r['base_sealed'] for r in rows if r['salt']==s) for s in rep['salts']}
    for k,w in (('base_sealed',bs),('comp_sealed',cs),('gain',cs-bs),('exact_worlds',ex),('mean_gap',gap)):
        if abs(rep[k]-w)>1e-9: e.append('recompute '+k)
    for s,g in gains.items():
        if abs(rep['hypotheses'][4]['value'][s]-g)>1e-3: e.append('salt '+s)
    h=rep['hypotheses']
    h2=(cs-bs)>=0.10; h3=ex>=len(rows)/2; h4=(gap)<=0.15; h5=all(g>=0.10 for g in gains.values())
    for i,w in ((1,h2),(2,h3),(3,h4),(4,h5)):
        if bool(h[i]['supported'])!=bool(w): e.append(f'hypothesis H{i+1}')
    want='RUNG6_COMPOSITION_PARTIAL' if h2 and h5 else 'NOT_SUPPORTED'
    if rep['verdict']!=want: e.append('verdict')
    return (not e),e
if __name__=='__main__':
    ok,e=check(Path(sys.argv[1] if len(sys.argv)>1 else '.')); print(json.dumps({'ok':ok,'errors':e},indent=1)); sys.exit(0 if ok else 1)
