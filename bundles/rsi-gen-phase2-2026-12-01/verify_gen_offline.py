#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
STATUS="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(fs):
    l=sorted(sha(p.read_bytes()) for p in fs)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b"")
def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve(); ck=[]; fail=[]
    def check(n,ok,d=""):
        ck.append({"check":n,"ok":bool(ok),"detail":str(d)[:200]})
        if not ok: fail.append(n)
    rep=json.loads((root/"GEN_RUN_REPORT.json").read_text()); rd=json.loads((root/"GEN_ROWS.json").read_text())
    pre=json.loads((root/"GEN_PREREGISTRATION.json").read_text()); frz=json.loads((root/"GEN_ENGINE_FREEZE.json").read_text())
    rev=json.loads((root/"SALTS.revealed.json").read_text()); man=json.loads((root/"MANIFEST.json").read_text())
    body={k:v for k,v in pre.items() if k!="prereg_sha256"}
    check("prereg hash",sha(canon(body))==pre["prereg_sha256"])
    check("freeze binds prereg",frz["prereg_sha256"]==pre["prereg_sha256"]==rep["prereg_sha256"])
    check("engine freeze",frz["files"]==pre["engine_files"])
    salts=rev["salts"]
    check("salt commitment",sha(json.dumps(salts).encode())==pre["salt_commitment"])
    check("salts used",rd["design"]["salts"]==salts==rep["design"]["salts"])
    check("sealed",rep.get("sealed") is True and rd.get("sealed") is True and not rep.get("pilot"))
    if fail:
        print(json.dumps({"checks":len(ck),"passed":sum(x["ok"] for x in ck),"failed":fail},indent=1)); return 1
    def block(s,tag):
        r=rep["results"][s]; f=r["FIXED"]; g=r["GEN"]
        return {f"H1_gen_accepts_more{tag}":g["d_star"]>f["d_star"],
                f"H2_gen_lower_gap{tag}":f["final"]-g["final"]>=0.05,
                f"H3_gen_still_saturates{tag}":g["d_star"]<100,
                f"H4_gen_improves_on_base{tag}":g["base"]-g["final"]>=0.05,
                f"H5_no_collapse{tag}":f["final"]<=f["base"]+0.02 and g["final"]<=g["base"]+0.02}
    s1,s2=salts; hy={**block(s1,""),**block(s2," (salt 2)")}
    keys=[k for k in hy if not k.endswith(" (salt 2)")]
    hy["H6_replication"]=all(hy[k] and hy[k+" (salt 2)"] for k in keys)
    hm=[k for k in hy if rep["hypotheses"][k]["supported"]!=hy[k]]
    check("every hypothesis recomputes",not hm,hm[:4])
    ok=sum(1 for v in hy.values() if v)
    check("hypothesis count",rep["hypotheses_supported"]==ok and rep["hypotheses_total"]==len(hy))
    primary=all(hy[k] and hy[k+" (salt 2)"] for k in keys)
    check("primary claim",rep["primary_claim_supported"]==primary)
    check("verdict",rep["verdict"]==("GENERATIVE_IMPROVER_EXTENDS_DEPTH" if primary else "NOT_SUPPORTED"))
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
    print(json.dumps({"checks":len(ck),"passed":sum(x["ok"] for x in ck),"failed":fail,"verdict":rep["verdict"],"primary":primary},indent=1))
    return 0 if not fail else 1
if __name__=="__main__": raise SystemExit(main())
