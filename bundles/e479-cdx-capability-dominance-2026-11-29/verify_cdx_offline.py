#!/usr/bin/env python3
import json,sys,hashlib,statistics as st
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":")).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
D=Path(__file__).resolve().parent
man=json.loads((D/"MANIFEST.json").read_text()); rep=json.loads((D/"CDX_RUN_REPORT.json").read_text())
pre=json.loads((D/"CDX_PREREGISTRATION.json").read_text()); f=[]
def ck(n,ok):
    print(("PASS " if ok else "FAIL ")+n)
    if not ok: f.append(n)
b={k:v for k,v in man.items() if k!="signature"}
Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(bytes.fromhex(man["signature"]),canon(b)); ck("manifest_signature",True)
for fn,w in man["files"].items(): ck("file:"+fn, sha((D/fn).read_bytes())==w)
ck("merkle_file",(D/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
sc=pre.get("salts_commit") or pre["design"]["salts_commit"]
for i,c in enumerate(sc): ck(f"salt_commit_{i}", sha(bytes.fromhex(rep["salts_revealed"][i]))==c)
for key,res in rep["results"].items():
    for arm in ("inc","old","new","route"):
        for fam in ("A","B","C"):
            m=st.mean([x[arm][fam] for x in res["blocks"]])
            ck(f"{key}:{arm}:{fam}", abs(m-res["aggregate"][arm][fam])<1e-6)
s=[rep["results"][k]["aggregate"] for k in rep["results"]]
chk={"H1": all(x["new"]["AB"]-x["inc"]["AB"]>=0.02 for x in s),
     "H2": all(x["new"]["AB"]>=x["old"]["AB"] for x in s),
     "H3": all(x["route"]["C"]-x["inc"]["C"]>=0.02 for x in s)}
ck("checks", chk==rep["checks"])
v="SUPPORTED" if all(chk.values()) else ("PARTIAL" if sum(chk.values())>=2 else "NOT_SUPPORTED")
ck("verdict", v==rep["verdict"])
ck("status", rep["status"]=="AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL")
print(f"\n{'OK' if not f else 'FAILED'}: {len(f)} failure(s)"); sys.exit(0 if not f else 1)
