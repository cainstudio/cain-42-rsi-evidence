#!/usr/bin/env python3
"""RBL-1 verifier: recomputes the estimate, decision and hypotheses from the 192 shipped blocks."""
from __future__ import annotations
import hashlib,json,math,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
STATUS="AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL"; SESOI=0.05; ALT=0.15; Z=2.801585
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(fs):
    l=sorted(sha(p.read_bytes()) for p in fs)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b"")
def dec(m,se,s):
    mde=Z*se
    if mde>=s: return "UNDERPOWERED",mde
    if m>=s and m>=mde: return "CONFIRMED",mde
    if m<=-s and abs(m)>=mde: return "NEGATIVE",mde
    return "INFORMATIVE_NULL",mde
def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve(); ck,fail=[],[]
    def check(n,ok,d=""):
        ck.append({"check":n,"ok":bool(ok),"detail":str(d)[:200]})
        if not ok: fail.append(n)
    pre=json.loads((root/"RBL_PREREGISTRATION.json").read_text()); frz=json.loads((root/"RBL_ENGINE_FREEZE.json").read_text())
    rd=json.loads((root/"RBL_ROWS.json").read_text()); rep=json.loads((root/"RBL_RUN_REPORT.json").read_text()); man=json.loads((root/"MANIFEST.json").read_text())
    body={k:v for k,v in pre.items() if k!="prereg_sha256"}
    check("prereg hash",sha(canon(body))==pre["prereg_sha256"])
    check("freeze binds prereg",frz["prereg_sha256"]==pre["prereg_sha256"])
    check("report/rows bind prereg",rep["prereg_sha256"]==pre["prereg_sha256"]==rd["prereg_sha256"])
    check("report/rows bind engine",rep["engine_sha256"]==frz["files"]==rd["engine_sha256"]==pre["engine_files"])
    check("sealed",rep.get("sealed") is True and rd.get("sealed") is True)
    if fail:
        print(json.dumps({"checks":len(ck),"passed":sum(x["ok"] for x in ck),"failed":fail},indent=1)); return 1
    blocks=rd["blocks"]; J=len(blocks); ys=[b["diff"] for b in blocks]; m=sum(ys)/J
    sd=math.sqrt(sum((y-m)**2 for y in ys)/(J-1)); se=sd/math.sqrt(J)
    v5,mde5=dec(m,se,SESOI); v15,mde15=dec(m,se,ALT)
    check("192 blocks with 24 pairs",J==192 and all(b["n"]==24 for b in blocks))
    check("mean",abs(round(m,6)-rep["summary"]["mean"])<1e-9)
    check("se",abs(round(se,6)-rep["summary"]["se"])<1e-9 and abs(round(mde5,6)-rep["summary"]["mde"])<1e-9)
    check("decisions",(v5,v15)==(rep["summary"]["decision"],rep["summary"]["decision_15"]))
    per={}
    for s in sorted({b["salt"] for b in blocks}):
        yy=[b["diff"] for b in blocks if b["salt"]==s]; mm=sum(yy)/len(yy)
        sdv=math.sqrt(sum((y-mm)**2 for y in yy)/(len(yy)-1)); per[s]={"n":len(yy),"mean":round(mm,6),"se":round(sdv/math.sqrt(len(yy)),6),"decision":dec(mm,sdv/math.sqrt(len(yy)),SESOI)[0]}
    check("per-salt",per==rep["summary"]["by_salt"])
    hy={"H1_192_blocks":J==192 and all(b["n"]==24 for b in blocks),
        "H2_design_adequate":mde5<=SESOI,"H3_decided_at_5_points":v5!="UNDERPOWERED",
        "H4_effect_at_least_15":m>=ALT,"H5_replicated_across_salts":len({p["decision"] for p in per.values()})==1,
        "H6_block_variance_small":sd<=0.20}
    for k,v in hy.items(): check(k,rep["hypotheses"][k]["supported"]==bool(v),v)
    vs="REPEATED_BLOCK_DECISION_CONFIRMED" if all(hy.values()) else "NOT_SUPPORTED"
    check("verdict",rep["verdict"]==vs==rd["verdict"])
    check("counts",rep["hypotheses_supported"]==sum(hy.values()) and rep["hypotheses_total"]==len(hy))
    check("status",rep["status"]==STATUS==pre["status"])
    check("no model calls",rep.get("model_calls")==0 and man.get("model_calls")==0)
    check("external review not claimed",rep.get("external_review")=="NOT_OBTAINED")
    files=sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name not in ("MANIFEST.json","MERKLE_ROOT.txt","VERIFICATION_RESULTS.json","TAMPER_RESULTS.json"))
    mb={k:man[k] for k in ("schema","study","status","name","created_at","verifier","pubkey_ed25519","files","merkle_root","engine_withheld","external_review","model_calls")}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),canon(mb)); check("manifest signature",True)
    except Exception: check("manifest signature",False)
    check("file hashes",all(man["files"].get(str(p.relative_to(root)))==sha(p.read_bytes()) for p in files))
    check("manifest set",sorted(man["files"])==sorted(str(p.relative_to(root)) for p in files))
    check("merkle",man["merkle_root"]==merkle(files))
    check("source withheld",man.get("engine_withheld") is True and not any(p.suffix==".py" and "verify" not in p.name for p in files))
    print(json.dumps({"checks":len(ck),"passed":sum(x["ok"] for x in ck),"failed":fail,"verdict":rep["verdict"]},indent=1))
    return 0 if not fail else 1
if __name__=="__main__": raise SystemExit(main())
