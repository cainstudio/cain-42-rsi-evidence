#!/usr/bin/env python3
"""BAR-1 standalone verifier (record level; imports no CAIN code)."""
import hashlib, json, math, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
P=("0.05","0.1","0.2"); STATUS="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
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
    def ck_(n,ok,d=""):
        ck.append(n)
        if not ok: fail.append(n)
    rd=json.loads((root/"BAR1_ROWS.json").read_text()); rep=json.loads((root/"BAR1_RUN_REPORT.json").read_text())
    pre=json.loads((root/"BAR1_PREREGISTRATION.json").read_text()); frz=json.loads((root/"BAR1_ENGINE_FREEZE.json").read_text())
    rev=json.loads((root/"SALTS.revealed.json").read_text()); man=json.loads((root/"MANIFEST.json").read_text())
    body={k:v for k,v in pre.items() if k!="prereg_sha256"}
    ck_("prereg",sha(canon(body))==pre["prereg_sha256"])
    ck_("freeze",frz["prereg_sha256"]==pre["prereg_sha256"] and frz["files"]==rep["engine_sha256"]==rd["engine_sha256"]==pre["engine_files"])
    ck_("bind",rep["prereg_sha256"]==pre["prereg_sha256"]==rd["prereg_sha256"] and rep.get("sealed") and not rep.get("pilot"))
    salts=rev["salts"]
    ck_("salts",salts==rep["design"]["salts"]==rd["design"]["salts"] and sha(json.dumps(salts).encode())==pre["salt_commitment"])
    rows=rd["rows"]; regs=list(rd["design"]["regimes"]); worlds=rd["design"]["worlds_per_cell"]
    cells={}
    for s in salts:
        for rg in regs:
            for b in P:
                rs=[r for r in rows if r["salt"]==s and r["regime"]==rg and float(r["bar"])==float(b)]; n=len(rs)
                cells[f"{s}|{rg}|{b}"]={"n":n,"material":sum(r["material_found"] for r in rs)/n,
                    "weak":sum(r["weak_promoted"] for r in rs)/n,"null":sum(r["null_promoted"] for r in rs)/n,
                    "budget":sum(r["budget_used"] for r in rs)/n}
    ck_("worlds",all(c["n"]==worlds for c in cells.values()))
    ck_("cells",not [k for k,v in cells.items() if k not in rep["cells"] or any(abs(v[f]-rep["cells"][k][f])>1e-9 for f in v)])
    sp=regs
    def av(b,s,k): return sum(cells[f"{s}|{r}|{b}"][k] for r in sp)/len(sp)
    def hy(s):
        return {"H1_an_over_declared_bar_destroys_material":av("0.2",s,"material")<=0.10 and av("0.2",s,"material")<=av("0.1",s,"material")-1.0,
          "H2_an_under_declared_bar_barely_admits_weak":av("0.05",s,"weak")<=0.25 and av("0.05",s,"material")>=av("0.1",s,"material")-0.05,
          "H3_the_declared_bar_is_safe_at_010":av("0.1",s,"weak")<=0.10 and av("0.1",s,"null")<=0.05,
          "H4_material_rises_monotonically_as_the_bar_falls":av("0.05",s,"material")>=av("0.1",s,"material")>=av("0.2",s,"material")
              and len({round(av(b,s,"material"),6) for b in P})>=2}
    h1=hy(salts[0]); h2=hy(salts[1]); h1["H5_replication"]=all(h2.values())
    for k,v in h1.items(): ck_(k,rep["hypotheses"][k]["supported"]==v,v)
    ok=sum(1 for v in h1.values() if v)
    verdict="SESOI_ASYMMETRY_MAPPED" if ok==len(h1) else "PARTIAL" if h1["H1_an_over_declared_bar_destroys_material"] and h1["H2_an_under_declared_bar_barely_admits_weak"] else "NOT_SUPPORTED"
    ck_("verdict",rep["verdict"]==verdict,verdict)
    g=rep["governance"]; total=len(salts)*len(regs)*len(P)+1
    ck_("gov",g["chain_ok"] and g["entries"]==total and g["duplicate_refused"] and g["no_authority"] and g["tamper_detected"])
    ck_("status",rep["status"]==STATUS==pre["status"] and rep.get("model_calls")==0 and man.get("model_calls")==0)
    ck_("review",rep.get("external_review")=="NOT_OBTAINED" and man.get("external_review")=="NOT_OBTAINED")
    files=sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name not in
                 ("MANIFEST.json","MERKLE_ROOT.txt","VERIFICATION_RESULTS.json","TAMPER_RESULTS.json"))
    mb={k:man[k] for k in ("schema","study","status","name","created_at","verifier","pubkey_ed25519","files","merkle_root","engine_withheld","external_review","model_calls")}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),canon(mb)); ck_("sig",True)
    except Exception: ck_("sig",False)
    ck_("hashes",all(man["files"].get(str(p.relative_to(root)))==sha(p.read_bytes()) for p in files) and sorted(man["files"])==sorted(str(p.relative_to(root)) for p in files))
    ck_("merkle",man["merkle_root"]==merkle(files))
    ck_("withheld",man.get("engine_withheld") is True and not any(p.suffix==".py" and "verify" not in p.name for p in files))
    print(json.dumps({"checks":len(ck),"passed":len(ck)-len(fail),"failed":fail,"verdict":rep["verdict"]},indent=1))
    return 0 if not fail else 1
if __name__=="__main__": raise SystemExit(main())
