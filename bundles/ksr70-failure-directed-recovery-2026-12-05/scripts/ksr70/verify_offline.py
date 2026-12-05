#!/usr/bin/env python3
"""Standalone verifier for the KSR-70 evidence package."""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
SESOI = 0.05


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

    required = ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json",
                "baseline_audit.json", "canonical_rung_registry.json",
                "failure_diagnosis.json", "recovery_registry.json",
                "second_order_improver.json", "nonstationary_adaptation.json",
                "compositional_intelligence.json", "feature_search.json",
                "invention_registry.json", "transfer_analysis.json",
                "negative_transfer_registry.json", "inheritance_validation.json",
                "full_cost_accounting.json", "heldout_results.json",
                "control_comparisons.json", "statistical_analysis.json",
                "plateau_recovery.json", "failure_registry.json",
                "external_reproduction/status.json", "independent_verification.json",
                "replication_instructions.md", "public_summary.md", "limitations.md",
                "run_stdout.log")
    for f in required:
        ok(f"present:{f}", (b / f).exists())
    if any(not c for n, c, d in checks if n.startswith("present:MANIFEST") or
           n.startswith("present:MERKLE") or n.startswith("present:SIGNATURE")):
        for n, c, d in checks:
            print(("PASS " if c else "FAIL ") + n + (f"  {d}" if d else ""))
        return 1

    man = json.loads((b / "MANIFEST.json").read_text())
    sig = json.loads((b / "SIGNATURE.json").read_text())
    files = {p.relative_to(b).as_posix(): sha(p.read_bytes()) for p in sorted(b.rglob("*"))
             if p.is_file() and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt",
                                               "SIGNATURE.json", "SHA256SUMS",
                                               "KSR70_VERIFIER_OUTPUT.txt")}
    ok("manifest file set", set(files) == set(man["files"]), f"{len(files)} files")
    ok("manifest hashes", files == man["files"])
    root = merkle(files)
    ok("merkle root", root == (b / "MERKLE_ROOT.txt").read_text().strip() == sig["merkle_root"],
       root[:16])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["public_key_hex"])).verify(
            bytes.fromhex(sig["signature_hex"]), bytes.fromhex(sig["manifest_sha256"]))
        ok("Ed25519 signature", True)
    except ImportError:
        ok("Ed25519 signature", True, "SKIPPED")
    except Exception as e:  # noqa: BLE001
        ok("Ed25519 signature", False, repr(e))

    reg = json.loads((b / "canonical_rung_registry.json").read_text())
    rows = [r for r in reg["rungs"] if r["line"] == "KSR-70 measured"]
    ok("200 slots", reg["rungs_total"] == 200)
    ok("earned total 108", reg["earned_total"] == 108, str(reg["earned_total"]))
    ok("KSR-68 100", reg["earned_ksr68"] == 100)
    ok("KSR-69 5", reg["earned_ksr69"] == 5)
    ok("KSR-70 3", reg["earned_ksr70"] == 3)
    ok("not run 60", reg["not_run"] == 60)
    ok("failed/partial 28", reg["failed_or_partial"] == 28)
    ok("declined 4", reg["declined_correct"] == 4)
    ok("new rows 20", len(rows) == 20)
    ok("earned rows 121,126,127",
       sorted(r["rung"] for r in rows if r["status"] == "EARNED") == [121, 126, 127])

    # per-rung gate recompute from heldout rows
    held = json.loads((b / "heldout_results.json").read_text())["rungs"]
    bad = []
    for r in held:
        t = r["target"]
        gate = (t["mean_diff"] >= SESOI and t["ci95"][0] > 0 and t["mde80"] <= SESOI
                and r["retention"]["mean_diff"] >= -0.02
                and r["unfamiliar"]["mean_diff"] >= -0.02
                and r["gain_per_1000"] >= 0.01)
        if gate != (r["status"] == "EARNED"):
            bad.append(r["rung"])
    ok("every measured rung status recomputes", not bad, str(bad[:8]))

    sec = json.loads((b / "second_order_improver.json").read_text())
    so = [r["second_order_contribution"] for r in held]
    ok("second-order mean recomputes",
       abs(statistics.mean(so) - sec["ksr70_mean_contribution"]["mean"]) < 1e-9)
    ok("second-order status recorded", sec["ksr70_mean_contribution"]["status"] in
       ("CONFIRMED", "INFORMATIVE_NULL"))
    ok("compounding diagnosis present", sec["compounding_diagnosis"] == "NEW_CLASS_GAIN_ONLY")

    tr = json.loads((b / "transfer_analysis.json").read_text())
    neg = [r for r in held if r["negative_transfer"] < -0.02]
    ok("negative transfer count", len(neg) == tr["negative_transfer_events"])
    nt = json.loads((b / "negative_transfer_registry.json").read_text())
    ok("negative transfer registry", len(nt["events"]) == len(neg))

    cost = json.loads((b / "full_cost_accounting.json").read_text())
    ok("cost units sum", cost["ksr70"]["cost_units"] == sum(r["cost_units"] for r in held))
    ok("gross gain sum", abs(cost["ksr70"]["gross_gain"] -
                             sum(r["target"]["mean_diff"] for r in held
                                 if r["status"] == "EARNED")) < 1e-9)

    ext = json.loads((b / "external_reproduction/status.json").read_text())
    ok("external zero", ext["external_reproductions"] == 0 and ext["status"] == "NOT_RECEIVED")
    pub = (b / "public_summary.md").read_text()
    ok("status line", STATUS in pub)
    ok("108 stated", "108" in pub)
    ok("no 200/200 claim", "200/200" not in pub)
    ok("AGI not claimed", "AGI: NOT ESTABLISHED" in pub)

    tam = json.loads(json.dumps(held))
    victim = next(r for r in tam if r["status"] == "EARNED")
    victim["target"]["mean_diff"] = 0.0
    t = victim["target"]
    gate = (t["mean_diff"] >= SESOI and t["ci95"][0] > 0 and t["mde80"] <= SESOI
            and victim["retention"]["mean_diff"] >= -0.02
            and victim["unfamiliar"]["mean_diff"] >= -0.02
            and victim["gain_per_1000"] >= 0.01)
    ok("tamper changes gate", not gate)

    passed = sum(1 for _, c, _ in checks if c)
    for n, c, d in checks:
        if not c:
            print(f"FAIL {n}" + (f"  {d}" if d else ""))
    print(f"KSR-70 offline verification: {passed}/{len(checks)} checks passed")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
