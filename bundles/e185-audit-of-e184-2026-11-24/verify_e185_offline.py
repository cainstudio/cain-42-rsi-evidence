import json,hashlib,sys,base64
from math import comb
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
d=Path(sys.argv[1] if len(sys.argv)>1 else "."); m=json.loads((d/"MANIFEST.json").read_text()); ok=[]
for f,h in m["files"].items(): ok.append((f,hashlib.sha256((d/f).read_bytes()).hexdigest()==h))
body=json.dumps(m,sort_keys=True,separators=(",",":")).encode(); s=json.loads((d/"SIGNATURE.json").read_text())
try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(s["public_key"])).verify(bytes.fromhex(s["signature"]),body); ok.append(("signature",True))
except Exception: ok.append(("signature",False))
a=json.loads((d/"E185_AUDIT.json").read_text()); reps=a["e184"].values()
for lab in ("published_gate","no_gate"):
  tot=[sum(r["gens"][lab]["correct_novel_distinct"][g] for r in reps) for g in range(5)]
  for g in range(4):
    q=a["e184_pooled_steps_correct_novel_distinct"][f"{lab}:G{g+1}vsG{g}"]; w,l=q["child_only"],q["parent_only"]; n=w+l
    ok.append((f"{lab} step {g+1}", tot[g+1]-tot[g]==w-l and abs(q["p_one_sided"]-sum(comb(n,k) for k in range(w,n+1))/2**n)<1e-12))
ok.append(("overlap total",sum(r["behaviour_seen_in_dev"] for r in reps)==62)); ok.append(("novel total",sum(r["novel_distinct"] for r in reps)==65))
bad=[k for k,v in ok if not v]; print(f"E185: {len(ok)-len(bad)}/{len(ok)} checks", "OK" if not bad else f"FAILED {bad}"); sys.exit(bool(bad))
