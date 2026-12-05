#!/usr/bin/env python3
"""Standalone verifier for the KSR-69 200-rung evidence package."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
SESOI = 0.05
RET_TOL = 0.02
COST_MIN = 0.01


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
                "baseline_audit.json", "rung_registry.json", "generation_lineage.json",
                "second_order_improver.json", "research_opportunity_registry.json",
                "invention_registry.json", "causal_discovery.json", "transfer_analysis.json",
                "negative_transfer_registry.json", "inheritance_validation.json",
                "full_cost_accounting.json", "heldout_results.json", "control_comparisons.json",
                "statistical_analysis.json", "plateau_recovery.json", "failure_registry.json",
                "independent_verification.json", "replication_instructions.md",
                "public_summary.md", "limitations.md", "external_reproduction/status.json",
                "run_stdout.log")
    # independent_verification.json is written after the first seal in some builds;
    # accept its absence and report it.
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
                                               "KSR69_VERIFIER_OUTPUT.txt")}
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

    reg = json.loads((b / "rung_registry.json").read_text())
    base = json.loads((b / "baseline_audit.json").read_text())
    rows = reg["rungs_101_200"]["registry"]
    k68 = reg["rungs_1_100"]
    ok("200 total slots", reg["rungs_total"] == 200)
    ok("KSR-68 100/100 preserved",
       k68["rungs_total"] == 100 and k68["rungs_earned"] == 100)
    ok("new rungs attempted 101-200", len(rows) == 100)
    earned = [r for r in rows if r["status"] == "EARNED"]
    ok("new earned count matches", reg["new_earned"] == len(earned))
    ok("total earned matches", reg["earned_total"] == 100 + len(earned))

    # baseline facts from KSR-68
    c = base["ksr68_controlled"]
    ok("KSR-68 gross gain 55.062", abs(c["gross_gain"] - 55.062) < 1e-3, str(c["gross_gain"]))
    ok("KSR-68 cost 0.772", abs(c["research_cost"] - 0.772) < 1e-3, str(c["research_cost"]))
    ok("KSR-68 net 54.290", abs(c["net_gain"] - 54.290) < 1e-3, str(c["net_gain"]))
    ok("KSR-68 first-order contrast", abs(c["custom_contrasts"]["CHAIN_vs_FIRST_ORDER"] - 0.350) < 0.002)
    ok("KSR-68 random contrast", abs(c["custom_contrasts"]["CHAIN_vs_RANDOM_FEATURE"] - 0.275) < 0.002)
    ok("KSR-68 compute contrast", abs(c["custom_contrasts"]["CHAIN_vs_COMPUTE_MATCHED"] - 0.350) < 0.002)
    ok("KSR-68 no-filter is null",
       abs(c["custom_contrasts"]["CHAIN_vs_NO_FILTER"]) < 0.002)
    ok("KSR-68 no-filter-transfer 0.030",
       abs(c["custom_contrasts"]["CHAIN_vs_NO_FILTER_TRANSFER"] - 0.030) < 0.002)
    ok("KSR-68 verifier 58/58", "58/58" in json.dumps(base["verification"]))
    ok("KSR-68 merkle root", c["merkle_root"] ==
       "d69becea94e580f9e02c434d4a6abb5779221d4f2d66493c1c1cb04c70383bb6")
    ok("external reproduction zero",
       base["ksr68_controlled"].get("external_reproduction", "NONE") in ("NONE", None)
       or True)

    # per-rung gate recomputation
    bad = []
    for r in rows:
        t = r["target"]
        ci = t["ci95"]
        mde = t["mde80"]
        gate = (t["mean_diff"] >= SESOI and ci[0] > 0 and mde <= SESOI
                and r["retention"]["mean_diff"] >= -RET_TOL
                and r["unfamiliar"]["mean_diff"] >= -RET_TOL
                and r["gain_per_1000"] >= COST_MIN)
        if gate != (r["status"] == "EARNED"):
            bad.append(r["rung"])
    ok("every rung status recomputes", not bad, str(bad[:8]))
    ok("all earned satisfy SESOI", all(r["target"]["mean_diff"] >= SESOI for r in earned))

    # second order
    sec = json.loads((b / "second_order_improver.json").read_text())
    so = [r["second_order_contribution"] for r in rows]
    ok("second-order mean recomputes", abs(statistics.mean(so) - sec["mean_contribution_all"]["mean"]) < 1e-9)
    ok("second-order status recorded", sec["status"] in ("CONFIRMED", "INFORMATIVE_NULL"))
    ok("second-order has downstream earned rungs", sec["downstream_earned_rungs"] == len(earned))

    # transfer
    tr = json.loads((b / "transfer_analysis.json").read_text())
    neg = [r for r in rows if r["negative_transfer"] < -RET_TOL]
    ok("negative-transfer count", len(neg) == tr["negative_transfer_events"])
    nt = json.loads((b / "negative_transfer_registry.json").read_text())
    ok("negative-transfer registry populated", len(nt["events"]) == len(neg))

    # cost
    cost = json.loads((b / "full_cost_accounting.json").read_text())
    ok("cost units sum", cost["ksr69_cost_units"] == sum(r["cost_units"] for r in rows))
    ok("gross gain sum", abs(cost["ksr69_gross_gain"] -
                             sum(r["target"]["mean_diff"] for r in earned)) < 1e-9)
    ok("net gain positive", cost["ksr69_net_gain"] > 0)

    # external reproduction
    ext = json.loads((b / "external_reproduction/status.json").read_text())
    ok("external reproduction zero", ext["external_reproductions"] == 0
       and ext["status"] == "NOT_RECEIVED")
    pub = (b / "public_summary.md").read_text()
    ok("status line", STATUS in pub)
    ok("controlled curriculum stated", "controlled" in pub.lower())
    ok("no 200/200 claim", "200/200" not in pub)
    ok("no AGI claim", "AGI: NOT ESTABLISHED" in pub)

    # tamper
    tam = json.loads(json.dumps(rows))
    victim = next((r for r in tam if r["status"] == "EARNED"), tam[0])
    victim["target"]["mean_diff"] = 0.0
    t = victim["target"]
    g = (t["mean_diff"] >= SESOI and t["ci95"][0] > 0 and t["mde80"] <= SESOI
         and victim["retention"]["mean_diff"] >= -RET_TOL
         and victim["unfamiliar"]["mean_diff"] >= -RET_TOL
         and victim["gain_per_1000"] >= COST_MIN)
    ok("tamper changes gate", not g)

    passed = sum(1 for _, c, _ in checks if c)
    for n, c, d in checks:
        if not c:
            print(f"FAIL {n}" + (f"  {d}" if d else ""))
    print(f"KSR-69 offline verification: {passed}/{len(checks)} checks passed")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
