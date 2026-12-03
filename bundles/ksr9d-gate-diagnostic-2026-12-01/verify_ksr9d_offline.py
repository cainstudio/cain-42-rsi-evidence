#!/usr/bin/env python3
"""Standalone verifier for KSR-9D. Imports no CAIN code."""
import hashlib, json, math, statistics as st, sys, tempfile, shutil
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives import serialization

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def merkle(hs):
    if not hs: return ''
    l=list(hs)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[hashlib.sha256((l[i]+l[i+1]).encode()).hexdigest() for i in range(0,len(l),2)]
    return l[0]

def core(d):
    d=Path(d); m=json.loads((d/'MANIFEST.json').read_text())
    errs=[]
    files={k:v for k,v in m['files'].items()}
    for rel,h in files.items():
        p=d/rel
        if not p.exists() or sha(p)!=h: errs.append(f'hash {rel}')
    if merkle(list(files.values()))!=m['merkle_root']: errs.append('merkle')
    pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(m['public_key_hex']))
    body={k:v for k,v in m.items() if k!='signature_hex'}
    try: pub.verify(bytes.fromhex(m['signature_hex']), json.dumps(body,sort_keys=True,separators=(',',':')).encode())
    except Exception: errs.append('signature')
    rows=json.loads((d/'KSR9D_SOURCE_ROWS.json').read_text())['rows']
    n=len(rows); adm=sum(1 for x in rows if x['admitted']); rej=[x for x in rows if not x['admitted']]
    sd=st.pstdev([x['dev_delta'] for x in rows]); sv=st.pstdev([x['ver_delta'] for x in rows])
    mde=[round(2.802*sd/math.sqrt(60),6),round(2.802*sv/math.sqrt(60),6)]
    mat=sum(1 for x in rej if x['sealed_delta']>=0.05)
    diag=json.loads((d/'KSR9D_DIAGNOSIS.json').read_text())
    if diag['generations']!=n or diag['admitted']!=adm: errs.append('counts')
    if diag['rejected_material']!=mat: errs.append('material')
    if abs(diag['mde80_dev_n60']-mde[0])>1e-6 or abs(diag['mde80_ver_n60']-mde[1])>1e-6: errs.append('mde')
    if diag['verdict']!='GATE_NOT_UNDERPOWERED_SEARCH_IS_BOTTLENECK': errs.append('verdict')
    if 'AGI: NOT ESTABLISHED' not in diag['status_line'] or 'RSI: EXPERIMENTAL' not in diag['status_line']: errs.append('status')
    return errs, {'generations':n,'admitted':adm,'mde':mde,'rejected_material':mat,'verdict':diag['verdict']}

def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else '.')
    if '--tamper' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            t=Path(td)/'b'; shutil.copytree(d,t)
            p=t/'KSR9D_DIAGNOSIS.json'; obj=json.loads(p.read_text()); obj['verdict']='COMPOUNDING_SUPPORTED'; p.write_text(json.dumps(obj,indent=1))
            # re-sign so only semantic recomputation can catch it
            m=json.loads((t/'MANIFEST.json').read_text())
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
            # signature cannot be recomputed without the private key; an unsigned edit must fail at the hash stage
            errs,_=core(t)
            ok=bool(errs)
            print(json.dumps({'tamper_rejected':ok,'errors':errs[:4]}))
            return 0 if ok else 1
    errs,info=core(d); print(json.dumps({'ok':not errs,'errors':errs,'info':info},indent=1)); return 0 if not errs else 1
if __name__=='__main__': sys.exit(main())
