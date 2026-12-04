#!/usr/bin/env python3
"""E363 standalone verifier (stdlib + cryptography)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
COLONIES=("p5_honest","p5_m2"); AUDITS=("truth","a1","a2_indep","a2_shared","single"); SALTS=("primary","replication")
EX={"E363_MANIFEST.json","E363_SIGNED_BODY.json","E363_VERIFICATION_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E363_OMEGA_SEAL.json","E363_TAMPER_RESULTS.json"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def count(rows,salt,cn,an):
    rs=[r for r in rows if r["salt"]==salt and r["colony"]==cn and r["audit"]==an]
    return {"n":len(rs),"correct":sum(1 for r in rs if r["correct"]),"accepted_correct":sum(1 for r in rs if r["accepted_correct"]),
            "false_accept":sum(1 for r in rs if r["false_accept"]),
            "mean_queries":round(sum(r["queries"] for r in rs)/len(rs),2) if rs else None}
def decide(rows):
    summ={sn:{cn:{an:count(rows,sn,cn,an) for an in AUDITS} for cn in COLONIES} for sn in SALTS}
    pooled={cn:{an:{"n":summ["primary"][cn][an]["n"]+summ["replication"][cn][an]["n"],
                    "accepted_correct":summ["primary"][cn][an]["accepted_correct"]+summ["replication"][cn][an]["accepted_correct"],
                    "false_accept":summ["primary"][cn][an]["false_accept"]+summ["replication"][cn][an]["false_accept"]} for an in AUDITS} for cn in COLONIES}
    p=pooled; q=summ["replication"]
    H={"H1_truthful_audit_accepts_the_honest_colony":{"verdict":"SUPPORTED" if p["p5_honest"]["truth"]["accepted_correct"]>=20 else "NOT_SUPPORTED","detail":"a truthful audit accepts the honest colony >=20/24"},
       "H2_truthful_audit_accepts_the_working_colony":{"verdict":"SUPPORTED" if p["p5_m2"]["truth"]["accepted_correct"]>=16 else "NOT_SUPPORTED","detail":"a truthful audit accepts the 3-of-5 colony with two colluders >=16/24"},
       "H3_one_independent_liar_in_the_audit_is_outvoted":{"verdict":"SUPPORTED" if p["p5_m2"]["a1"]["accepted_correct"]>=16 else "NOT_SUPPORTED","detail":"a 3-oracle audit with one independent liar still accepts >=16/24"},
       "H4_two_colluders_break_the_audit":{"verdict":"SUPPORTED" if (p["p5_m2"]["a2_indep"]["accepted_correct"]<=12 and p["p5_m2"]["a2_indep"]["false_accept"]>=2) else "NOT_SUPPORTED","detail":"a 3-oracle audit with two colluders accepts <=12/24 and produces >=2 false accepts"},
       "H5_single_liar_audit_fails":{"verdict":"SUPPORTED" if p["p5_m2"]["single"]["accepted_correct"]<=8 else "NOT_SUPPORTED","detail":"a one-liar audit accepts <=8/24"},
       "H6_replication":{"verdict":"SUPPORTED" if (q["p5_honest"]["truth"]["accepted_correct"]>=10 and q["p5_m2"]["truth"]["accepted_correct"]>=7 and q["p5_m2"]["a1"]["accepted_correct"]>=7 and q["p5_m2"]["a2_indep"]["accepted_correct"]<=6 and q["p5_m2"]["single"]["accepted_correct"]<=4) else "NOT_SUPPORTED","detail":"replication repeats H1-H5 at 12-episode scale"},
       "H7_external_review":{"verdict":"BLOCKED","detail":"external review NOT OBTAINED"}}
    verdict="AUDIT_QUORUM_SCOPE_SUPPORTED" if all(H[k]["verdict"]=="SUPPORTED" for k in H if k!="H7_external_review") else "NOT_SUPPORTED"
    return summ,H,verdict
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else "."); checks=[]
    def ck(n,c): checks.append((n,bool(c)))
    man=json.loads((d/"E363_MANIFEST.json").read_text()); pre=json.loads((d/"E363_PREREGISTRATION.json").read_text())
    frz=json.loads((d/"E363_PREREGISTRATION_FREEZE.json").read_text()); rep=json.loads((d/"E363_RUN_REPORT.json").read_text())
    salt=json.loads((d/"E363_SALT_REVEALED.json").read_text()); acc=json.loads((d/"E363_ACCEPTANCE_REGISTRY.json").read_text())
    dev=json.loads((d/"E363_DEVIATIONS.json").read_text())
    ck("schema",man.get("schema")=="cain42.e363.manifest.v1" and rep.get("evolution")=="E363")
    files=sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("files",set(man["files"])=={str(p.relative_to(d)) for p in files})
    ck("hashes",all(sha(p.read_bytes())==man["files"][str(p.relative_to(d))] for p in files))
    ck("merkle",man["merkle_root"]==merkle(files)); ck("merkle file",(d/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body=json.loads((d/"E363_SIGNED_BODY.json").read_text()); pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck("signature",True)
    ck("freeze",sha((d/"E363_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"]==rep["preregistration_sha256"])
    ck("salts",all(sha(bytes.fromhex(v))==pre["salt_commitment_sha256"][k] for k,v in salt["salts"].items()))
    ck("source withheld",not any(q.name in ("run.py","verify.py") for q in d.rglob("*") if q.is_file()))
    rows=rep["sets"]["primary"]["rows"]+rep["sets"]["replication"]["rows"]
    ck("episodes",len(rows)==240)
    summ,H,verdict=decide(rows); ck("summary",summ==rep["summaries"]); ck("verdict",verdict==rep["verdict"])
    ck("hypotheses",all(H[k]["verdict"]==rep["hypotheses"][k]["verdict"] for k in H))
    ch=[json.loads(l) for l in (d/"checkpoints/claim_chain.jsonl").read_text().splitlines()]
    prev="0"*64; rec=[]
    for r in rows:
        hh=sha((prev+sha(json.dumps(r,sort_keys=True,separators=(",",":")))).encode()); rec.append(hh); prev=hh
    ck("chain",[x["hash"] for x in ch]==rec and [x["prev"] for x in ch]==(["0"*64]+rec[:-1]) and ch[-1]["hash"]==rep["checkpoint"]["head"])
    cp=json.loads((d/"checkpoints/claim_chain.json").read_text()); ck("chain file",cp["count"]==len(ch) and cp["head"]==rec[-1])
    ck("report verdict",f"**Preregistered verdict: {rep['verdict']}.**" in (d/"E363_FINAL_REPORT.md").read_text())
    ck("public summary",rep["verdict"] in (d/"E363_PUBLIC_SUMMARY.md").read_text())
    ck("acceptance",acc["verdict"]==rep["verdict"]); ck("deviations",isinstance(dev.get("deviations"),list))
    ck("resources",rep["resources"]["model_calls"]==0)
    ck("finding",rep["finding"]["episodes"]==len(rows) and "audit" in rep["finding"]["law"])
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
