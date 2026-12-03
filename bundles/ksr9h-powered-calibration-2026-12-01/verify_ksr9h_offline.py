#!/usr/bin/env python3
import hashlib,json,sys,statistics as st,math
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
    r=json.loads((d/'KSR9H_RESULTS.json').read_text()); rows=[x for run in r['runs'] for x in run['rows']]
    rates={k:round(st.mean(x[k] for x in rows),6) for k in ('RESTART','REUSE_A','CALIBRATE','TARGET_B','FLAT')}
    if any(abs(rates[k]-r['pooled'][k])>1e-5 for k in rates): e.append('pooled')
    dif=[x['CALIBRATE']-x['REUSE_A'] for x in rows]; sd=st.pstdev(dif); mde=round(2.802*sd/math.sqrt(len(dif)),6)
    if abs(mde-r['paired']['mde80'])>1e-6 or len(dif)!=r['paired']['n'] or r['paired']['n']<740: e.append('paired')
    h05='SUPPORTED' if (st.mean(dif)>=.2 and mde<=.05) else ('INCONCLUSIVE' if mde>.05 else 'NOT_SUPPORTED')
    h1='SUPPORTED' if rates['REUSE_A']-rates['RESTART']<.1 else 'NOT_SUPPORTED'
    if r['hypotheses'][0]['verdict']!=h05 or r['hypotheses'][1]['verdict']!=h1: e.append('hypotheses')
    if 'AGI: NOT ESTABLISHED' not in r['status_line']: e.append('status')
    return e,{'rates':rates,'mde':mde,'h05':h05,'h1':h1,'n':len(dif)}
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else '.')
    if '--tamper' in sys.argv:
        import tempfile,shutil
        with tempfile.TemporaryDirectory() as td:
            t=Path(td)/'b'; shutil.copytree(d,t); p=t/'KSR9H_RESULTS.json'; o=json.loads(p.read_text()); o['paired']['mde80']=0.01; p.write_text(json.dumps(o,indent=1))
            e,_=core(t); print(json.dumps({'tamper_rejected':bool(e),'errors':e[:3]})); return 0 if e else 1
    e,i=core(d); print(json.dumps({'ok':not e,'errors':e,'info':i},indent=1)); return 0 if not e else 1
if __name__=='__main__': sys.exit(main())
