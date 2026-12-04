#!/usr/bin/env python3
"""E452-N standalone verifier (record level; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"; OK=FAIL=0
def check(n,c,d=""):
    global OK,FAIL
    if c: OK+=1; print(f"PASS {n}"+(f" · {d}" if d else ""))
    else: FAIL+=1; print(f"FAIL {n}"+(f" · {d}" if d else ""))
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def merkle(hs):
    l=sorted(hs)
    if not l: return sha(b"")
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0]
def main(d):
    d=Path(d); man=json.loads((d/"E452N_MANIFEST.json").read_text()); rep=json.loads((d/"E452N_RUN_REPORT.json").read_text())
    pre=json.loads((d/"E452N_PREREGISTRATION.json").read_text()); salts=json.loads((d/"SALTS.json").read_text())
    check("schema",rep["schema"]=="cain42.e452n.run.v1")
    check("status line",rep["status"]==S and S in (d/"E452N_FINAL_REPORT.md").read_text())
    check("manifest",man["schema"]=="cain42.e452n.manifest.v1" and man["evolution"]=="E452-N")
    check("manifest label",man["label"]==rep["verdict"])
    check("salt commitment",sha(json.dumps(salts,sort_keys=True).encode())==pre["salt_commitment_sha256"])
    body={k:v for k,v in man.items() if k!="signature"}
    pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    try: pub.verify(bytes.fromhex(man["signature"]),canon(body)); ok=True
    except InvalidSignature: ok=False
    check("manifest signature",ok)
    bad=[n for n,h in man["files"].items() if not (d/n).exists() or sha((d/n).read_bytes())!=h]
    check("file hashes",not bad,f"{len(man['files'])} files")
    check("merkle root",merkle(list(man["files"].values()))==man["merkle_root"])
    check("no model calls",rep["headline"]["model_calls"]==0)
    rows=rep["rows"]["primary"]
    check("8 records per salt",len(rows)==8 and len(rep["rows"]["replication"])==8)
    check("unsigned never accepted",rep["measurements"]["primary"]["unsigned_accepted"]==0)
    check("signed accepted 8/8",rep["measurements"]["primary"]["signed_accepted"]==8)
    check("all attacks rejected",rep["measurements"]["primary"]["attacks_rejected"]==rep["measurements"]["primary"]["attack_count"]==40)
    check("each kind rejected 8/8",all(v==8 for v in rep["measurements"]["primary"]["per_kind"].values()))
    check("replication",rep["measurements"]["replication"]["signed_accepted"]==8)
    for name,key in (("H1","H1_unsigned_unverifiable"),("H2","H2_signed_verifies"),("H3","H3_attacks_rejected"),("H4","H4_each_attack_kind"),("H5","H5_replication")):
        check(f"{name} supported",rep["hypotheses"][key]["verdict"]=="SUPPORTED")
    core=[rep["hypotheses"][k]["verdict"]=="SUPPORTED" for k in ("H1_unsigned_unverifiable","H2_signed_verifies","H3_attacks_rejected","H4_each_attack_kind","H5_replication")]
    verdict=("COLONY_VOTE_RECEIPT_SUPPORTED" if all(core) else ("PARTIAL" if sum(core)>=3 else "NOT_SUPPORTED"))
    check("verdict recompute",verdict==rep["verdict"],verdict)
    check("external review blocked",rep["hypotheses"]["H6_external_review"]["verdict"]=="BLOCKED")
    src=[p.name for p in d.rglob("*") if p.is_file() and p.suffix==".py" and "verify" not in p.name]
    check("engine source withheld",not src,str(src))
    print(f"\n{OK}/{OK+FAIL} checks passed"); print("Record-level verification: the receipt engine is not re-executed (source withheld)."); print(S)
    return 0 if FAIL==0 else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
