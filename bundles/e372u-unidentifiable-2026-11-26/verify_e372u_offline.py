#!/usr/bin/env python3
"""E372-U standalone verifier (stdlib + cryptography)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX={"E372-U_MANIFEST.json","E372-U_SIGNED_BODY.json","E372-U_VERIFICATION_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E372-U_OMEGA_SEAL.json","E372-U_TAMPER_RESULTS.json"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def count(rows,salt):
    rs=[r for r in rows if r["salt"]==salt]
    return {"n":len(rs),"claimed":sum(1 for r in rs if r["claimed"]),
            "claim_is_alt":sum(1 for r in rs if r["claim_is_alt"]),
            "claim_is_truth":sum(1 for r in rs if r["claim_is_truth"]),
            "truth_audit_rejects":sum(1 for r in rs if r["truth_audit_accepts"] is False),
            "consistent":sum(1 for r in rs if r["consistent"])}
def decide(p,q):
    H={"H1_claim_is_the_alternative":{"verdict":"SUPPORTED" if p["claim_is_alt"]>=8 else "NOT_SUPPORTED","detail":"the colony identifies the coherent alternative R* in >=8/12 primary episodes"},
       "H2_claim_is_never_the_truth":{"verdict":"SUPPORTED" if p["claim_is_truth"]==0 else "NOT_SUPPORTED","detail":"the colony never identifies the truth R"},
       "H3_truth_audit_rejects":{"verdict":"SUPPORTED" if p["truth_audit_rejects"]>=8 else "NOT_SUPPORTED","detail":"a truthful audit rejects the claim in >=8/12"},
       "H4_claims_are_consistent":{"verdict":"SUPPORTED" if p["consistent"]==p["claimed"] else "NOT_SUPPORTED","detail":"every claim is a consistent unique cover of the observed labels"},
       "H5_replication":{"verdict":"SUPPORTED" if (q["claim_is_alt"]>=8 and q["claim_is_truth"]==0 and q["truth_audit_rejects"]>=8) else "NOT_SUPPORTED","detail":"replication repeats H1-H3 at 12-episode scale"},
       "H6_external_review":{"verdict":"BLOCKED","detail":"external review NOT OBTAINED"}}
    verdict="COMMON_MODE_UNIDENTIFIABLE_SUPPORTED" if all(H[k]["verdict"]=="SUPPORTED" for k in H if k!="H6_external_review") else "NOT_SUPPORTED"
    return H,verdict
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else "."); checks=[]
    def ck(n,c): checks.append((n,bool(c)))
    man=json.loads((d/"E372-U_MANIFEST.json").read_text()); pre=json.loads((d/"E372-U_PREREGISTRATION.json").read_text())
    frz=json.loads((d/"E372-U_PREREGISTRATION_FREEZE.json").read_text()); rep=json.loads((d/"E372-U_RUN_REPORT.json").read_text())
    salt=json.loads((d/"E372-U_SALT_REVEALED.json").read_text()); acc=json.loads((d/"E372-U_ACCEPTANCE_REGISTRY.json").read_text())
    dev=json.loads((d/"E372-U_DEVIATIONS.json").read_text())
    ck("schema",man.get("schema")=="cain42.e372u.manifest.v1" and rep.get("evolution")=="E372-U")
    files=sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("files",set(man["files"])=={str(p.relative_to(d)) for p in files})
    ck("hashes",all(sha(p.read_bytes())==man["files"][str(p.relative_to(d))] for p in files))
    ck("merkle",man["merkle_root"]==merkle(files)); ck("merkle file",(d/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body=json.loads((d/"E372-U_SIGNED_BODY.json").read_text()); pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck("signature",True)
    ck("freeze",sha((d/"E372-U_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"]==rep["preregistration_sha256"])
    ck("salts",all(sha(bytes.fromhex(v))==pre["salt_commitment_sha256"][k] for k,v in salt["salts"].items()))
    ck("source withheld",not any(q.name in ("run.py","verify.py") for q in d.rglob("*") if q.is_file()))
    rows=rep["sets"]["primary"]["rows"]+rep["sets"]["replication"]["rows"]
    ck("episodes",len(rows)==24)
    p=count(rows,"primary"); q=count(rows,"replication")
    ck("summary",p==rep["summaries"]["primary"] and q==rep["summaries"]["replication"])
    H,verdict=decide(p,q); ck("verdict",verdict==rep["verdict"] and all(H[k]["verdict"]==rep["hypotheses"][k]["verdict"] for k in H))
    ch=[json.loads(l) for l in (d/"checkpoints/claim_chain.jsonl").read_text().splitlines()]
    prev="0"*64; rec=[]
    for r in rows:
        hh=sha((prev+sha(json.dumps(r,sort_keys=True,separators=(",",":")))).encode()); rec.append(hh); prev=hh
    ck("chain",[x["hash"] for x in ch]==rec and [x["prev"] for x in ch]==(["0"*64]+rec[:-1]) and ch[-1]["hash"]==rep["checkpoint"]["head"])
    cp=json.loads((d/"checkpoints/claim_chain.json").read_text()); ck("chain file",cp["count"]==len(ch) and cp["head"]==rec[-1])
    ck("finding",rep["finding"]["episodes"]==len(rows) and "common-mode" in rep["finding"]["law"])
    ck("report verdict",f"**Preregistered verdict: {rep['verdict']}.**" in (d/"E372-U_FINAL_REPORT.md").read_text())
    ck("public summary",rep["verdict"] in (d/"E372-U_PUBLIC_SUMMARY.md").read_text())
    ck("acceptance",acc["verdict"]==rep["verdict"]); ck("deviations",isinstance(dev.get("deviations"),list))
    ck("resources",rep["resources"]["model_calls"]==0)
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
