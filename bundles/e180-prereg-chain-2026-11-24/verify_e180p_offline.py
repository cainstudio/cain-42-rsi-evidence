import json,hashlib,sys,math
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
d=Path(sys.argv[1] if len(sys.argv)>1 else ".");m=json.loads((d/"MANIFEST.json").read_text());ok=[(f,hashlib.sha256((d/f).read_bytes()).hexdigest()==x) for f,x in m["files"].items()]
s=json.loads((d/"SIGNATURE.json").read_text())
try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(s["public_key"])).verify(bytes.fromhex(s["signature"]),json.dumps(m,sort_keys=True,separators=(",",":")).encode());ok.append(("sig",True))
except Exception: ok.append(("sig",False))
V=json.loads((d/"VERDICT.json").read_text());cons={}
for l in ("main","rep1","rep2","rep3"):
  A=json.loads((d/f"answers_{l}.json").read_text());by={}
  for r in map(json.loads,(d/f"rows_{l}.jsonl").read_text().splitlines()):
    p=r["predictions"] or [];c=sum(x==y for x,y in zip(p,A[r["task_id"]]));ok.append((l+r["task_id"]+str(r["generation"]),c==r["correct"] and r["total"]==len(A[r["task_id"]])));by.setdefault(r["generation"],{})[r["task_id"]]=r["correct"]==r["total"]
  n=0
  for g in range(1,7):
    a,b=by[g],by[g-1];w=sum(a[k] and not b[k] for k in a);q=sum(b[k] and not a[k] for k in a);t=w+q;p=sum(math.comb(t,k) for k in range(w,t+1))/2**t if t else 1.0
    z=V["steps"][l][g-1];ok.append((l+"step"+str(g),(w,q)==(z["wins"],z["losses"]) and abs(p-z["p_one_sided"])<1e-12))
    if w>q and p<.05 and n==g-1:n+=1
  cons[l]=n
ok.append(("consecutive",cons==V["consecutive_supported"]));ok.append(("verdict",(V["verdict"]=="MULTIGEN_COMPOUNDING_SUPPORTED")==(cons["main"]>=3 and sum(cons[k]>=3 for k in ("rep1","rep2","rep3"))>=2)))
bad=[k for k,v in ok if not v];print(f"E180 prereg chain: {len(ok)-len(bad)}/{len(ok)} checks","OK" if not bad else f"FAILED {bad[:5]}");sys.exit(bool(bad))
