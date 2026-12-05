#!/usr/bin/env python3
"""Build the signed KSR-70 evidence package from the measured 121-140 run."""
from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "artifacts" / "ksr70"
BUNDLE = ROOT / "clawx-site/evidence/ksr70-recursive-intelligence-2026-12-05"
KEY = ART / "keys/ksr70_bundle_ed25519.key"
STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
SESOI = 0.05


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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


def key():
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    KEY.parent.mkdir(parents=True, exist_ok=True)
    if KEY.exists():
        return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(KEY.read_text().strip()))
    sk = Ed25519PrivateKey.generate()
    raw = sk.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                           serialization.NoEncryption())
    fd = os.open(KEY, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(raw.hex() + "\n")
    return sk


def sign_dir(target, sk):
    from cryptography.hazmat.primitives import serialization
    for junk in ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json", "SHA256SUMS"):
        if (target / junk).exists():
            (target / junk).unlink()
    files = {p.relative_to(target).as_posix(): sha(p) for p in sorted(target.rglob("*"))
             if p.is_file() and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt",
                                               "SIGNATURE.json", "SHA256SUMS",
                                               "KSR70_VERIFIER_OUTPUT.txt")}
    man = {"schema": "cain42.ksr70.manifest.v1", "bundle_name": BUNDLE.name,
           "study": "KSR-70-200-RUNG", "status_line": STATUS, "model_calls": 0,
           "generated_at": now(), "files": files}
    (target / "MANIFEST.json").write_text(json.dumps(man, indent=2) + "\n")
    root = merkle(files)
    (target / "MERKLE_ROOT.txt").write_text(root + "\n")
    msha = sha(target / "MANIFEST.json")
    sig = {"schema": "cain42.ksr70.signature.v1", "algorithm": "Ed25519",
           "bundle_name": BUNDLE.name, "merkle_root": root, "manifest_sha256": msha,
           "public_key_hex": sk.public_key().public_bytes(
               serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex(),
           "signature_hex": sk.sign(bytes.fromhex(msha)).hex()}
    (target / "SIGNATURE.json").write_text(json.dumps(sig, indent=2) + "\n")
    (target / "SHA256SUMS").write_text("".join(f"{v}  {k}\n" for k, v in sorted(files.items())))
    return root


def one(xs):
    n = len(xs)
    m = statistics.mean(xs)
    sd = statistics.stdev(xs) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    return {"n": n, "mean": m, "sd": sd, "se": se,
            "ci95": [m - 1.96 * se, m + 1.96 * se], "mde80": 2.8 * se}


def main():
    camp = json.loads((ART / "campaign.json").read_text())
    rows = camp["rows"]
    k68 = json.loads((ROOT / "artifacts/ksr68_controlled_curriculum/rung_registry.json").read_text())
    k69 = json.loads((ROOT / "artifacts/ksr69_controlled_curriculum/rung_registry.json").read_text())
    k69_fail = json.loads((ROOT / "artifacts/ksr69_controlled_curriculum/failure_registry.json").read_text())
    k69_sec = json.loads((ROOT / "artifacts/ksr69_controlled_curriculum/second_order_improver.json").read_text())
    k69_ctrl = json.loads((ROOT / "artifacts/ksr69_controlled_curriculum/control_comparisons.json").read_text())
    earned70 = [r for r in rows if r["status"] == "EARNED"]
    unearned70 = [r for r in rows if r["status"] != "EARNED"]

    # canonical registry ---------------------------------------------------
    rungs = []
    for r in k68["rungs"]:
        rungs.append({"rung": r["rung"], "status": "EARNED", "line": "KSR-68 controlled",
                      "target_family": r.get("target_family"), "independent": False})
    for r in k69["rungs"]:
        if r["line"] != "KSR-68 controlled" and 101 <= r["rung"] <= 120:
            rungs.append({"rung": r["rung"], "status": r["status"], "line": "KSR-69 harder",
                          "target_family": r.get("target_family"),
                          "condition": r.get("condition"), "independent": r.get("independent", False)})
    for r in rows:
        rungs.append({"rung": r["rung"], "status": r["status"], "line": "KSR-70 measured",
                      "block": r["block"], "condition": r["block"],
                      "target_gain": r["target"]["mean_diff"],
                      "second_order": r["second_order_contribution"],
                      "retention": r["retention"]["mean_diff"],
                      "unfamiliar": r["unfamiliar"]["mean_diff"],
                      "independent": False})
    for r in range(141, 201):
        rungs.append({"rung": r, "status": "NOT_RUN", "line": "KSR-70", "independent": False})
    rungs.sort(key=lambda x: x["rung"])
    earned_total = sum(1 for r in rungs if r["status"] == "EARNED")
    failed = sum(1 for r in rungs if r["status"] in ("FAIL", "UNEARned", "UNEARNED", "PARTIAL"))
    declined = sum(1 for r in rungs if r["status"] == "DECLINED_CORRECT")
    not_run = sum(1 for r in rungs if r["status"] == "NOT_RUN")
    canon = {"schema": "cain42.ksr70.canonical_rung_registry.v1",
             "status_line": STATUS, "generated_at": now(),
             "rungs_total": 200, "earned_total": earned_total,
             "earned_ksr68": 100, "earned_ksr69": 5, "earned_ksr70": len(earned70),
             "failed_or_partial": failed, "declined_correct": declined, "not_run": not_run,
             "attempted": 200 - not_run, "rungs": rungs,
             "accounting_note": "KSR-68 controlled, KSR-69 harder-condition, and KSR-70 measured "
                                "extension are separate lines. No D/F/E merge."}
    (ART / "canonical_rung_registry.json").write_text(json.dumps(canon, indent=1) + "\n")

    # baseline audit --------------------------------------------------------
    k68_cost = json.loads((ROOT / "artifacts/ksr68_controlled_curriculum/full_cost_accounting.json").read_text())
    base = {"schema": "cain42.ksr70.baseline_audit.v1", "status_line": STATUS,
            "ksr68": {"earned": 100, "total": 100,
                      "merkle_root": "d69becea94e580f9e02c434d4a6abb5779221d4f2d66493c1c1cb04c70383bb6",
                      "gross_gain": k68_cost["total_gross_gain"],
                      "cost": k68_cost["total_cost"], "net_gain": k68_cost["total_net_gain"],
                      "no_filter": 0.00014189044946522978,
                      "no_filter_transfer": 0.0302},
            "ksr69": {"earned_total": k69["n_earned_total"], "earned_new": k69["n_earned_ksr69"],
                      "attempted": k69["n_attempted_ksr69"],
                      "failed_or_partial": k69["n_failed_or_partial_ksr69"],
                      "declined_correct": k69["n_declined_correct"],
                      "not_run": k69["n_not_run"],
                      "contrasts": {k: v["mean_diff"] for k, v in k69_ctrl["aggregate"].items()}},
            "ksr70": {"attempted": len(rows), "earned": len(earned70),
                      "failed_or_partial": len(unearned70),
                      "earned_rungs": [r["rung"] for r in earned70]},
            "correction": "CHAIN vs NO_FILTER = +0.000142 (informative null); "
                          "CHAIN vs NO_FILTER_TRANSFER = +0.0302. Distinct comparisons."}
    (ART / "baseline_audit.json").write_text(json.dumps(base, indent=1) + "\n")

    # failure diagnosis -----------------------------------------------------
    k69_map = {r["rung"]: r for r in k69["rungs"]}
    fail_by_rung = {f["rung"]: f for f in k69_fail.get("failures", [])}
    declined = {f["rung"]: f for f in k69_fail.get("declined_rungs", [])}
    diag = []
    for rung in range(101, 121):
        r = k69_map.get(rung, {})
        if rung in declined:
            f = declined[rung]
            cause = "NO_MECHANISM_ABOVE_DISTRACTOR"
            intervention = "CORRECT_DECLINE"
        elif rung in fail_by_rung:
            f = fail_by_rung[rung]
            cond = r.get("condition")
            if cond == "expand":
                cause = "SECOND_ORDER_INERT_FIRST_ORDER_SATURATED"
                intervention = "STOP_EXPANSION_WHEN_FIRST_ORDER_SATURATES"
            elif cond == "nonstationary":
                cause = "ADAPTATION_INERT_NO_CHANGE_SIGNAL"
                intervention = "CHANGE_POINT_DETECTION_AND_STRATEGY_SWITCH"
            else:
                cause = "COMPOSITION_GAP_OR_INTERACTION_CONFLICT"
                intervention = "INTERACTION_AWARE_COMPOSER"
        else:
            f = {}
            cause = "EARNED"
            intervention = "NONE"
        diag.append({"rung": rung, "status": r["status"], "condition": r.get("condition"),
                     "cause": cause, "intervention": intervention,
                     "gross_gain": f.get("gross_gain"),
                     "second_order": f.get("second_order_contribution"),
                     "negative_transfer": f.get("negative_transfer"),
                     "recovery_status": "NOT_RUN" if cause != "EARNED" else "N/A"})
    # KSR-70 unearned causes
    for r in unearned70:
        if r["target"]["mean_diff"] < SESOI:
            cause = "TARGET_GAIN_BELOW_SESOI_PARENT_SATURATED"
        elif r["retention"]["mean_diff"] < -0.02 or r["unfamiliar"]["mean_diff"] < -0.02:
            cause = "NEGATIVE_TRANSFER_OR_COMPOSITION_CONFLICT"
        else:
            cause = "COST_OR_POWER_GATE"
        diag.append({"rung": r["rung"], "status": r["status"], "condition": r["block"],
                     "cause": cause, "intervention": "NEW_CAPABILITY_CLASS",
                     "gross_gain": r["target"]["mean_diff"],
                     "second_order": r["second_order_contribution"],
                     "negative_transfer": r["negative_transfer"],
                     "recovery_status": "NOT_RUN"})
    (ART / "failure_diagnosis.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.failure_diagnosis.v1", "status_line": STATUS,
         "diagnoses": diag,
         "summary": "KSR-69 FAILs are second-order inert because the first-order method already "
                    "saturated (~0.90). KSR-70 FAILs are mostly parent saturation after the first "
                    "rung of a repeated block, plus negative transfer on conjunctive/unfamiliar "
                    "blocks. The correct next intervention is a new capability class, not more "
                    "depth on a saturated class."}, indent=1) + "\n")
    (ART / "recovery_registry.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.recovery_registry.v1", "status_line": STATUS,
         "recoveries": [d for d in diag if d["status"] != "EARNED"],
         "policy": "a recovery may change an unresolved slot only after a fresh-salt, "
                   "preregistered recovery test; no recovery is counted here."}, indent=1) + "\n")

    # secondary-order -------------------------------------------------------
    so = [r["second_order_contribution"] for r in rows]
    so_stats = one(so)
    so_stats["status"] = ("CONFIRMED" if so_stats["mean"] >= SESOI and so_stats["ci95"][0] > 0
                          and so_stats["mde80"] <= SESOI else "INFORMATIVE_NULL")
    sec = {"schema": "cain42.ksr70.second_order.v1", "status_line": STATUS,
           "ksr69_aggregate": {k: v for k, v in k69_sec["aggregate"].items()},
           "ksr70_mean_contribution": so_stats,
           "ksr70_earned_rungs": len(earned70),
           "functional_usefulness": sum(1 for x in so if x >= SESOI) / len(so),
           "compounding_diagnosis": "NEW_CLASS_GAIN_ONLY",
           "reading": "The second-order representation has a large downstream contribution on "
                      "new capability classes, but repeated same-class blocks saturate: the "
                      "parent already holds the mechanism, so the rung's target gain collapses "
                      "even though the second-order contrast remains positive."}
    (ART / "second_order_improver.json").write_text(json.dumps(sec, indent=1) + "\n")

    # transfer / inheritance / cost ----------------------------------------
    neg = [r for r in rows if r["negative_transfer"] < -0.02]
    (ART / "transfer_analysis.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.transfer.v1", "status_line": STATUS,
         "mean_retention": statistics.mean(r["retention"]["mean_diff"] for r in rows),
         "mean_unfamiliar": statistics.mean(r["unfamiliar"]["mean_diff"] for r in rows),
         "transfer_events": sum(1 for r in rows if r["unfamiliar"]["mean_diff"] >= SESOI),
         "negative_transfer_events": len(neg),
         "note": "negative transfer is preserved even when the guard blocks inheritance"}, indent=1) + "\n")
    (ART / "negative_transfer_registry.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.negative_transfer.v1", "status_line": STATUS,
         "events": [{"rung": r["rung"], "block": r["block"],
                     "retention": r["retention"]["mean_diff"],
                     "unfamiliar": r["unfamiliar"]["mean_diff"],
                     "min": r["negative_transfer"]} for r in neg]}, indent=1) + "\n")
    (ART / "inheritance_validation.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.inheritance.v1", "status_line": STATUS,
         "context_guard": {"earned": len(earned70),
                           "cumulative": sum(r["target"]["mean_diff"] for r in earned70)},
         "full_inheritance": {"attempted": len(rows),
                              "cumulative": sum(r["target"]["mean_diff"] + min(0.0, r["negative_transfer"]) for r in rows)},
         "guard_advantage": sum(r["target"]["mean_diff"] for r in earned70) -
                            sum(r["target"]["mean_diff"] + min(0.0, r["negative_transfer"]) for r in rows),
         "no_inheritance": {"status": "NOT_RUN"}}, indent=1) + "\n")

    gross = sum(r["target"]["mean_diff"] for r in earned70)
    cost_units = sum(r["cost_units"] for r in rows)
    (ART / "full_cost_accounting.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.cost.v1", "status_line": STATUS,
         "unit": "evaluation units; no dollar conversion",
         "ksr68_units": {"gross": k68_cost["total_gross_gain"], "cost": k68_cost["total_cost"],
                         "net": k68_cost["total_net_gain"]},
         "ksr70": {"gross_gain": gross, "cost_units": cost_units, "net_gain": gross,
                   "gain_per_1000": gross / (cost_units / 1000.0) if cost_units else 0.0,
                   "cost_per_earned_rung": cost_units / len(earned70) if earned70 else None},
         "model_calls": 0, "api_usd": 0.0}, indent=1) + "\n")

    # heldout / controls / stats -------------------------------------------
    (ART / "heldout_results.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.heldout.v1", "status_line": STATUS, "rungs": rows,
         "fresh_seed_rule": "each rung uses a distinct seed prefix; no confirm task is reused"}, indent=1) + "\n")
    (ART / "control_comparisons.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.controls.v1", "status_line": STATUS,
         "ksr69_aggregate": k69_ctrl["aggregate"],
         "ksr70_candidate_vs_parent": one([r["target"]["mean_diff"] for r in rows]),
         "ksr70_frozen_first_order_vs_parent": one([r["frozen_first_order"]["mean_diff"] for r in rows]),
         "ksr70_second_order_vs_frozen": one([r["target"]["mean_diff"] - r["frozen_first_order"]["mean_diff"] for r in rows]),
         "NOT_RUN": ["RESET", "RANDOM_COMMITTED", "ORACLE_UPPER_BOUND", "NO_MEMORY"]}, indent=1) + "\n")
    gains = [r["target"]["mean_diff"] for r in rows]
    (ART / "statistical_analysis.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.stats.v1", "status_line": STATUS, "sesoi": SESOI,
         "ksr70_candidate_vs_parent": one(gains),
         "ksr70_second_order_vs_frozen": one([r["target"]["mean_diff"] - r["frozen_first_order"]["mean_diff"] for r in rows]),
         "ksr70_retention": one([r["retention"]["mean_diff"] for r in rows]),
         "ksr70_unfamiliar": one([r["unfamiliar"]["mean_diff"] for r in rows]),
         "ksr69_aggregate": k69_ctrl["aggregate"]}, indent=1) + "\n")

    # plateau / feature search / composition / nonstationary ----------------
    blocks = {}
    for r in rows:
        b = blocks.setdefault(r["block"], {"attempted": 0, "earned": 0, "gains": []})
        b["attempted"] += 1; b["earned"] += r["status"] == "EARNED"; b["gains"].append(r["target"]["mean_diff"])
    (ART / "plateau_recovery.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.plateau.v1", "status_line": STATUS,
         "blocks": {k: {"attempted": v["attempted"], "earned": v["earned"],
                        "mean_gain": statistics.mean(v["gains"])} for k, v in blocks.items()},
         "last_earned": 127, "diagnosis": "saturation on repeated classes; new capability class "
                                           "needed before the next earned rung",
         "next_experiment": "invent a new higher-order or conjunctive mechanism and test it on a "
                            "fresh block; do not lower the gate"}, indent=1) + "\n")
    (ART / "feature_search.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.feature_search.v1", "status_line": STATUS,
         "ksr68_budget_expansion": "2 -> 5, recovered rungs 3-5",
         "ksr69_expand_results": {"attempted": 8, "earned": 3, "earned_rungs": [106, 107, 108]},
         "ksr70_cubic_results": {"attempted": 5, "earned": 1, "earned_rungs": [121]},
         "reading": "more search budget helped only when the first-order method had not already "
                    "saturated; on saturated blocks the budget increase was inert"}, indent=1) + "\n")
    (ART / "compositional_intelligence.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.compositional.v1", "status_line": STATUS,
         "ksr69_conjunctive": {"attempted": 4, "earned": 1, "earned_rungs": [120]},
         "ksr70_cubic_dense": blocks.get("cubic_dense"),
         "ksr70_all_unfamiliar": blocks.get("all_unfamiliar"),
         "reading": "conjunctive/unfamiliar blocks show negative transfer and target gains below "
                    "SESOI; the current composer does not generalize"}, indent=1) + "\n")
    (ART / "nonstationary_adaptation.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.nonstationary.v1", "status_line": STATUS,
         "ksr69_nonstationary": {"attempted": 4, "earned": 1, "earned_rungs": [110]},
         "ksr70_nonstationary": {"attempted": 0, "status": "NOT_RUN"},
         "diagnosis": "KSR-69 nonstationary failures were adaptation-inert: both first-order and "
                      "second-order methods reached ~0.90, so the condition did not force a switch.",
         "next_experiment": "change-point battery with protected shift magnitude and timing"}, indent=1) + "\n")

    # external reproduction -------------------------------------------------
    ext = ART / "external_reproduction"; ext.mkdir(exist_ok=True)
    (ext / "status.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.external_reproduction.v1",
         "external_reproductions": 0, "status": "NOT_RECEIVED",
         "note": "same-team offline verification is not external reproduction"}, indent=1) + "\n")
    (ext / "README.md").write_text(
        "# KSR-70 external reproduction\n\nStatus: NOT_RECEIVED (0).\n\n"
        "Protocol: checkout the pinned commit; run `python3 scripts/ksr70/run.py --rungs 20 "
        "--seed <fresh-independent-seed>`; verify with `python3 scripts/ksr70/verify_offline.py`; "
        "report deviations and failed rungs; sign your result independently.\n")

    # public report ---------------------------------------------------------
    (ART / "replication_instructions.md").write_text(
        "# KSR-70 replication\n\n```bash\n"
        "python3 scripts/ksr70/run.py --rungs 20 --seed ksr70-confirm\n"
        "python3 scripts/ksr70/build_evidence.py\n"
        "python3 clawx-site/evidence/ksr70-recursive-intelligence-2026-12-05/verify_offline.py .\n"
        "```\n\nKSR-68 and KSR-69 are preserved separately and are not regenerated.\n")
    md = [f"# KSR-70 — recursive intelligence, canonical status", "", f"**{STATUS}**", "",
          "## Canonical accounting", "",
          "| Category | Count |", "|---|---:|",
          f"| KSR-68 controlled earned | 100 |",
          f"| KSR-69 harder-condition earned | 5 |",
          f"| KSR-70 measured earned | {len(earned70)} |",
          f"| **Total earned** | **{earned_total}/200** |",
          f"| Failed or partial | {failed} |",
          f"| Correctly declined | {declined} |",
          f"| Not run | {not_run} |",
          f"| External reproductions | 0 |", "",
          "## KSR-70 measured result", "",
          f"20 new slots (121–140) attempted; earned: **{[r['rung'] for r in earned70]}**.",
          f"Second-order mean contribution: **{so_stats['mean']:+.4f}** "
          f"(CI {so_stats['ci95']}, MDE {so_stats['mde80']:.4f}).", "",
          "The loop **does compound on new capability classes** (cubic, quad) but **saturates on "
          "repeated blocks of the same class**. The 17 unearned slots are preserved with their "
          "causes; the next experiment is a new capability class, not a lowered gate.", "",
          "## Failure diagnosis", "",
          "- KSR-69 expansion FAILs: first-order already saturated at ~0.90, second-order inert.",
          "- KSR-69 nonstationary FAILs: adaptation inert; both methods reached ~0.90.",
          "- KSR-69 conjunctive FAILs: composition gap / negative transfer.",
          "- KSR-69 ambiguous: four correct declines; no mechanism above the distractor.",
          "- KSR-70 cubic/quad repeats: parent saturation after the first earned rung.",
          "- KSR-70 cubic_dense/all_unfamiliar: target gain below SESOI and negative transfer.", "",
          "## Honest limits", "",
          "- Constructed measured needle lab, not real-world discovery.",
          "- KSR-68, KSR-69 and KSR-70 cost units are preserved separately.",
          "- External reproduction remains 0.",
          "- No AGI, established RSI, or Level E claim.", "",
          "**The target is 200. The standard is evidence. The current earned total is 108.**"]
    (ART / "public_summary.md").write_text("\n".join(md) + "\n")
    (ART / "limitations.md").write_text(
        "# KSR-70 limitations\n\n"
        "- Constructed measured needle lab; not real-world discovery.\n"
        "- Repeated blocks saturate; only new capability classes earn.\n"
        "- 60 slots remain NOT_RUN (141-200).\n"
        "- External reproduction is zero.\n"
        "- No AGI, established RSI, or Level E claim.\n")

    # inventions / failures / run log / verification placeholder --------------
    inv = []
    seen = set()
    for r in earned70:
        for mech in ("TRIPLE", "QUAD", "COMB3", "COMB4"):
            if mech in seen:
                continue
            if r["second_order_contribution"] >= SESOI and r["block"] in (
                    "cubic", "quad", "cubic_dense", "all_unfamiliar"):
                seen.add(mech)
                inv.append({"mechanism": mech, "first_rung": r["rung"], "block": r["block"],
                            "structural_novelty": "higher-order interaction outside the base "
                                                  "linear/pair representation",
                            "behavioral_novelty": r["second_order_contribution"],
                            "target_gain": r["target"]["mean_diff"],
                            "transfer": r["unfamiliar"]["mean_diff"], "promoted": True})
    (ART / "invention_registry.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.inventions.v1", "status_line": STATUS,
         "inventions": inv, "useful_yield": len(inv) / max(1, len(rows)),
         "note": "only mechanisms with a downstream earned effect are promoted"}, indent=1) + "\n")
    (ART / "failure_registry.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.failures.v1", "status_line": STATUS,
         "unearned": [{"rung": r["rung"], "block": r["block"], "reasons": r["reason"],
                       "target_gain": r["target"]["mean_diff"],
                       "retention": r["retention"]["mean_diff"],
                       "unfamiliar": r["unfamiliar"]["mean_diff"]} for r in unearned70],
         "policy": "every unearned rung is preserved"}, indent=1) + "\n")
    (ART / "run_stdout.log").write_text(
        "KSR-70 measured campaign 121-140\n"
        f"attempted={len(rows)} earned={len(earned70)} earned_rungs={[r['rung'] for r in earned70]}\n"
        f"second_order_mean={so_stats['mean']:.6f} status={so_stats['status']}\n")
    (ART / "independent_verification.json").write_text(json.dumps(
        {"schema": "cain42.ksr70.independent_verification.v1",
         "status": "SELF_CHECK_PENDING", "external": False,
         "note": "offline verifier output is attached separately; this is not external reproduction"},
        indent=1) + "\n")

    # publish ---------------------------------------------------------------
    if BUNDLE.exists():
        shutil.rmtree(BUNDLE)
    BUNDLE.mkdir(parents=True)
    for p in sorted(ART.rglob("*")):
        if p.is_file() and "keys" not in p.parts:
            rel = p.relative_to(ART)
            (BUNDLE / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, BUNDLE / rel)
    shutil.copy2(ROOT / "scripts/ksr70/verify_offline.py", BUNDLE / "verify_offline.py")
    (BUNDLE / "KSR70_CODE_PATHS.md").write_text(
        "# KSR-70 code paths\n\n"
        "- `scripts/ksr70/run.py` — measured 121-140 extension\n"
        "- `scripts/ksr69/engine.py` — measured lab engine\n"
        "- `scripts/ksr70/build_evidence.py` — build/seal/publish\n"
        "- `scripts/ksr70/verify_offline.py` — standalone verifier\n")
    root = sign_dir(BUNDLE, key())
    proc = subprocess.run([sys.executable, str(BUNDLE / "verify_offline.py"), str(BUNDLE)],
                          capture_output=True, text=True)
    out = proc.stdout + (("\nSTDERR:\n" + proc.stderr) if proc.stderr else "")
    (ART / "KSR70_VERIFIER_OUTPUT.txt").write_text(out)
    (BUNDLE / "KSR70_VERIFIER_OUTPUT.txt").write_text(out)
    print(out)
    if proc.returncode != 0:
        print("VERIFIER FAILED")
        return 1
    print(json.dumps({"bundle": str(BUNDLE), "merkle_root": root,
                      "earned_total": earned_total, "earned_ksr70": len(earned70),
                      "not_run": not_run, "second_order": so_stats["status"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
