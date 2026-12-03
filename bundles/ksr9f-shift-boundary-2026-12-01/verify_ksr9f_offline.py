#!/usr/bin/env python3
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
    d=Path(d); m=json.loads((d/'MANIFEST.json').read_text()); e=[]
    for rel,h in m['files'].items():
        p=d/rel
        if not p.exists() or sha(p)!=h: e.append('hash '+rel)
    if merkle(list(m['files'].values()))!=m['merkle_root']: e.append('merkle')
    pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(m['public_key_hex'])); body={k:v for k,v in m.items() if k!='signature_hex'}
    try: pub.verify(bytes.fromhex(m['signature_hex']),json.dumps(body,sort_keys=True,separators=(',',':')).encode())
    except Exception: e.append('signature')
    r=json.loads((d/'KSR9F_RESULTS.json').read_text()); runs=r['runs']
    def mean(f,k): return round(st.mean(x[f][k] for x in runs),6)
    pi={k:mean('in_dist',k) for k in ('G0','RESTART','REUSE_A','FLAT')}; ps={k:mean('shift',k) for k in ('G0','RESTART','REUSE_A','TARGET_B','FULL','FLAT','ORACLE')}
    if pi!=r['pooled']['in_dist'] or ps!=r['pooled']['shift']: e.append('pooled')
    cond=[pi['REUSE_A']>=.8 and pi['REUSE_A']-pi['RESTART']>=.2, ps['REUSE_A']-ps['RESTART']<.1, ps['TARGET_B']-ps['RESTART']>=.2, ps['FULL']>=ps['TARGET_B'], ps['REUSE_A']-ps['FLAT']<.2,
          all(x['in_dist']['REUSE_A']-x['in_dist']['RESTART']>=.2 and x['shift']['REUSE_A']-x['shift']['RESTART']<.1 for x in runs)]
    if sum(cond)!=r['confirmed'] or sum(cond)!=r['total']: e.append('hypotheses')
    if r['verdict']!='SHIFT_BOUNDARY_CONFIRMED': e.append('verdict')
    if 'AGI: NOT ESTABLISHED' not in r['status_line']: e.append('status')
    return e,{'in_dist':pi,'shift':ps,'confirmed':sum(cond)}
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else '.')
    if '--tamper' in sys.argv:
        import tempfile,shutil
        with tempfile.TemporaryDirectory() as td:
            t=Path(td)/'b'; shutil.copytree(d,t); p=t/'KSR9F_RESULTS.json'; o=json.loads(p.read_text()); o['verdict']='GENERAL_RSI_PROVEN'; p.write_text(json.dumps(o,indent=1))
            e,_=core(t); print(json.dumps({'tamper_rejected':bool(e),'errors':e[:3]})); return 0 if e else 1
    e,i=core(d); print(json.dumps({'ok':not e,'errors':e,'info':i},indent=1)); return 0 if not e else 1
if __name__=='__main__': sys.exit(main())
