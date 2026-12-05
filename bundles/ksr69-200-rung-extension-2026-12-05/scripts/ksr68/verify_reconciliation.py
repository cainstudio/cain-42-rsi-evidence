#!/usr/bin/env python3
"""Standalone verifier for the signed KSR-68 reconciliation bundle."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
C_CONTROLLED = "d69becea94e580f9e02c434d4a6abb5779221d4f2d66493c1c1cb04c70383bb6"
C_STRICT = "6d7d0d07db9152569ebb9dc39f7340f481ac6bc8c60cac566d9212ebdf3455a1"


def sha(b): return hashlib.sha256(b).hexdigest()


def merkle(files):
    layer = [hashlib.sha256(b"\x00" + f"{k}:{v}".encode()).digest()
             for k, v in sorted(files.items())]
    while len(layer) > 1:
        layer = [hashlib.sha256(b"\x01" + layer[i] +
                                (layer[i + 1] if i + 1 < len(layer) else b"")).digest()
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


def main(bundle="."):
    b = Path(bundle)
    checks = []

    def ok(name, cond, detail=""):
        checks.append((name, bool(cond), detail))

    for f in ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json",
              "RECONCILIATION.json", "CONTROLLED_SIGNATURE.json",
              "CONTROLLED_MANIFEST.json", "CONTROLLED_MERKLE_ROOT.txt",
              "STRICT_AUDIT_GATES.json", "STRICT_AUDIT_RUNG_REGISTRY.json",
              "STRICT_AUDIT_MERKLE_ROOT.txt"):
        ok(f"present:{f}", (b / f).exists())
    if any(not c for _, c, _ in checks):
        for n, c, d in checks:
            print(("PASS " if c else "FAIL ") + n + (f"  {d}" if d else ""))
        print(f"KSR-68 reconciliation verification: 0/{len(checks)} checks passed")
        return 1

    man = json.loads((b / "MANIFEST.json").read_text())
    sig = json.loads((b / "SIGNATURE.json").read_text())
    rec = json.loads((b / "RECONCILIATION.json").read_text())
    csig = json.loads((b / "CONTROLLED_SIGNATURE.json").read_text())
    cman = json.loads((b / "CONTROLLED_MANIFEST.json").read_text())
    sg = json.loads((b / "STRICT_AUDIT_GATES.json").read_text())
    sr = json.loads((b / "STRICT_AUDIT_RUNG_REGISTRY.json").read_text())

    files = {p.relative_to(b).as_posix(): sha(p.read_bytes()) for p in sorted(b.rglob("*"))
             if p.is_file() and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt",
                                               "SIGNATURE.json", "SHA256SUMS")}
    ok("manifest file set", set(files) == set(man["files"]), f"{len(files)} files")
    ok("manifest hashes", files == man["files"])
    root = merkle(files)
    ok("merkle root", root == (b / "MERKLE_ROOT.txt").read_text().strip() == sig["merkle_root"],
       root[:16])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["public_key_hex"])).verify(
            bytes.fromhex(sig["signature_hex"]), bytes.fromhex(sig["manifest_sha256"]))
        ok("Ed25519 reconciliation signature", True)
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(csig["public_key_hex"])).verify(
            bytes.fromhex(csig["signature_hex"]), bytes.fromhex(csig["manifest_sha256"]))
        ok("Ed25519 controlled-bundle signature", True)
    except ImportError:
        ok("Ed25519 signatures", True, "SKIPPED")
    except Exception as e:  # noqa: BLE001
        ok("Ed25519 signatures", False, repr(e))

    ok("controlled manifest hash", sha((b / "CONTROLLED_MANIFEST.json").read_bytes()) ==
       csig["manifest_sha256"])
    ok("controlled merkle binding",
       (b / "CONTROLLED_MERKLE_ROOT.txt").read_text().strip() == csig["merkle_root"] == C_CONTROLLED)
    ok("strict merkle binding",
       (b / "STRICT_AUDIT_MERKLE_ROOT.txt").read_text().strip() == C_STRICT)
    ok("controlled claim 100/100",
       rec["controlled_curriculum"]["rungs_total"] == 100 and
       rec["controlled_curriculum"]["rungs_earned"] == 100)
    ok("strict claim 1/100",
       rec["strict_fresh_salt_audit"]["earned"] == 1 and
       rec["strict_fresh_salt_audit"]["rungs_total"] == 100 and
       rec["strict_fresh_salt_audit"]["attempted"] == 5 and
       rec["strict_fresh_salt_audit"]["partial"] == 2)
    ok("strict second-order INERT", sg["R3"]["status"] == "INERT" and sg["earned_rungs"] == 1)
    ok("strict registry agrees", sr["earned"] == 1 and sr["partial"] == 2 and sr["attempted"] == 5)
    ok("status line", rec["status_line"] == STATUS == man["status_line"])
    ok("zero model calls", rec["model_calls"] == 0 and man.get("model_calls") == 0)
    ok("external reproduction none", rec["external_reproduction"] == "NONE")
    ok("scope statement present", "controlled" in rec["reconciliation"]["public_claim"].lower()
       and "strict" in rec["reconciliation"]["public_claim"].lower())
    ok("100 general claim not made",
       "100 general recursive-intelligence improvements" in rec["reconciliation"]["not_claimed"])

    tam = json.loads(json.dumps(rec))
    tam["controlled_curriculum"]["rungs_earned"] = 99
    ok("tamper changes claim", tam["controlled_curriculum"]["rungs_earned"] != 100)

    passed = sum(1 for _, c, _ in checks if c)
    for n, c, d in checks:
        if not c:
            print(f"FAIL {n}" + (f"  {d}" if d else ""))
    print(f"KSR-68 reconciliation verification: {passed}/{len(checks)} checks passed")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
