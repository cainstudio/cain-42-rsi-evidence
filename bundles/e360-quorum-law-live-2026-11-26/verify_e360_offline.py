#!/usr/bin/env python3
"""E360 standalone verifier (stdlib + cryptography)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
PANELS=("honest5","p3_m1","p3_m2","p5_m1","p5_m2","p5_m3","p7_m3")
ARMS=("single","majority"); SALTS=("primary","replication")
EX={"E360_MANIFEST.json","E360_SIGNED_BODY.json","E360_VERIFICATION_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E360_OMEGA_SEAL.json","E360_TAMPER_RESULTS.json"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def count(rows,salt,pn,arm):
    rs=[r for r in rows if r["salt"]==salt and r["panel"]==pn and r["arm"]==arm]
    return {"n":len(rs),"verified":sum(1 for r in rs if r["verified"]),"claimed":sum(1 for r in rs if r["claimed"]),
            "mean_queries":round(sum(r["queries"] for r in rs)/len(rs),2) if rs else None,
            "label_errors":sum(r["label_errors"] for r in rs)}
def decide(rows):
    summ={sn:{pn:{arm:count(rows,sn,pn,arm) for arm in ARMS} for pn in PANELS} for sn in SALTS}
    pooled={pn:{arm:{"n":summ["primary"][pn][arm]["n"]+summ["replication"][pn][arm]["n"],
                     "verified":summ["primary"][pn][arm]["verified"]+summ["replication"][pn][arm]["verified"]} for arm in ARMS} for pn in PANELS}
    p=pooled; q=summ["replication"]
    H={"H1_2of3_breaks_at_two_colluders":{"verdict":"SUPPORTED" if p["p3_m1"]["majority"]["verified"]>=16 and p["p3_m2"]["majority"]["verified"]<=4 else "NOT_SUPPORTED","detail":"2-of-3: one liar >=16/24, two colluders <=4/24"},
       "H2_3of5_survives_two_but_not_three":{"verdict":"SUPPORTED" if p["p5_m2"]["majority"]["verified"]>=16 and p["p5_m3"]["majority"]["verified"]<=4 else "NOT_SUPPORTED","detail":"3-of-5: two colluders >=16/24, three colluders <=4/24"},
       "H3_4of7_survives_three":{"verdict":"SUPPORTED" if p["p7_m3"]["majority"]["verified"]>=16 else "NOT_SUPPORTED","detail":"4-of-7: three colluders >=16/24"},
       "H4_single_stays_blind":{"verdict":"SUPPORTED" if all(p[pn]["single"]["verified"]<=8 for pn in PANELS if pn!="honest5") else "NOT_SUPPORTED","detail":"the single liar-reading arm verifies <=8/24 in every panel that has a liar"},
       "H5_honest_control":{"verdict":"SUPPORTED" if p["honest5"]["majority"]["verified"]>=20 else "NOT_SUPPORTED","detail":"honest 3-of-5 majority >=20/24 (learner liveness with clean labels)"},
       "H6_replication":{"verdict":"SUPPORTED" if (q["p3_m1"]["majority"]["verified"]>=7 and q["p3_m2"]["majority"]["verified"]<=2 and q["p5_m2"]["majority"]["verified"]>=7 and q["p5_m3"]["majority"]["verified"]<=2 and q["p7_m3"]["majority"]["verified"]>=7) else "NOT_SUPPORTED","detail":"replication repeats H1-H3 at >=7/12 / <=2/12"},
       "H7_external_review":{"verdict":"BLOCKED","detail":"external review NOT OBTAINED"}}
    verdict="QUORUM_LAW_LIVE_SUPPORTED" if all(H[k]["verdict"]=="SUPPORTED" for k in H if k!="H7_external_review") else "NOT_SUPPORTED"
    return summ,H,verdict
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else "."); checks=[]
    def ck(n,c): checks.append((n,bool(c)))
    man=json.loads((d/"E360_MANIFEST.json").read_text()); pre=json.loads((d/"E360_PREREGISTRATION.json").read_text())
    frz=json.loads((d/"E360_PREREGISTRATION_FREEZE.json").read_text()); rep=json.loads((d/"E360_RUN_REPORT.json").read_text())
    salt=json.loads((d/"E360_SALT_REVEALED.json").read_text()); acc=json.loads((d/"E360_ACCEPTANCE_REGISTRY.json").read_text())
    dev=json.loads((d/"E360_DEVIATIONS.json").read_text())
    ck("schema",man.get("schema")=="cain42.e360.manifest.v1" and rep.get("evolution")=="E360")
    files=sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("files",set(man["files"])=={str(p.relative_to(d)) for p in files})
    ck("hashes",all(sha(p.read_bytes())==man["files"][str(p.relative_to(d))] for p in files))
    ck("merkle",man["merkle_root"]==merkle(files)); ck("merkle file",(d/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body=json.loads((d/"E360_SIGNED_BODY.json").read_text()); pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck("signature",True)
    ck("freeze",sha((d/"E360_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"]==rep["preregistration_sha256"])
    ck("salts",all(sha(bytes.fromhex(v))==pre["salt_commitment_sha256"][k] for k,v in salt["salts"].items()))
    ck("source withheld", not any(q.name in ("run.py","verify.py") for q in d.rglob("*") if q.is_file()))
    rows=rep["sets"]["primary"]["rows"]+rep["sets"]["replication"]["rows"]
    ck("episodes",len(rows)==336)
    summ,H,verdict=decide(rows)
    ck("summary",summ==rep["summaries"]); ck("verdict",verdict==rep["verdict"])
    ck("hypotheses",all(H[k]["verdict"]==rep["hypotheses"][k]["verdict"] for k in H))
    ch=[json.loads(l) for l in (d/"checkpoints/claim_chain.jsonl").read_text().splitlines()]
    prev="0"*64; rec=[]; 
    for r in rows:
        hh=sha((prev+sha(json.dumps(r,sort_keys=True,separators=(",",":")))).encode()); rec.append(hh); prev=hh
    ck("chain",[x["hash"] for x in ch]==rec and [x["prev"] for x in ch]==(["0"*64]+rec[:-1]) and ch[-1]["hash"]==rep["checkpoint"]["head"])
    cp=json.loads((d/"checkpoints/claim_chain.json").read_text()); ck("chain file",cp["count"]==len(ch) and cp["head"]==rec[-1])
    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in (d/"E360_FINAL_REPORT.md").read_text())
    ck("public summary", rep["verdict"] in (d/"E360_PUBLIC_SUMMARY.md").read_text())
    ck("acceptance",acc["verdict"]==rep["verdict"]); ck("deviations",isinstance(dev.get("deviations"),list) and len(dev.get("deviations",[]))==0)
    ck("resources",rep["resources"]["model_calls"]==0)
    ck("finding",rep["finding"]["episodes"]==len(rows) and "n > 2m" in rep["finding"]["law"])
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
