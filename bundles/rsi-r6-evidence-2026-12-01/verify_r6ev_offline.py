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
    c=json.loads((b/'RUNG6C_ROWS.json').read_text()); er=json.loads((b/'RUNG6E_ROWS.json').read_text())
    cr=json.loads((b/'R6_EVIDENCE_REPORT.json').read_text())
    cb=statistics.fmean(r['base_sealed'] for r in c); cc=statistics.fmean(r['comp_sealed'] for r in c)
    if abs(cr['phase0_r6_confirmatory']['base']-cb)>1e-9: e.append('phase0 base')
    if abs(cr['phase0_r6_confirmatory']['comp']-cc)>1e-9: e.append('phase0 comp')
    eb=statistics.fmean(r['base_sealed'] for r in er)
    es={a:statistics.fmean(r[a]['sealed'] for r in er) for a in ('passive','random','active')}
    if abs(cr['phase1_r6_active']['base']-eb)>1e-9: e.append('phase1 base')
    for a,v in es.items():
        if abs(cr['phase1_r6_active']['sealed'][a]-v)>1e-9: e.append('phase1 '+a)
    if not (es['random']>es['active']): e.append('finding direction')
    if cr['verdict']!='R6_EVIDENCE_LIMITED': e.append('verdict')
    return (not e),e
if __name__=='__main__':
    ok,e=check(Path(sys.argv[1] if len(sys.argv)>1 else '.')); print(json.dumps({'ok':ok,'errors':e},indent=1)); sys.exit(0 if ok else 1)
