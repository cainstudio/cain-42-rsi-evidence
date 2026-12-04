#!/usr/bin/env python3
"""E360-R standalone offline verifier (stdlib + cryptography; no CAIN imports)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX={"E360R_MANIFEST.json","E360R_SIGNED_BODY.json","E360R_VERIFICATION_RESULTS.json","E360R_TAMPER_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E360R_OMEGA_SEAL.json"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(paths):
    l=sorted(sha(p.read_bytes()) for p in paths)
    if not l: return sha(b"")
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0]
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve(); rep=json.loads((d/"E360R_RUN_REPORT.json").read_text()); pre=json.loads((d/"E360R_PREREGISTRATION.json").read_text()); frz=json.loads((d/"E360R_PREREGISTRATION_FREEZE.json").read_text()); ext=json.loads((d/"E360R_EXTERNAL_REVIEW_STATUS.json").read_text()); dev=json.loads((d/"E360R_DEVIATIONS.json").read_text()); man=json.loads((d/"E360R_MANIFEST.json").read_text())
    checks=[]
    def ck(n,ok): checks.append((n,bool(ok)))
    ck("schema",rep["schema"]=="cain42.e360r.run_report.v1"); ck("evolution",rep["evolution"]=="E360-R"); ck("status",rep["status"]==S); ck("prereg",sha((d/"E360R_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"])
    R=rep["results"]
    ck("baseline accepted",R["baseline"].get("ok") is True)
    ck("old admin refused",R["old_admin"].get("reason")=="POLICY_ADMIN_ROTATED")
    ck("new admin accepted",R["new_admin"].get("ok") is True)
    ck("one sig refused",str(R["one_sig"].get("reason","")).startswith("POLICY_ROTATION_INVALID"))
    ck("wrong signer refused",str(R["wrong_signer"].get("reason","")).startswith("POLICY_ROTATION_INVALID"))
    ck("broken refused",str(R["broken"].get("reason","")).startswith("POLICY_ROTATION_INVALID"))
    ck("replay refused",R["replay"].get("reason")=="POLICY_ROTATION_INVALID BROKEN_CHAIN")
    prev=""; ok=True
    for row in rep["ledger"]:
        base="|".join([prev,row["statement_hash"],row["principal"],repr(float(row["revocation_epoch"])),repr(float(row["not_after"])),json.dumps(json.loads(row["approvers"])),row["reason"],row["ticket"]])
        payload=("v2|"+base+"|"+row["policy_hash"]) if row["policy_hash"] else base
        ok &= (sha(payload.encode())==row["entry_hash"] and row["prev_hash"]==prev); prev=row["entry_hash"]
    ck("ledger chain",ok and len(rep["ledger"])==2 and all(row["policy_hash"] for row in rep["ledger"]))
    rec={"H1_baseline_accepted":R["baseline"].get("ok") is True,"H2_old_admin_refused":R["old_admin"].get("reason")=="POLICY_ADMIN_ROTATED","H3_new_admin_accepted":R["new_admin"].get("ok") is True,"H4_bad_rotations_refused":all(str(R[k].get("reason","")).startswith("POLICY_ROTATION_INVALID") for k in ("one_sig","wrong_signer","broken")),"H5_replay_refused":R["replay"].get("reason")=="POLICY_ROTATION_INVALID BROKEN_CHAIN"}
    H=rep["hypotheses"]; ck("hypotheses recomputed",all(H[k]["verdict"]==("SUPPORTED" if v else "NOT_SUPPORTED") for k,v in rec.items()))
    ck("verdict",rep["verdict"]=="POLICY_ADMIN_ROTATED" and all(H[k]["verdict"]=="SUPPORTED" for k in H if not k.startswith("H6")))
    ck("external",H["H6_external_review"]["verdict"]=="BLOCKED" and ext["status"]=="NOT_OBTAINED"); ck("deviations",isinstance(dev.get("deviations"),list)); ck("model calls",rep["resources"]["model_calls"]==0 and rep["resources"]["api_spend_usd"]==0.0); ck("limits",len(rep["limits"])>=6)
    ck("headline",man["headline"].get("old_reason")==R["old_admin"].get("reason") and man["headline"]["verdict"]==rep["verdict"])
    files=sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts and not p.name.endswith(("-wal","-shm")))
    ck("manifest files",man["files"]=={str(p.relative_to(d)):sha(p.read_bytes()) for p in files}); ck("merkle",man["merkle_root"]==merkle(files))
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pk=serialization.load_pem_public_key((d/"E360R_PUBKEY.pem").read_bytes()) if (d/"E360R_PUBKEY.pem").exists() else Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
        pk.verify(bytes.fromhex(man["signature"]),canon({k:v for k,v in man.items() if k!="signature"})); ck("manifest signature",True)
    except Exception as e: ck(f"manifest signature ({type(e).__name__})",False)
    ck("status in summary",S in (d/"E360R_PUBLIC_SUMMARY.md").read_text())
    bad=[n for n,o in checks if not o]
    for n,o in checks: print(("PASS " if o else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
