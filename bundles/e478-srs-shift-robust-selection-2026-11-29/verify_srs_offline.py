#!/usr/bin/env python3
import json,sys,hashlib,statistics as st
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":")).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
D=Path(__file__).resolve().parent
man=json.loads((D/"MANIFEST.json").read_text()); rep=json.loads((D/"SRS_RUN_REPORT.json").read_text())
pre=json.loads((D/"SRS_PREREGISTRATION.json").read_text())
f=[]
def ck(n,ok,d=""):
    print(("PASS " if ok else "FAIL ")+n+(" "+d if d else ""))
    if not ok: f.append(n)
b={k:v for k,v in man.items() if k!="signature"}
Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(bytes.fromhex(man["signature"]),canon(b)); ck("manifest_signature",True)
for fn,w in man["files"].items(): ck("file:"+fn, sha((D/fn).read_bytes())==w)
ck("merkle_file",(D/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
sc=pre.get("salts_commit") or pre["design"]["salts_commit"]
for i,c in enumerate(sc): ck(f"salt_commit_{i}", sha(bytes.fromhex(rep["salts_revealed"][i]))==c)
rules=rep["rules"]
for key,res in rep["results"].items():
    for r in rules:
        reg=[blk["choice"][r]["regret"] for blk in res["blocks"]]
        fp=sum(blk["choice"][r]["false"] for blk in res["blocks"])/rep["reps"]
        pm=sum(blk["choice"][r]["promoted"] for blk in res["blocks"])/rep["reps"]
        a=res["by_rule"][r]
        ck(f"{key}:{r}:regret",abs(st.mean(reg)-a["regret"])<1e-6)
        ck(f"{key}:{r}:false",abs(fp-a["false"])<1e-4)
        ck(f"{key}:{r}:promote",abs(pm-a["promote"])<1e-4)
s1=rep["results"]["salt1"]["by_rule"]; s2=rep["results"]["salt2"]["by_rule"]
def better(x,y,fac): return all(s[x]["regret"]<s[y]["regret"]*fac for s in (s1,s2))
chk={"H1_LCB_beats_MEAN":better("LCB","MEAN",0.85),
     "H2_LCB_false_le_MEAN":all(s["LCB"]["false"]<=s["MEAN"]["false"] for s in (s1,s2)),
     "H3_LCB_promotes":all(s["LCB"]["promote"]>=s["MEAN"]["promote"] for s in (s1,s2)),
     "H4_WORST_beats_MEAN":better("WORST","MEAN",0.85),
     "H5_no_zero_regret":all(s[r]["regret"]>0 for s in (s1,s2) for r in rules if r!="ORACLE"),
     "H6_sign_agrees":all((s["MEAN"]["regret"]-s["LCB"]["regret"])>0 for s in (s1,s2))}
ck("checks",chk==rep["checks"])
v="SUPPORTED" if all(chk[k] for k in ("H1_LCB_beats_MEAN","H2_LCB_false_le_MEAN","H6_sign_agrees")) else ("PARTIAL" if sum(chk.values())>=3 else "NOT_SUPPORTED")
ck("verdict",v==rep["verdict"],v)
ck("status",rep["status"]=="AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL")
print(f"\n{'OK' if not f else 'FAILED'}: {len(f)} failure(s)"); sys.exit(0 if not f else 1)
