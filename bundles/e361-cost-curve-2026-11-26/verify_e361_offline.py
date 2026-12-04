#!/usr/bin/env python3
"""E361 standalone verifier (stdlib + cryptography)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
PANELS=("p3_m1","p3_m2","p5_m2","p7_m3"); ARMS=("single","majority"); BUDGETS=(20,40,60,100); SALTS=("primary","replication")
EX={"E361_MANIFEST.json","E361_SIGNED_BODY.json","E361_VERIFICATION_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E361_OMEGA_SEAL.json","E361_TAMPER_RESULTS.json"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def count(rows,salt,pn,arm,b):
    rs=[r for r in rows if r["salt"]==salt and r["panel"]==pn and r["arm"]==arm and r["budget"]==b]
    return {"n":len(rs),"verified":sum(1 for r in rs if r["verified"]),"claimed":sum(1 for r in rs if r["claimed"]),
            "mean_queries":round(sum(r["queries"] for r in rs)/len(rs),2) if rs else None,
            "label_errors":sum(r["label_errors"] for r in rs)}
def decide(rows):
    summ={sn:{pn:{str(b):{arm:count(rows,sn,pn,arm,b) for arm in ARMS} for b in BUDGETS} for pn in PANELS} for sn in SALTS}
    pooled={pn:{str(b):{arm:{"n":summ["primary"][pn][str(b)][arm]["n"]+summ["replication"][pn][str(b)][arm]["n"],
                              "verified":summ["primary"][pn][str(b)][arm]["verified"]+summ["replication"][pn][str(b)][arm]["verified"]} for arm in ARMS}
                  for b in BUDGETS} for pn in PANELS}
    p=pooled; q=summ["replication"]
    H={"H1_colony_reaches_high_accuracy_at_40_rows":{"verdict":"SUPPORTED" if p["p5_m2"]["40"]["majority"]["verified"]>=12 else "NOT_SUPPORTED","detail":"3-of-5 with two colluders verifies >=12/16 at a 40-row budget"},
       "H2_2of3_reaches_high_accuracy_at_40_rows":{"verdict":"SUPPORTED" if p["p3_m1"]["40"]["majority"]["verified"]>=10 else "NOT_SUPPORTED","detail":"2-of-3 with one liar verifies >=10/16 at a 40-row budget"},
       "H3_single_stays_blind_at_100_rows":{"verdict":"SUPPORTED" if all(p[pn]["100"]["single"]["verified"]<=4 for pn in PANELS if pn!="p3_m2" or True) else "NOT_SUPPORTED","detail":"the single liar-reading arm verifies <=4/16 at the largest budget in every panel with a liar"},
       "H4_accuracy_is_monotone_in_budget":{"verdict":"SUPPORTED" if (p["p5_m2"]["20"]["majority"]["verified"]<=p["p5_m2"]["40"]["majority"]["verified"]<=p["p5_m2"]["100"]["majority"]["verified"]) else "NOT_SUPPORTED","detail":"3-of-5 with two colluders is monotone in budget (20 -> 40 -> 100)"},
       "H5_broken_panel_stays_blind":{"verdict":"SUPPORTED" if all(p["p3_m2"][str(b)]["majority"]["verified"]<=2 for b in BUDGETS) else "NOT_SUPPORTED","detail":"2-of-3 with two colluders verifies <=2/16 at every budget"},
       "H6_replication":{"verdict":"SUPPORTED" if (q["p5_m2"]["40"]["majority"]["verified"]>=5 and q["p3_m1"]["40"]["majority"]["verified"]>=4 and all(q["p3_m2"][str(b)]["majority"]["verified"]<=2 for b in BUDGETS)) else "NOT_SUPPORTED","detail":"replication repeats H1, H2 and H5 at 8-episode scale"},
       "H7_external_review":{"verdict":"BLOCKED","detail":"external review NOT OBTAINED"}}
    verdict="COST_CURVE_SUPPORTED" if all(H[k]["verdict"]=="SUPPORTED" for k in H if k!="H7_external_review") else "NOT_SUPPORTED"
    return summ,H,verdict
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else "."); checks=[]
    def ck(n,c): checks.append((n,bool(c)))
    man=json.loads((d/"E361_MANIFEST.json").read_text()); pre=json.loads((d/"E361_PREREGISTRATION.json").read_text())
    frz=json.loads((d/"E361_PREREGISTRATION_FREEZE.json").read_text()); rep=json.loads((d/"E361_RUN_REPORT.json").read_text())
    salt=json.loads((d/"E361_SALT_REVEALED.json").read_text()); acc=json.loads((d/"E361_ACCEPTANCE_REGISTRY.json").read_text())
    dev=json.loads((d/"E361_DEVIATIONS.json").read_text())
    ck("schema",man.get("schema")=="cain42.e361.manifest.v1" and rep.get("evolution")=="E361")
    files=sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("files",set(man["files"])=={str(p.relative_to(d)) for p in files})
    ck("hashes",all(sha(p.read_bytes())==man["files"][str(p.relative_to(d))] for p in files))
    ck("merkle",man["merkle_root"]==merkle(files)); ck("merkle file",(d/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body=json.loads((d/"E361_SIGNED_BODY.json").read_text()); pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck("signature",True)
    ck("freeze",sha((d/"E361_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"]==rep["preregistration_sha256"])
    ck("salts",all(sha(bytes.fromhex(v))==pre["salt_commitment_sha256"][k] for k,v in salt["salts"].items()))
    ck("source withheld",not any(q.name in ("run.py","verify.py") for q in d.rglob("*") if q.is_file()))
    rows=rep["sets"]["primary"]["rows"]+rep["sets"]["replication"]["rows"]
    ck("episodes",len(rows)==512)
    summ,H,verdict=decide(rows)
    ck("summary",summ==rep["summaries"]); ck("verdict",verdict==rep["verdict"])
    ck("hypotheses",all(H[k]["verdict"]==rep["hypotheses"][k]["verdict"] for k in H))
    ch=[json.loads(l) for l in (d/"checkpoints/claim_chain.jsonl").read_text().splitlines()]
    prev="0"*64; rec=[]
    for r in rows:
        hh=sha((prev+sha(json.dumps(r,sort_keys=True,separators=(",",":")))).encode()); rec.append(hh); prev=hh
    ck("chain",[x["hash"] for x in ch]==rec and [x["prev"] for x in ch]==(["0"*64]+rec[:-1]) and ch[-1]["hash"]==rep["checkpoint"]["head"])
    cp=json.loads((d/"checkpoints/claim_chain.json").read_text()); ck("chain file",cp["count"]==len(ch) and cp["head"]==rec[-1])
    ck("report verdict",f"**Preregistered verdict: {rep['verdict']}.**" in (d/"E361_FINAL_REPORT.md").read_text())
    ck("public summary",rep["verdict"] in (d/"E361_PUBLIC_SUMMARY.md").read_text())
    ck("acceptance",acc["verdict"]==rep["verdict"]); ck("deviations",isinstance(dev.get("deviations"),list))
    ck("resources",rep["resources"]["model_calls"]==0)
    ck("finding",rep["finding"]["episodes"]==len(rows) and "cost curve" in rep["finding"]["law"])
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
