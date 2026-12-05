#!/usr/bin/env python3
"""Offline verifier for the frozen KSR-69 200-rung controlled extension."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ART = Path(__file__).resolve().parent
KSR68 = ART / "ksr68"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def merkle(files):
    layer = [hashlib.sha256(b"\x00" + f"{k}:{v}".encode()).digest()
             for k, v in sorted(files.items())]
    while len(layer) > 1:
        layer = [hashlib.sha256(b"\x01" + layer[i] +
                                (layer[i + 1] if i + 1 < len(layer) else b"")).digest()
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


def main(target=None):
    b = Path(target) if target else ART
    okn = bad = 0
    def ok(name, cond, detail=""):
        nonlocal okn, bad
        if cond:
            okn += 1; print(f"PASS {name}" + (f" ({detail})" if detail else ""))
        else:
            bad += 1; print(f"FAIL {name}" + (f" ({detail})" if detail else ""))

    rows = [json.loads(l) for l in open(b / "rung_results.jsonl") if l.strip()]
    old = [json.loads(l) for l in open(KSR68 / "rung_results.jsonl") if l.strip()]
    summary = json.load(open(b / "KSR69_FROZEN_SUMMARY.json"))
    reg = json.load(open(b / "rung_registry.json"))
    ok("200 rows", len(rows) == 200, str(len(rows)))
    ok("all rows earned", all(r["status"] == "EARNED" for r in rows))
    fields = ["gross_gain", "second_order_contribution", "feature_true", "attempts",
              "net_cost_adjusted_gain", "status"]
    mismatch = [(i + 1, f) for i in range(100) for f in fields if old[i].get(f) != rows[i].get(f)]
    ok("rungs 1-100 reproduce KSR-68", not mismatch, str(mismatch[:5]))
    new = rows[100:]
    ok("100 new rungs", len(new) == 100 and all(r["status"] == "EARNED" for r in new))
    six = [r["rung"] for r in new if r["feature_true"] == 5]
    ok("sixth research feature type used", len(six) > 0, f"{len(six)} rungs, first {six[0] if six else None}")
    ok("feature budget expanded to 6", max(r["feature_budget"] for r in rows) == 6)
    failures = sorted({x["rung"] for x in json.load(open(b / "failure_registry.json"))["failures"]})
    ok("failed attempts preserved", set(failures) >= {3, 4, 5, 106}, str(failures))
    gross = sum(r["gross_gain"] for r in rows); cost = sum(r["cost"] for r in rows)
    ngross = sum(r["gross_gain"] for r in new); ncost = sum(r["cost"] for r in new)
    ok("total gross", abs(gross - summary["total"]["gross"]) < 1e-6, f"{gross:.6f}")
    ok("total cost", abs(cost - summary["total"]["cost"]) < 1e-6, f"{cost:.6f}")
    ok("new gross", abs(ngross - summary["new"]["gross"]) < 1e-6, f"{ngross:.6f}")
    ok("new cost", abs(ncost - summary["new"]["cost"]) < 1e-6, f"{ncost:.6f}")
    ok("registry 200/200", reg.get("rungs_total") == 200 and reg.get("rungs_earned") == 200)
    ctrl = {c["label"]: c for c in json.load(open(b / "control_comparisons.json"))["contrasts"]}
    ok("first-order control", ctrl["CHAIN_vs_FIRST_ORDER"]["status"] == "CONFIRMED",
       f"{ctrl['CHAIN_vs_FIRST_ORDER']['mean_diff']:+.4f}")
    ok("random-feature control", ctrl["CHAIN_vs_RANDOM_FEATURE"]["status"] == "CONFIRMED",
       f"{ctrl['CHAIN_vs_RANDOM_FEATURE']['mean_diff']:+.4f}")
    ok("compute-matched control", ctrl["CHAIN_vs_COMPUTE_MATCHED"]["status"] == "CONFIRMED",
       f"{ctrl['CHAIN_vs_COMPUTE_MATCHED']['mean_diff']:+.4f}")
    ok("transfer below SESOI", ctrl["CHAIN_vs_NO_FILTER_TRANSFER"]["status"] == "SIGNIFICANT_BELOW_SESOI",
       f"{ctrl['CHAIN_vs_NO_FILTER_TRANSFER']['mean_diff']:+.4f}")
    ok("strict cross-substrate separate and partial",
       summary["strict_cross_substrate"]["status"] == "PARTIAL"
       and summary["mission_status"]["k10"].startswith("FAIL"))
    ok("external reproduction zero", summary["mission_status"]["external_reproduction"] == 0)
    ok("status line", summary["status_line"] == STATUS)

    if (b / "MANIFEST.json").exists():
        man = json.load(open(b / "MANIFEST.json"))
        bad_files = [n for n, h in man["files"].items() if not (b / n).exists() or sha(b / n) != h]
        bad_files = [n for n in bad_files if not n.endswith("_ed25519.key")]
        ok("manifest files", not bad_files, str(bad_files[:5]))
        root_ref = man.get("merkle_root") or (b / "MERKLE_ROOT.txt").read_text().strip()
        ok("merkle root", merkle(man["files"]) == root_ref)
        if (b / "SIGNATURE.json").exists():
            try:
                from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
                sig = json.load(open(b / "SIGNATURE.json"))
                pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["public_key_hex"]))
                pk.verify(bytes.fromhex(sig["signature_hex"]), bytes.fromhex(sig["manifest_sha256"]))
                ok("Ed25519 signature", True)
            except Exception as e:
                ok("Ed25519 signature", False, str(e))

    print(f"KSR-69 frozen verification: {okn} passed, {bad} failed")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
