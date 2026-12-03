#!/usr/bin/env python3
"""RSI-DEPTH standalone verifier (record-level; imports no CAIN code)."""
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
        ck.append({"check":n,"ok":bool(ok),"detail":str(d)[:200]});  fail.append(n) if not ok else None
    rep=json.loads((root/"DEPTH_RUN_REPORT.json").read_text()); rd=json.loads((root/"DEPTH_ROWS.json").read_text())
    pre=json.loads((root/"DEPTH_PREREGISTRATION.json").read_text()); frz=json.loads((root/"DEPTH_ENGINE_FREEZE.json").read_text())
    rev=json.loads((root/"SALTS.revealed.json").read_text()); man=json.loads((root/"MANIFEST.json").read_text())
    body={k:v for k,v in pre.items() if k!="prereg_sha256"}
    check("prereg hash",sha(canon(body))==pre["prereg_sha256"])
    check("freeze binds prereg",frz["prereg_sha256"]==pre["prereg_sha256"]==rep["prereg_sha256"])
    check("engine freeze",frz["files"]==pre["engine_files"])
    salts=rev["salts"]
    check("salt commitment",sha(json.dumps(salts).encode())==pre["salt_commitment"])
    check("salts used",rd["design"]["salts"]==salts==rep["design"]["salts"])
    check("sealed",rep.get("sealed") is True and rd.get("sealed") is True and not rep.get("pilot"))
    check("levels 100",rep["design"]["levels"]==100)
    if fail:
        print(json.dumps({"checks":len(ck),"passed":sum(x["ok"] for x in ck),"failed":fail},indent=1)); return 1
    def block(s,tag):
        r=rep["results"][s]; curve=r["curve"]; d=r["d_star"]
        after=[c["sealed"] for c in curve if c["level"]>d]
        before=[c["sealed"] for c in curve if c["level"]<=d]
        return {
          f"H1_depth_does_something{tag}":bool(r["accepted"]) and r["accepted"][0]["level"]<=5,
          f"H2_improvement_is_monotone{tag}":all(curve[i+1]["sealed"]<=curve[i]["sealed"]+0.01 for i in range(len(curve)-1)),
          f"H3_plateau_before_100{tag}":d<100 and (not after or max((before[-1] if before else curve[0]["sealed"])-x for x in after)<0.01),
          f"H4_tower_improves_on_base{tag}":r["base"]-r["final"]>=0.05,
          f"H5_depth_does_not_beat_flat{tag}":r["final"]>=r["flat"]-0.02,
          f"H6_no_collapse{tag}":r["final"]<=r["base"]+0.02 and all(curve[i+1]["dev"]<=curve[i]["dev"]+1e-12 for i in range(len(curve)-1)),
        }
    s1,s2=salts; hy={**block(s1,""),**block(s2," (salt 2)")}
    keys=[k for k in hy if not k.endswith(" (salt 2)")]
    hy["H7_replication"]=all(hy[k] and hy[k+" (salt 2)"] for k in keys)
    hm=[k for k in hy if rep["hypotheses"][k]["supported"]!=hy[k]]
    check("every hypothesis recomputes",not hm,hm[:4])
    ok=sum(1 for v in hy.values() if v)
    check("hypothesis count",rep["hypotheses_supported"]==ok and rep["hypotheses_total"]==len(hy))
    primary=all(hy[k] and hy[k+" (salt 2)"] for k in keys)
    check("primary claim",rep["primary_claim_supported"]==primary)
    check("verdict",rep["verdict"]==("DEPTH_SATURATION_MEASURED" if primary else "NOT_SUPPORTED"))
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
