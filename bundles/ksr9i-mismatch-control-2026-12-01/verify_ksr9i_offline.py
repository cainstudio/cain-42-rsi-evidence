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
    r=json.loads((d/'KSR9I_RESULTS.json').read_text()); rows=[x for run in r['runs'] for x in run['rows']]
    rates={k:round(st.mean(x[k] for x in rows),6) for k in ('RESTART','MATCH','MISMATCH','TARGET_B','FLAT')}
    if any(abs(rates[k]-r['pooled'][k])>1e-5 for k in rates): e.append('pooled')
    def md(key):
        a,b=key.split('_minus_'); dif=[x[a]-x[b] for x in rows]; sd=st.pstdev(dif)
        return round(st.mean(dif),6),round(2.802*sd/math.sqrt(len(dif)),6),len(dif)
    mm=md('MATCH_minus_MISMATCH'); xr=md('MISMATCH_minus_RESTART')
    if abs(mm[0]-r['paired']['match_minus_mismatch']['mean'])>1e-5 or abs(mm[1]-r['paired']['match_minus_mismatch']['mde80'])>1e-6: e.append('paired')
    h1='SUPPORTED' if mm[0]>=.4 and mm[1]<=.05 else ('INCONCLUSIVE' if mm[1]>.05 else 'NOT_SUPPORTED')
    h2='SUPPORTED' if xr[0]<.1 else 'NOT_SUPPORTED'
    if r['hypotheses'][0]['verdict']!=h1 or r['hypotheses'][1]['verdict']!=h2: e.append('hypotheses')
    if r['verdict']!='CONTENT_SPECIFICITY_REFUTED': e.append('verdict')
    if 'AGI: NOT ESTABLISHED' not in r['status_line']: e.append('status')
    return e,{'rates':rates,'mm':mm,'xr':xr,'h1':h1,'h2':h2}
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else '.')
    if '--tamper' in sys.argv:
        import tempfile,shutil
        with tempfile.TemporaryDirectory() as td:
            t=Path(td)/'b'; shutil.copytree(d,t); p=t/'KSR9I_RESULTS.json'; o=json.loads(p.read_text()); o['verdict']='CONTENT_SPECIFIC_CONFIRMED'; p.write_text(json.dumps(o,indent=1))
            e,_=core(t); print(json.dumps({'tamper_rejected':bool(e),'errors':e[:3]})); return 0 if e else 1
    e,i=core(d); print(json.dumps({'ok':not e,'errors':e,'info':i},indent=1)); return 0 if not e else 1
if __name__=='__main__': sys.exit(main())
