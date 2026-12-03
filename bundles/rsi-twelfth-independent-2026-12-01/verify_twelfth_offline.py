#!/usr/bin/env python3
"""Standalone verifier for the RSI-TWELFTH-IND bundle (stdlib + cryptography; no CAIN imports)."""
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def root(hs): return sha(b"".join(sorted(bytes.fromhex(h) for h in hs)))

def check(b: Path):
    e=[]
    man=json.loads((b/'MANIFEST.json').read_text()); files=man['files']
    for rel,h in files.items():
        p=b/rel
        if not p.exists(): e.append('missing '+rel); continue
        if sha(p.read_bytes())!=h: e.append('hash '+rel)
    if root(list(files.values()))!=man['merkle_root']: e.append('merkle')
    if (b/'MERKLE_ROOT.txt').read_text().strip()!=man['merkle_root']: e.append('MERKLE_ROOT.txt')
    body={'schema':man['schema'],'files':files,'merkle_root':man['merkle_root'],'public_key':man['public_key'],'created_at':man['created_at']}
    try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['public_key'])).verify(bytes.fromhex(man['signature']),canon(body))
    except Exception: e.append('manifest signature')
    pre=json.loads((b/'RSI_TWELFTH_PREREGISTRATION.json').read_text())
    sal=json.loads((b/'SALTS.revealed.json').read_text())['salts']
    if sha(json.dumps(sal).encode())!=pre['salt_commitment']: e.append('salt commitment')
    rep=json.loads((b/'RSI_TWELFTH_RUN_REPORT.json').read_text())
    if rep.get('prereg_sha256')!=pre['prereg_sha256']: e.append('prereg sha')
    S=rep['summary']
    def all_(fn): return all(fn(S[t]) for t in S)
    h1=all_(lambda a:a['FIXED']['solved']['3']==20 and all(a['FIXED']['solved'][str(r)]==0 for r in range(4,13)))
    h2=all_(lambda a:all(a['SELF_REWRITE']['solved'][str(r)]==0 for r in range(4,13)))
    h3=all_(lambda a:all(a['OPEN_STREAM']['solved'][str(r)]==0 for r in range(4,13)))
    h4=all_(lambda a:all(a['EXCHANGE_GOAL']['solved'][str(r)]==20 for r in range(4,13)) and a['EXCHANGE_GOAL']['packages']==9 and a['EXCHANGE_GOAL']['false_tools_admitted']==0)
    h5=all_(lambda a:a['EXCHANGE_GOAL']['packages']<a['EXCHANGE_RANDOM']['packages'])
    h6=all_(lambda a:a['UNVERIFIED']['false_tools_admitted']>=1 and a['EXCHANGE_GOAL']['false_tools_admitted']==0)
    H=rep['hypotheses']
    for name,want in (('H1',h1),('H2',h2),('H3',h3),('H4',h4),('H5',h5),('H6',h6)):
        k=next((x for x in H if x.startswith(name+'_')),None)
        if k is None or bool(H[k]['supported'])!=bool(want): e.append('hypothesis '+name)
    if h1 and h2 and h3 and h4 and h5 and h6 and rep['verdict']!='RSI_TWELFTH_RUNG_SUPPORTED': e.append('verdict')
    if rep.get('external_review')!='NOT_OBTAINED': e.append('external review label')
    if int(rep.get('model_calls',-1))!=0: e.append('model calls')
    return (not e),e

if __name__=='__main__':
    ok,e=check(Path(sys.argv[1] if len(sys.argv)>1 else '.'))
    print(json.dumps({'ok':ok,'errors':e},indent=1)); sys.exit(0 if ok else 1)
