import json,hashlib,sys,math
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
d=Path(sys.argv[1] if len(sys.argv)>1 else ".");m=json.loads((d/"MANIFEST.json").read_text());ok=[(f,hashlib.sha256((d/f).read_bytes()).hexdigest()==x) for f,x in m["files"].items()]
s=json.loads((d/"SIGNATURE.json").read_text())
try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(s["public_key"])).verify(bytes.fromhex(s["signature"]),json.dumps(m,sort_keys=True,separators=(",",":")).encode());ok.append(("sig",True))
except Exception: ok.append(("sig",False))
a=json.loads((d/"ANALYSIS.json").read_text());pre=json.loads((d/"PREREGISTRATION.json").read_text());S=json.loads((d/"SALTS.json").read_text())
for k,v in S.items():
  c=pre["salt_commitments_sha256"][k];ok.append(("salt"+k,c in (hashlib.sha256(v.encode()).hexdigest(),hashlib.sha256(bytes.fromhex(v)).hexdigest())))
R=[json.loads(l) for l in (d/"sealed_rows.jsonl").read_text().splitlines()];n={}
for k,ch in a["chains"].items():
  n[k]=0
  for e in ch:
    r=[x for x in R if x["chain"]==k and x["generation"]==e["generation"]];by={}
    for x in r: by.setdefault(x["campaign"],[]).append(x["child_q"]-x["parent_q"])
    ok.append((f"{k}{e['generation']} rows",len(by)==16 and len({len(v) for v in by.values()})==1))
    mu=sum(x["child_q"]-x["parent_q"] for x in r)/len(r);ok.append((f"{k}{e['generation']} mean",abs(mu-e["task_mean"])<1e-5))
    c=[sum(v)/len(v) for v in by.values()];cm=sum(c)/16;sd=math.sqrt(sum((v-cm)**2 for v in c)/15);lo=cm-2.131449545559323*sd/4
    ok.append((f"{k}{e['generation']} supported",(lo>0)==e["supported"]));n[k]+=e["supported"]
ok.append(("consecutive",n==a["consecutive_supported"]));H=a["verdict"]
ok.append(("H2",(n["main"]>=3)==(H["H2"]=="SUPPORTED")));ok.append(("H3",(max(n["rep1"],n["rep2"])>=3)==(H["H3"]=="SUPPORTED")));ok.append(("H4",any(e["self_generated"] for c in a["chains"].values() for e in c)==(H["H4"]=="SUPPORTED")))
bad=[k for k,v in ok if not v];print(f"E181: {len(ok)-len(bad)}/{len(ok)} checks","OK" if not bad else f"FAILED {bad[:5]}");sys.exit(bool(bad))
