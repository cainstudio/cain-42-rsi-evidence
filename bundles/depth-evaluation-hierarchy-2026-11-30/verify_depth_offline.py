#!/usr/bin/env python3
"""Standalone auditor for DEPTH-1. Re-derives the whole curve from the salts."""
import hashlib,json,random,statistics,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
N_ROWS,N_CAND,T=256,40,4000
DEPTHS=(1,2,3,4,5,6,8,10,12,16,20,24,32); FLIPS=(2,3,4,5,6,8,10,12,14,16)
Z975,ZPOW,SESOI=1.959964,0.841621,0.02
F=[]
def ck(c,m):
    print(('PASS ' if c else 'FAIL ')+m); (None if c else F.append(m))
canon=lambda o: json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
sha=lambda b: hashlib.sha256(b).hexdigest()
def merkle(fs):
    l=sorted(sha(p.read_bytes()) for p in fs)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b'')
def rg(salt,w,tag):
    return random.Random(int.from_bytes(hashlib.sha256(f"{salt}|{w}|{tag}".encode()).digest()[:8],'big'))
def world(salt,w):
    r=rg(salt,w,'world'); truth=[1 if r.random()<.5 else 0 for _ in range(N_ROWS)]; dec=[]
    while len(dec)<N_CAND-1:
        k=FLIPS[len(dec)%len(FLIPS)]; d=truth[:]
        for i in r.sample(range(N_ROWS),k): d[i]^=1
        dec.append(d)
    pos=r.randrange(N_CAND); return truth,dec[:pos]+[truth]+dec[pos:]
def ladder(salt,w,d,truth,cands):
    rr=rg(salt,w,str(d)); surv=list(range(N_CAND)); spend=0
    for st in range(d):
        per=max(1,(T//d)//max(1,len(surv)))
        rows=[(i,truth[i]) for i in (rr.randrange(N_ROWS) for _ in range(per))]
        spend+=len(rows)*len(surv); sc=[]
        for ci in surv:
            t=cands[ci]; sc.append((-sum(1 for (i,y) in rows if t[i]==y)/len(rows),ci))
        sc.sort(); keep=max(2,(len(surv)+1)//2) if st<d-1 else 1; surv=[ci for _,ci in sc[:keep]]
    win=surv[0]; acc=sum(1 for a,b in zip(cands[win],truth) if a==b)/N_ROWS
    return {'winner':win,'acc':acc,'spend':spend,'d':d}
def main():
    d=Path(sys.argv[1]).resolve(); man=json.loads((d/'MANIFEST.json').read_text())
    files=sorted(p for p in d.rglob('*') if p.is_file() and p.name not in ('MANIFEST.json','MERKLE_ROOT.txt','VERIFICATION_RESULTS.json','TAMPER_RESULTS.json'))
    body={k:v for k,v in man.items() if k!='signature'}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(body)); ck(True,'manifest signature')
    except Exception: ck(False,'manifest signature')
    exp={str(p.relative_to(d)):sha(p.read_bytes()) for p in files}
    ck(exp==man['files'],'file hashes'); ck(sorted(man.get('bundle_files',[]))==sorted(exp),'no unlisted file')
    ck(merkle(files)==man['merkle_root'],'merkle root')
    pre=json.loads((d/'DEPTH_PREREGISTRATION.json').read_text()); frz=json.loads((d/'DEPTH_ENGINE_FREEZE.json').read_text())
    salts=json.loads((d/'SALTS.revealed.json').read_text())
    ck(sha(canon(salts))==pre['salt_commitment']==frz['salt_commitment'],'salt commitment')
    ck(sha(canon(pre))==frz['prereg_sha256'],'prereg hash')
    rows=json.loads((d/'DEPTH_ROWS.json').read_text()); rep=json.loads((d/'DEPTH_RUN_REPORT.json').read_text())
    rec=[]
    for s,salt in salts.items():
        for w in range(64):
            truth,c=world(salt,w); cur={str(k):ladder(salt,w,k,truth,c) for k in DEPTHS}; cur['salt']=s; cur['world']=w; rec.append(cur)
    ck(rec==rows,'all 128 rows re-derived from the salts')
    curve={s:{str(k):round(sum(r[str(k)]['acc'] for r in rec if r['salt']==s)/64,6) for k in DEPTHS} for s in salts}
    for s in salts:
        for k in DEPTHS: ck(curve[s][str(k)]==rep['curve'][s][str(k)],f'curve {s}/{k}')
    ck(rep['model_calls']==0,'model calls 0'); ck(rep['verdict']=='DEPTH_CURVE_MEASURED' or rep['verdict']=='DEPTH_CURVE_PARTIAL','verdict enum')
    print(f"\n{len(F)} failed check(s)"); return 1 if F else 0
if __name__=='__main__': raise SystemExit(main())
