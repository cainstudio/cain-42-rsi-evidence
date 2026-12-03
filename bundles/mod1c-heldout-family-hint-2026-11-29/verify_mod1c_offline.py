#!/usr/bin/env python3
"""MOD-1c standalone verifier. Standard library only; recomputes every published aggregate."""
import hashlib, json, sys
from pathlib import Path

ok = 0
fail = []


def check(c, l):
    global ok
    if c:
        ok += 1
    else:
        fail.append(l)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
rep = json.loads((root / "MOD1C_REPORT_FINAL.json").read_text())
rows = json.loads((root / "MOD1C_ROWS.json").read_text())["rows"]
man = json.loads((root / "MANIFEST.json").read_text())

files = {}
for n, h in man["files"].items():
    p = root / n
    check(p.is_file(), f"missing {n}")
    if p.is_file():
        files[n] = hashlib.sha256(p.read_bytes()).hexdigest()
        check(files[n] == h, f"hash {n}")
merkle = hashlib.sha256(canon(files)).hexdigest()
check(merkle == man["merkle_root"], "merkle")
check((root / "MERKLE_ROOT.txt").read_text().strip() == merkle, "MERKLE_ROOT.txt")

by = {}
for r in rows:
    by.setdefault((r["salt"], r["split"], r["arm"]), {})[r["family"]] = r["mean_agreement"]
salts = sorted({r["salt"] for r in rows})
for s in salts:
    for split in ("holdout", "seen"):
        for arm in ("DECLARED", "RANDOM_PLUS", "MODEL_PLUS"):
            fam = by[(s, split, arm)]
            m = sum(fam.values()) / len(fam)
            check(abs(m - rep["salts"][s][split][arm]) < 1e-5, f"mean {s} {split} {arm}")

dr = {s: rep["salts"][s]["holdout"]["MODEL_PLUS"] - rep["salts"][s]["holdout"]["RANDOM_PLUS"] for s in salts}
dd = {s: rep["salts"][s]["holdout"]["MODEL_PLUS"] - rep["salts"][s]["holdout"]["DECLARED"] for s in salts}
rt = {s: rep["salts"][s]["seen"]["MODEL_PLUS"] - rep["salts"][s]["seen"]["DECLARED"] for s in salts}
check(all(dr[s] > 0 for s in salts) == rep["hypotheses"]["H1_transfer_beats_random"]["pass"], "H1")
check(all(dd[s] > 0 for s in salts) == rep["hypotheses"]["H2_transfer_beats_declared"]["pass"], "H2")
check(all(rt[s] >= -0.005 for s in salts) == rep["hypotheses"]["H3_retention_non_inferior"]["pass"], "H3")

if all(dr[s] > 0 for s in salts) and all(dd[s] > 0 for s in salts) and all(rt[s] >= -0.005 for s in salts):
    expect = "HELDOUT_FAMILY_TRANSFER_SUPPORTED"
elif all(dr[s] > 0 for s in salts):
    expect = "PARTIAL_TRANSFER"
else:
    expect = "TRANSFER_NOT_SUPPORTED"
check(rep["verdict"] == expect, f"verdict (expected {expect})")
check(rep["status_line"] == "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL", "status line")

try:
    import base64
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    sig = json.loads((root / "MOD1C_SIGNATURE.json").read_text())
    Ed25519PublicKey.from_public_bytes(base64.b64decode(sig["public_key_b64"])).verify(
        base64.b64decode(sig["signature_b64"]), bytes.fromhex(sig["merkle_root"]))
    check(sig["merkle_root"] == merkle, "signature binds merkle")
except ImportError:
    pass

print(f"MOD-1c verifier: {ok} passed, {len(fail)} failed")
for f in fail:
    print("  FAIL:", f)
print("verdict:", rep["verdict"])
sys.exit(0 if not fail else 1)
