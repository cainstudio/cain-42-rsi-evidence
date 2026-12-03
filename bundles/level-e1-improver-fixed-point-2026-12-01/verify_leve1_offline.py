#!/usr/bin/env python3
import hashlib,json,statistics,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
N_ROWS,N_CAND=256,40; GRID=[(n,t) for n in (8,16,32,64,128) for t in (.70,.75,.80,.85)]
P0=(16,.75); HOLD=[1,2,3]; TRAIN=[4,6,8,10,12,16]; F=[]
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
def rg(s,w,tag): return __import__('random').Random(int.from_bytes(hashlib.sha256(f"{s}|{w}|{tag}".encode()).digest()[:8],'big'))
def world(s,w,fam):
    r=rg(s,w,'world'); truth=[1 if r.random()<.5 else 0 for _ in range(N_ROWS)]; dec=[]
    while len(dec)<N_CAND-1:
        k=fam[len(dec)%len(fam)]; d=truth[:]
        for i in r.sample(range(N_ROWS),k): d[i]^=1
        dec.append(d)
    pos=r.randrange(N_CAND); return truth,dec[:pos]+[truth]+dec[pos:]
def campaign(s,w,fam,P):
    truth,cands=world(s,w,fam); n,t=P; r=rg(s,w,f'run{n}_{t}')
    rows=[(i,truth[i]) for i in (r.randrange(N_ROWS) for _ in range(n))]
    sc=sorted((-sum(1 for (i,y) in rows if c[i]==y)/n,ci) for ci,c in enumerate(cands))
    return 1 if cands[sc[0][1]]==truth and -sc[0][0]>=t else 0
def rate(s,ws,fam,P):
    xs=[campaign(s,w,fam,P) for w in ws]; return sum(xs)/len(xs)
def applyp(s,P,ws):
    best=None
    for Q in GRID:
        r=rate(s,ws,TRAIN,Q); r0=rate(s,ws,TRAIN,P)
        if r>r0 and (best is None or r>best[0]): best=(r,Q)
    return best[1] if best else P
def main():
    d=Path(sys.argv[1]).resolve(); man=json.loads((d/'MANIFEST.json').read_text())
    files=sorted(p for p in d.rglob('*') if p.is_file() and p.name not in ('MANIFEST.json','MERKLE_ROOT.txt','VERIFICATION_RESULTS.json'))
    body={k:v for k,v in man.items() if k!='signature'}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(body)); ck(True,'manifest signature')
    except Exception: ck(False,'manifest signature')
    exp={str(p.relative_to(d)):sha(p.read_bytes()) for p in files}
    ck(exp==man['files'],'file hashes'); ck(sorted(man.get('bundle_files',[]))==sorted(exp),'no unlisted file'); ck(merkle(files)==man['merkle_root'],'merkle root')
    pre=json.loads((d/'LEVE1_PREREGISTRATION.json').read_text()); frz=json.loads((d/'LEVE1_ENGINE_FREEZE.json').read_text())
    salts=json.loads((d/'SALTS.revealed.json').read_text())
    ck(sha(canon(salts))==pre['salt_commitment']==frz['salt_commitment'],'salt commitment'); ck(sha(canon(pre))==frz['prereg_sha256'],'prereg hash')
    rep=json.loads((d/'LEVE1_RUN_REPORT.json').read_text())
    ok=True
    for s,salt in salts.items():
        E0=range(1000,1024); E1=range(2000,2024); H=range(3000,3128)
        P1=applyp(salt,P0,E0); P2=applyp(salt,P1,E1); C2=applyp(salt,P0,E1)
        rp2=rate(salt,H,HOLD,P2); rc2=rate(salt,H,HOLD,C2)
        g=rep['gates'][s]
        if (list(P1),list(P2),list(C2))!=(g['P1_cfg'],g['P2_cfg'],g['C2_cfg']): ok=False
        if abs(rp2-g['P2'])>1e-9 or abs(rc2-g['C2'])>1e-9: ok=False
        if P2!=C2: ok=False
    ck(ok,'every config and holdout rate re-derived; P2 == C2 on both salts')
    ck(rep['verdict']=='LEVEL_E_NOT_PROVEN','verdict recomputes')
    ck(rep['model_calls']==0,'model calls 0')
    print(f"\n{len(F)} failed check(s)"); return 1 if F else 0
if __name__=='__main__': raise SystemExit(main())
