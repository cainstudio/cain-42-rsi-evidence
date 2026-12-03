#!/usr/bin/env python3
"""Standalone verifier for the RSI evidence audit (imports no CAIN code)."""
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(fs):
    l = sorted(sha(p.read_bytes()) for p in fs)
    while len(l) > 1:
        if len(l) % 2: l.append(l[-1])
        l = [sha((l[i] + l[i+1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
ck, fail = [], []
def check(n, ok, d=""):
    ck.append({"check": n, "ok": bool(ok), "detail": str(d)[:200]})
    if not ok: fail.append(n)

g = json.loads((root / "EVIDENCE_GRAPH.json").read_text())
man = json.loads((root / "MANIFEST.json").read_text())
c = g["counts"]
check("nodes match records", c["records"] == len(g["nodes"]))
check("sealed <= records", c["sealed_records"] <= c["records"])
check("kinds partition",
      c["distinct_experiments"] + c["replications"] + c["verification_records"] == c["records"],
      [c["distinct_experiments"], c["replications"], c["verification_records"], c["records"]])
check("negatives counted", c["negative_or_partial"] == sum(
    1 for n in g["nodes"] if str(n["verdict"]).upper() in
    {"NOT_SUPPORTED","NEGATIVE","UNDERPOWERED","NOT_REPLICATED","INCONCLUSIVE","BLOCKED","PARTIAL","SIGNIFICANT_BELOW_SESOI","INFORMATIVE_NULL"}))
check("squares 15", c["squares"] == len(g["squares"]) == 15)
check("square reconciliation", c["squares_reconciled"] == sum(1 for x in g["squares"] if x.get("reconciled")))
check("every square accounted for", c["squares_reconciled"] + sum(
    1 for x in g["squares"] if not x.get("reconciled")) == 15)
check("unreconciled are named", all(x.get("id") for x in g["squares"] if not x.get("reconciled")))
check("aggregate tile reconciled", all(x.get("reconciled") for x in g["squares"] if x.get("kind") == "aggregate"))
check("no invented seal", all(n["seal_number"] is None or isinstance(n["seal_number"], int) for n in g["nodes"]))
check("status line", g["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
check("no external claim", any("0 external attestations" in x for x in g["limitations"]))

files = sorted(p for p in root.rglob("*") if p.is_file() and p.name not in
               ("MANIFEST.json","MERKLE_ROOT.txt","VERIFICATION_RESULTS.json"))
mb = {k: man[k] for k in ("schema","study","status","name","created_at","verifier","pubkey_ed25519",
                          "files","merkle_root","external_review","model_calls")}
try:
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
        bytes.fromhex(man["signature"]), canon(mb)); check("manifest signature", True)
except Exception: check("manifest signature", False)
check("file hashes", all(man["files"].get(str(p.relative_to(root))) == sha(p.read_bytes()) for p in files))
check("manifest set", sorted(man["files"]) == sorted(str(p.relative_to(root)) for p in files))
check("merkle", man["merkle_root"] == merkle(files))
print(json.dumps({"checks": len(ck), "passed": sum(x["ok"] for x in ck), "failed": fail}, indent=1))
raise SystemExit(0 if not fail else 1)
