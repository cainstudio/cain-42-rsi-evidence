#!/usr/bin/env python3
"""E447-R verifier — checks the kit bundle, the self-test attestation and the manifest."""
import hashlib,json,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(ps):
    l=sorted(sha(p.read_bytes()) for p in ps)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b"")
class Fail(Exception): pass
def ck(c,m):
    if not c: raise Fail(m)
def main(b):
    B=Path(b);r=json.loads((B/"E447R_RUN_REPORT.json").read_text());man=json.loads((B/"E447R_MANIFEST.json").read_text());n=0
    def ok(c,m):
        nonlocal n;ck(c,m);n+=1
    pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]),canon({k:v for k,v in man.items() if k!="signature"}));ok(True,"manifest signature")
    for k,h in man["files"].items():
        ok((B/k).exists() and sha((B/k).read_bytes())==h,f"file {k}")
    ok(merkle([B/k for k in man["files"]])==man["merkle_root"],"merkle root")
    frz=json.loads((B/"E447R_PREREGISTRATION_FREEZE.json").read_text())
    ok(sha((B/"E447R_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"],"preregistration hash")
    allowed=set(man["files"])|{"E447R_MANIFEST.json","E447R_SIGNED_BODY.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E447R_OMEGA_SEAL.json","E447R_VERIFICATION_RESULTS.json","E447R_TAMPER_RESULTS.json"}
    extra=[str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and str(x.relative_to(B)) not in allowed and "__pycache__" not in x.parts]
    ok(not extra,"no unlisted files")
    for k,h in man.get("kit_sha256",{}).items():
        ok((B/k).exists() and sha((B/k).read_bytes())==h,f"kit hash {k}")
    ok(r["status"]==S and r["model_calls"]==0,"status / zero model calls")
    ok(r["verdict"]=="REVIEWER_KIT_READY","verdict")
    ok(all(r["hypotheses"][k]["verdict"] in ("SUPPORTED","BLOCKED") for k in r["hypotheses"]),"hypotheses")
    ok(r["external_review"]=="AWAITING_EXTERNAL_REVIEWER","external review status")
    kitpub=json.loads((B/"E447R_SELF_TEST_PUBKEY.json").read_text())["pubkey"]
    att=json.loads((B/"E447R_SELF_TEST_ATTESTATION.json").read_text())
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(kitpub)).verify(bytes.fromhex(att["signature"]),canon({k:v for k,v in att.items() if k!="signature"}));ok(True,"self-test attestation")
    ok("not an external reviewer" in att["reviewer"]["name"],"self-test label")
    bad=json.loads((B/"E447R_SELF_TEST_TAMPERED.json").read_text())
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(kitpub)).verify(bytes.fromhex(bad["signature"]),canon({k:v for k,v in bad.items() if k!="signature"}))
        ck(False,"tampered attestation accepted")
    except Exception:
        ok(True,"tampered attestation rejected")
    for f in ("verify_all.py","verify_attestation.py","REVIEWER_GUIDE.md","attestation.schema.json"):
        ok((B/f).exists(),f"kit file {f}")
    print(f"OK {n}/{n}  verdict={r['verdict']}")
if __name__=="__main__":
    try: main(sys.argv[1] if len(sys.argv)>1 else "."); sys.exit(0)
    except Fail as ex: print(f"VERIFY FAILED: {ex}"); sys.exit(1)
