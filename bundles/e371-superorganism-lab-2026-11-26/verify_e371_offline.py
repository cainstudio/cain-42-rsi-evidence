#!/usr/bin/env python3
"""E371 standalone verifier (stdlib + cryptography)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX={"E371_MANIFEST.json","E371_SIGNED_BODY.json","E371_VERIFICATION_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E371_OMEGA_SEAL.json","E371_TAMPER_RESULTS.json"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def decide(rep):
    rows=rep["assets"]; f=rep["finding"]
    H={"H1_assets_present":{"verdict":"SUPPORTED" if all(r["exists"] for r in rows) else "NOT_SUPPORTED","detail":"the lab page, its script, the snapshot and the sealed manifest exist"},
       "H2_webcrypto_verifies":{"verdict":"SUPPORTED" if f["webcrypto_ok"] else "NOT_SUPPORTED","detail":"Node WebCrypto verifies the E370 signature and the run-report hash"},
       "H3_page_binds_the_sealed_bundle":{"verdict":"SUPPORTED" if f["refs_bundle"] else "NOT_SUPPORTED","detail":"the page fetches the signed manifest and report from the sealed bundle"},
       "H4_values_match_the_snapshot":{"verdict":"SUPPORTED" if f["values_match"] else "NOT_SUPPORTED","detail":"the page's 22/24, 2/24, 0/24 match the sealed E370 snapshot"},
       "H5_external_review":{"verdict":"BLOCKED","detail":"external review NOT OBTAINED"}}
    ok=all(H[k]["verdict"]=="SUPPORTED" for k in ("H1_assets_present","H2_webcrypto_verifies","H3_page_binds_the_sealed_bundle","H4_values_match_the_snapshot"))
    return H,("LAB_VERIFIED" if ok else "NOT_SUPPORTED")
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else "."); checks=[]
    def ck(n,c): checks.append((n,bool(c)))
    man=json.loads((d/"E371_MANIFEST.json").read_text()); pre=json.loads((d/"E371_PREREGISTRATION.json").read_text())
    frz=json.loads((d/"E371_PREREGISTRATION_FREEZE.json").read_text()); rep=json.loads((d/"E371_RUN_REPORT.json").read_text())
    acc=json.loads((d/"E371_ACCEPTANCE_REGISTRY.json").read_text()); dev=json.loads((d/"E371_DEVIATIONS.json").read_text())
    ck("schema",man.get("schema")=="cain42.e371.manifest.v1" and rep.get("evolution")=="E371")
    files=sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("files",set(man["files"])=={str(p.relative_to(d)) for p in files})
    ck("hashes",all(sha(p.read_bytes())==man["files"][str(p.relative_to(d))] for p in files))
    ck("merkle",man["merkle_root"]==merkle(files)); ck("merkle file",(d/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body=json.loads((d/"E371_SIGNED_BODY.json").read_text()); pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck("signature",True)
    ck("freeze",sha((d/"E371_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"]==rep["preregistration_sha256"])
    ck("assets",len(rep["assets"])==4 and all((d/"assets"/Path(r["asset"]).name).exists() for r in rep["assets"]))
    ck("node verifier",(d/"verify_lab.mjs").exists())
    ck("source withheld", not any(q.name in ("run.py","verify.py") for q in d.rglob("*") if q.is_file()))
    H,verdict=decide(rep); ck("verdict",verdict==rep["verdict"] and all(H[k]["verdict"]==rep["hypotheses"][k]["verdict"] for k in H))
    ck("report verdict",f"**Verdict: {rep['verdict']}.**" in (d/"E371_FINAL_REPORT.md").read_text())
    ck("public summary",rep["verdict"] in (d/"E371_PUBLIC_SUMMARY.md").read_text())
    ck("acceptance",acc["verdict"]==rep["verdict"]); ck("deviations",isinstance(dev.get("deviations"),list))
    ck("resources",rep["resources"]["model_calls"]==0)
    ch=[json.loads(l) for l in (d/"checkpoints/claim_chain.jsonl").read_text().splitlines()]
    prev="0"*64; rec=[]
    for r in rep["assets"]:
        hh=sha((prev+sha(json.dumps(r,sort_keys=True,separators=(",",":")))).encode()); rec.append(hh); prev=hh
    ck("chain",[x["hash"] for x in ch]==rec and [x["prev"] for x in ch]==(["0"*64]+rec[:-1]) and ch[-1]["hash"]==rep["checkpoint"]["head"])
    cp=json.loads((d/"checkpoints/claim_chain.json").read_text()); ck("chain file",cp["count"]==len(ch) and cp["head"]==rec[-1])
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
