#!/usr/bin/env python3
"""Standalone record verifier for KSR-9E. Recomputes pooled rates and hypotheses from rows."""
import hashlib,json,sys,statistics as st
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def merkle(hs):
    l=list(hs)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[hashlib.sha256((l[i]+l[i+1]).encode()).hexdigest() for i in range(0,len(l),2)]
    return l[0]
def core(d):
    d=Path(d); m=json.loads((d/'MANIFEST.json').read_text()); errs=[]
    for rel,h in m['files'].items():
        p=d/rel
        if not p.exists() or sha(p)!=h: errs.append('hash '+rel)
    if merkle(list(m['files'].values()))!=m['merkle_root']: errs.append('merkle')
    pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(m['public_key_hex'])); body={k:v for k,v in m.items() if k!='signature_hex'}
    try: pub.verify(bytes.fromhex(m['signature_hex']),json.dumps(body,sort_keys=True,separators=(',',':')).encode())
    except Exception: errs.append('signature')
    r=json.loads((d/'KSR9E_RESULTS.json').read_text()); rows=r['runs']; keys=['G0','G1_NO_REUSE','RESTART','REUSE','REUSE_HALF','REUSE_CORRUPT','FLAT','ORACLE']
    pooled={k:round(st.mean(x[k] for x in rows),6) for k in keys}
    if pooled!=r['pooled']: errs.append('pooled')
    p=pooled
    cond=[p['REUSE']-p['G1_NO_REUSE']>=.20,p['REUSE']-p['RESTART']>=.20,p['REUSE']-p['FLAT']>=.20,p['G1_NO_REUSE']<p['REUSE_HALF']<p['REUSE'],p['REUSE_CORRUPT']-p['G1_NO_REUSE']<=.05,all(x['REUSE']>x['RESTART'] for x in rows)]
    if sum(cond)!=r['confirmed'] or sum(cond)!=r['total']: errs.append('hypotheses')
    if r['verdict']!='REUSE_GENERATION_ADVANTAGE_SUPPORTED': errs.append('verdict')
    if 'AGI: NOT ESTABLISHED' not in r['status_line']: errs.append('status')
    return errs,{'pooled':pooled,'confirmed':sum(cond)}
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else '.')
    if '--tamper' in sys.argv:
        import tempfile,shutil
        with tempfile.TemporaryDirectory() as td:
            t=Path(td)/'b'; shutil.copytree(d,t); p=t/'KSR9E_RESULTS.json'; o=json.loads(p.read_text()); o['verdict']='GENERAL_RSI_PROVEN'; p.write_text(json.dumps(o,indent=1))
            e,_=core(t); print(json.dumps({'tamper_rejected':bool(e),'errors':e[:3]})); return 0 if e else 1
    e,i=core(d); print(json.dumps({'ok':not e,'errors':e,'info':i},indent=1)); return 0 if not e else 1
if __name__=='__main__': sys.exit(main())
