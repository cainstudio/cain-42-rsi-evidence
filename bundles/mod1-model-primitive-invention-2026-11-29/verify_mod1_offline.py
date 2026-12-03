#!/usr/bin/env python3
"""MOD-1 standalone verifier. Standard library only; imports no CAIN code.

Recomputes every published aggregate from the per-family rows, re-derives the hypotheses and
the verdict, checks the manifest hashes and the Merkle root, and verifies the Ed25519 signature
when `cryptography` is installed. It does not re-run the search or call any model.

    python3 -I verify_mod1_offline.py .
"""
import base64, hashlib, json, sys
from pathlib import Path

ok = 0
fail = []


def check(cond, label):
    global ok
    if cond:
        ok += 1
    else:
        fail.append(label)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
rep = json.loads((root / "MOD1_REPORT_FINAL.json").read_text())
rows = json.loads((root / "MOD1_ROWS.json").read_text())["rows"]
man = json.loads((root / "MANIFEST.json").read_text())

# 1. manifest integrity
files = {}
for name in man["files"]:
    p = root / name
    check(p.is_file(), f"missing file {name}")
    if p.is_file():
        files[name] = hashlib.sha256(p.read_bytes()).hexdigest()
        check(files[name] == man["files"][name], f"hash mismatch {name}")
merkle = hashlib.sha256(canon(files)).hexdigest()
check(merkle == man["merkle_root"], "merkle root")
check((root / "MERKLE_ROOT.txt").read_text().strip() == merkle, "MERKLE_ROOT.txt")

# 2. recompute every arm mean from the rows
by = {}
for r in rows:
    by.setdefault((r["salt"], r["arm"]), {})[r["family"]] = r["mean_agreement"]
salts = sorted({r["salt"] for r in rows})
for s in salts:
    for arm in ("DECLARED", "RANDOM_PLUS", "MODEL_PLUS"):
        fam = by[(s, arm)]
        m = sum(fam.values()) / len(fam)
        key = {"DECLARED": "sealed_declared", "RANDOM_PLUS": "sealed_random", "MODEL_PLUS": "sealed_model"}[arm]
        check(abs(m - rep["result"][key][s]) < 1e-5, f"aggregate {s} {arm}")

# 3. recompute deltas and hypotheses
diag = [s for s in salts if not s.startswith("b")]
blind = [s for s in salts if s.startswith("b")]
dr = {s: rep["result"]["sealed_model"][s] - rep["result"]["sealed_random"][s] for s in salts}
dd = {s: rep["result"]["sealed_model"][s] - rep["result"]["sealed_declared"][s] for s in salts}
for s in salts:
    check(abs(dr[s] - rep["result"]["delta_model_minus_random"][s]) < 1e-5, f"delta random {s}")
    check(abs(dd[s] - rep["result"]["delta_model_minus_declared"][s]) < 1e-5, f"delta declared {s}")
check(all(dr[s] > 0 for s in diag), "H1 model beats random on every diagnosed salt")
check(all(dd[s] > 0 for s in diag), "H2 model beats declared on every diagnosed salt")
check(not all(dr[s] > 0 for s in blind), "H3 blind arm does not beat random on every salt")
check(rep["hypotheses"]["H1_model_beats_random_on_every_diagnosed_salt"] == all(dr[s] > 0 for s in diag), "reported H1")
check(rep["hypotheses"]["H2_model_beats_declared_on_every_diagnosed_salt"] == all(dd[s] > 0 for s in diag), "reported H2")

# 4. verdict rule
if all(dr[s] > 0 for s in diag) and all(dd[s] > 0 for s in diag):
    expect = ("DIAGNOSED_MODEL_PRIMITIVE_INVENTION_SUPPORTED"
              if not all(dr[s] > 0 for s in blind)
              else "MODEL_PRIMITIVE_INVENTION_SUPPORTED_BLIND_CONTROL_UNCLEAR")
elif all(dr[s] > 0 for s in diag):
    expect = "PARTIAL_MODEL_GAIN_NOT_REPLICATED"
else:
    expect = "NOT_SUPPORTED"
check(rep["verdict"] == expect, f"verdict (expected {expect})")

# 5. signature
try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    sig = json.loads((root / "MOD1_SIGNATURE.json").read_text())
    Ed25519PublicKey.from_public_bytes(base64.b64decode(sig["public_key_b64"])).verify(
        base64.b64decode(sig["signature_b64"]), bytes.fromhex(sig["merkle_root"]))
    check(sig["merkle_root"] == merkle, "signature binds the merkle root")
    check(True, "ed25519")
except ImportError:
    pass

check(rep["status_line"] == "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL", "status line")

print(f"MOD-1 verifier: {ok} checks passed, {len(fail)} failed")
for f in fail:
    print("  FAIL:", f)
print(f"verdict: {rep['verdict']}")
sys.exit(0 if not fail else 1)
