import json,hashlib,sys,math
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
d=Path(sys.argv[1] if len(sys.argv)>1 else "."); m=json.loads((d/"MANIFEST.json").read_text()); ok=[]
for f,x in m["files"].items(): ok.append((f,hashlib.sha256((d/f).read_bytes()).hexdigest()==x))
s=json.loads((d/"SIGNATURE.json").read_text())
try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(s["public_key"])).verify(bytes.fromhex(s["signature"]),json.dumps(m,sort_keys=True,separators=(",",":")).encode()); ok.append(("signature",True))
except Exception: ok.append(("signature",False))
pre=json.loads((d/"PREREGISTRATION.json").read_text()); sl=json.loads((d/"SALTS.json").read_text()); an=json.loads((d/"ANALYSIS.json").read_text())
for k,v in sl.items(): ok.append(("salt "+k,hashlib.sha256(v.encode()).hexdigest()==pre["salt_commitments_sha256"][k]))
TC=2.093024054408263
def T(x):
  n=len(x); mu=sum(x)/n; sd=math.sqrt(sum((v-mu)**2 for v in x)/(n-1)); w=TC*sd/math.sqrt(n); return mu,mu-w
for lab in ("main","rep"):
  D=[json.loads(l) for l in (d/f"raw_{lab}.jsonl").read_text().splitlines()]; ok.append((lab+" n",len(D)==20))
  f=lambda a:[sum(x["arms"][a]["curve"][-1])/x["n"] for x in D]; mt=lambda a:[sum(x["arms"][a]["matched_total"])/x["n"] for x in D]
  P={"H1":(f("utility-dedup"),f("first-naive")),"H2":(f("first-dedup"),f("first-naive")),"H3":(f("utility-naive"),f("first-naive")),"H4":(f("first-dedup"),mt("first-dedup"))}
  for k,(a,b) in P.items():
    mu,lo=T([x-y for x,y in zip(a,b)]); r=an[lab]["H"][k]; ok.append((lab+k,abs(mu-r["mean"])<1e-9 and abs(lo-r["ci95"][0])<1e-6)); ok.append((lab+k+" verdict",an[lab]["supported"][k]==(lo>0 and r["holm"]<.05)))
for k in an["verdict"]: ok.append((k,(an["verdict"][k]=="SUPPORTED")==(an["main"]["supported"][k] and an["rep"]["supported"][k])))
bad=[k for k,v in ok if not v]; print(f"E187: {len(ok)-len(bad)}/{len(ok)} checks","OK" if not bad else f"FAILED {bad}"); sys.exit(bool(bad))
