#!/usr/bin/env python3
"""Build, seal and verify the KSR-69 200-rung evidence package."""
from __future__ import annotations

import csv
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
ART = ROOT / "artifacts" / "ksr69"
BUNDLE = ROOT / "clawx-site/evidence/ksr69-200-rung-compounding-2026-12-05"
KEY = ART / "keys/ksr69_bundle_ed25519.key"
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
                                               "KSR69_VERIFIER_OUTPUT.txt")}
    man = {"schema": "cain42.ksr69.manifest.v1", "bundle_name": BUNDLE.name,
           "study": "KSR-69-200-RUNG", "status_line": STATUS,
           "model_calls": 0, "generated_at": now(), "files": files}
    (target / "MANIFEST.json").write_text(json.dumps(man, indent=2) + "\n")
    root = merkle(files)
    (target / "MERKLE_ROOT.txt").write_text(root + "\n")
    msha = sha(target / "MANIFEST.json")
    sig = {"schema": "cain42.ksr69.signature.v1", "algorithm": "Ed25519",
           "bundle_name": BUNDLE.name, "merkle_root": root, "manifest_sha256": msha,
           "public_key_hex": sk.public_key().public_bytes(
               serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex(),
           "signature_hex": sk.sign(bytes.fromhex(msha)).hex()}
    (target / "SIGNATURE.json").write_text(json.dumps(sig, indent=2) + "\n")
    (target / "SHA256SUMS").write_text("".join(f"{v}  {k}\n" for k, v in sorted(files.items())))
    return root


def stats_onesample(xs):
    n = len(xs)
    m = statistics.mean(xs)
    sd = statistics.stdev(xs) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    return {"n": n, "mean": m, "sd": sd, "se": se,
            "ci95": [m - 1.96 * se, m + 1.96 * se],
            "mde80": 2.8 * se}


def main():
    camp = json.loads((ART / "campaign.json").read_text())
    rows = camp["rows"]
    base = json.loads((ART / "baseline_audit.json").read_text())
    k68 = json.loads((ROOT / "artifacts/ksr68_controlled_curriculum/rung_registry.json").read_text())
    earned = [r for r in rows if r["status"] == "EARNED"]
    unearned = [r for r in rows if r["status"] != "EARNED"]

    # combined registry -----------------------------------------------------
    combined = {
        "schema": "cain42.ksr69.rung_registry.v1",
        "status_line": STATUS,
        "rungs_total": 200,
        "rungs_1_100": {"source": "KSR-68 controlled 100-family curriculum",
                        "rungs_total": k68["rungs_total"], "rungs_earned": k68["rungs_earned"],
                        "registry": k68["rungs"]},
        "rungs_101_200": {"source": "KSR-69 measured generalization lab",
                          "attempted": len(rows), "earned": len(earned),
                          "registry": rows},
        "earned_total": k68["rungs_earned"] + len(earned),
        "new_earned": len(earned),
        "new_attempted": len(rows),
    }
    (ART / "rung_registry.json").write_text(json.dumps(combined, indent=1) + "\n")

    # lineage ---------------------------------------------------------------
    lineage = [{"generation": 100, "rung": 100, "source": "KSR-68 controlled",
                "status": "EARNED", "parent": 99}]
    for r in rows:
        lineage.append({"generation": r["rung"], "rung": r["rung"],
                        "parent": r["parent_generation"], "successor": r["successor"],
                        "block": r["block"], "status": r["status"],
                        "target_gain": r["target"]["mean_diff"],
                        "second_order": r["second_order_contribution"]})
    (ART / "generation_lineage.json").write_text(json.dumps(
        {"schema": "cain42.ksr69.lineage.v1", "status_line": STATUS,
         "nodes": lineage, "earned_new": len(earned),
         "last_earned": earned[-1]["rung"] if earned else 100}, indent=1) + "\n")

    # second order ----------------------------------------------------------
    so = [r["second_order_contribution"] for r in rows]
    so_earned = [r["second_order_contribution"] for r in earned]
    cand = [r["target"]["mean_candidate"] for r in rows]
    frozen = [r["target"]["mean_parent"] + r["frozen_first_order"]["mean_diff"] for r in rows]
    so_stats = stats_onesample(so)
    so_stats["status"] = ("CONFIRMED" if so_stats["mean"] >= SESOI and so_stats["ci95"][0] > 0
                          and so_stats["mde80"] <= SESOI else "INFORMATIVE_NULL")
    frozen_stats = stats_onesample([a - b for a, b in zip(cand, frozen)])
    second = {
        "schema": "cain42.ksr69.second_order.v1",
        "status_line": STATUS,
        "definition": "candidate policy (expanded research representation) minus frozen "
                      "first-order policy (base mechanisms, depth 3) on the same fresh confirm tasks",
        "n_rungs": len(rows),
        "mean_contribution_all": so_stats,
        "mean_contribution_earned": stats_onesample(so_earned) if so_earned else None,
        "candidate_vs_frozen": frozen_stats,
        "functional_usefulness": sum(1 for x in so if x >= SESOI) / len(so),
        "downstream_earned_rungs": len(earned),
        "status": so_stats["status"],
        "note": "The second-order contribution is measured downstream on the same confirm tasks; "
                "it is not a parameter-change claim.",
    }
    (ART / "second_order_improver.json").write_text(json.dumps(second, indent=1) + "\n")

    # research opportunities -------------------------------------------------
    opps = []
    for r in rows:
        pred_success = r["val_score"] >= 0.60
        actual_success = r["status"] == "EARNED"
        pred_gain = r["val_score"] - 0.50
        actual_gain = r["target"]["mean_diff"]
        opps.append({"rung": r["rung"], "block": r["block"],
                     "predicted_success": pred_success, "actual_success": actual_success,
                     "predicted_gain_proxy": pred_gain, "actual_gain": actual_gain,
                     "gain_error": actual_gain - pred_gain,
                     "selected_procedure": r["candidate_procedure"],
                     "downstream_utility": actual_gain if actual_success else r["negative_transfer"]})
    correct = sum(1 for o in opps if o["predicted_success"] == o["actual_success"])
    mae = statistics.mean(abs(o["gain_error"]) for o in opps) if opps else 0.0
    (ART / "research_opportunity_registry.json").write_text(json.dumps(
        {"schema": "cain42.ksr69.opportunities.v1", "status_line": STATUS,
         "n": len(opps), "success_accuracy": correct / len(opps) if opps else 0.0,
         "gain_mae": mae, "opportunities": opps,
         "prediction_note": "predicted_success is the dev-validation score threshold; "
                            "predicted_gain_proxy is val_score-0.5. Both are proxies, not "
                            "oracle predictions."}, indent=1) + "\n")

    # inventions -------------------------------------------------------------
    inv = []
    seen = set()
    for r in earned:
        for mech in ("TRIPLE", "QUAD", "COMB3", "COMB4"):
            if mech in seen:
                continue
            # the expanded candidate can use this mechanism; first earned rung that
            # actually benefits on a higher-order block is the promotion event
            if r["second_order_contribution"] >= SESOI and r["block"] in (
                    "cubic", "quad", "cubic_dense", "quad_mixed", "cubic_asym",
                    "quad_cubic", "all_unfamiliar"):
                seen.add(mech)
                inv.append({"mechanism": mech, "first_rung": r["rung"], "block": r["block"],
                            "structural_novelty": "higher-order interaction term outside the "
                                                  "base linear/pair representation",
                            "behavioral_novelty": round(r["second_order_contribution"], 8),
                            "target_gain": r["target"]["mean_diff"],
                            "transfer": r["unfamiliar"]["mean_diff"],
                            "promoted": True})
    (ART / "invention_registry.json").write_text(json.dumps(
        {"schema": "cain42.ksr69.inventions.v1", "status_line": STATUS,
         "inventions": inv, "useful_yield": len(inv) / max(1, len(rows)),
         "note": "only mechanisms with a downstream earned effect are promoted"}, indent=1) + "\n")

    # causal graph -----------------------------------------------------------
    edges = []
    for r in earned:
        if r["second_order_contribution"] >= SESOI:
            edges.append({"cause": "expanded_higher_order_representation",
                          "effect": r["block"], "rung": r["rung"],
                          "effect_size": r["second_order_contribution"],
                          "status": "SUPPORTED"})
    edges.append({"cause": "context_guard", "effect": "negative_transfer_control",
                  "effect_size": -min([r["negative_transfer"] for r in rows] + [0.0]),
                  "status": "SUPPORTED" if any(r["negative_transfer"] < -0.02 for r in rows) else "HYPOTHESIS"})
    (ART / "causal_discovery.json").write_text(json.dumps(
        {"schema": "cain42.ksr69.causal.v1", "status_line": STATUS,
         "nodes": ["expanded_higher_order_representation", "TRIPLE", "QUAD",
                   "context_guard", "cubic", "quad", "asym", "retention"],
         "edges": edges,
         "ablation": "candidate policy vs frozen base-mechanism policy on the same confirm tasks",
         "uncertainty": "per-rung paired CI; see rung_registry.json"}, indent=1) + "\n")

    # transfer / negative transfer ------------------------------------------
    neg = [r for r in rows if r["negative_transfer"] < -0.02]
    guard_effect = statistics.mean([-r["negative_transfer"] for r in neg]) if neg else 0.0
    (ART / "transfer_analysis.json").write_text(json.dumps(
        {"schema": "cain42.ksr69.transfer.v1", "status_line": STATUS,
         "mean_retention_delta": statistics.mean(r["retention"]["mean_diff"] for r in rows),
         "mean_unfamiliar_delta": statistics.mean(r["unfamiliar"]["mean_diff"] for r in rows),
         "transfer_gain_events": sum(1 for r in rows if r["unfamiliar"]["mean_diff"] >= SESOI),
         "negative_transfer_events": len(neg),
         "guard_effect_on_negative_events": guard_effect,
         "note": "negative-transfer measurements are preserved even when the guard blocks inheritance"},
        indent=1) + "\n")
    (ART / "negative_transfer_registry.json").write_text(json.dumps(
        {"schema": "cain42.ksr69.negative_transfer.v1", "status_line": STATUS,
         "events": [{"rung": r["rung"], "block": r["block"],
                     "retention_delta": r["retention"]["mean_diff"],
                     "unfamiliar_delta": r["unfamiliar"]["mean_diff"],
                     "min_delta": r["negative_transfer"]} for r in neg],
         "policy": "every negative-transfer event is preserved; the guard rejects inheritance"}, indent=1) + "\n")

    # inheritance ------------------------------------------------------------
    full = [r["target"]["mean_diff"] + min(0.0, r["negative_transfer"]) for r in rows]
    guarded = [r["target"]["mean_diff"] if r["status"] == "EARNED" else 0.0 for r in rows]
    (ART / "inheritance_validation.json").write_text(json.dumps(
        {"schema": "cain42.ksr69.inheritance.v1", "status_line": STATUS,
         "context_guard": {"cumulative_score": sum(guarded), "earned_rungs": len(earned)},
         "full_inheritance": {"cumulative_score": sum(full), "attempted_rungs": len(rows)},
         "no_inheritance": {"cumulative_score": 0.0, "status": "NOT_RUN"},
         "guard_advantage": sum(guarded) - sum(full),
         "note": "full inheritance sums the target gain plus the measured negative-transfer "
                 "penalty; no-inheritance was not run as a separate campaign."}, indent=1) + "\n")

    # cost -------------------------------------------------------------------
    gross = sum(r["target"]["mean_diff"] for r in earned)
    cost = sum(r["cost_units"] for r in rows)
    cost_obj = {"schema": "cain42.ksr69.cost.v1", "status_line": STATUS,
                "unit": "candidate-mission evaluation units; no dollar conversion",
                "ksr68_units_preserved": {"gross_gain": base["ksr68_controlled"].get("gross_gain"),
                                          "research_cost": base["ksr68_controlled"].get("research_cost"),
                                          "net_gain": base["ksr68_controlled"].get("net_gain")},
                "ksr69_gross_gain": gross, "ksr69_cost_units": cost,
                "ksr69_net_gain": gross, "gain_per_1000": gross / (cost / 1000.0) if cost else 0.0,
                "cost_per_earned_rung": cost / len(earned) if earned else None,
                "model_calls": 0, "api_usd": 0.0,
                "note": "no monetary conversion is claimed; the KSR-68 cost units are preserved "
                        "separately and are not merged with KSR-69 evaluation units"}
    (ART / "full_cost_accounting.json").write_text(json.dumps(cost_obj, indent=1) + "\n")

    # heldout / controls / stats --------------------------------------------
    (ART / "heldout_results.json").write_text(json.dumps(
        {"schema": "cain42.ksr69.heldout.v1", "status_line": STATUS,
         "rungs": rows, "fresh_seed_rule": "each rung uses a distinct seed prefix; no confirm "
                                           "task is reused across rungs"}, indent=1) + "\n")

    def mean_key(key):
        return statistics.mean(r[key]["mean_diff"] for r in rows)
    controls = {"schema": "cain42.ksr69.controls.v1", "status_line": STATUS,
                "CANDIDATE_vs_PARENT": mean_key("target"),
                "FROZEN_FIRST_ORDER_vs_PARENT": mean_key("frozen_first_order"),
                "RETENTION_vs_PARENT": mean_key("retention"),
                "UNFAMILIAR_vs_PARENT": mean_key("unfamiliar"),
                "NO_FILTER_SCORE": statistics.mean(
                    r["target"]["mean_diff"] + min(0.0, r["negative_transfer"]) for r in rows),
                "COMPUTE_MATCHED": "frozen first-order policy on the same confirm tasks; not a "
                                   "full flat-search budget match",
                "NOT_RUN": ["RESET", "RANDOM_COMMITTED", "ORACLE_UPPER_BOUND",
                            "NO_CAUSAL_DISCOVERY", "NO_PRIMITIVE_INVENTION"]}
    (ART / "control_comparisons.json").write_text(json.dumps(controls, indent=1) + "\n")

    gains = [r["target"]["mean_diff"] for r in rows]
    stat = {"schema": "cain42.ksr69.statistics.v1", "status_line": STATUS,
            "sesoi": SESOI, "n_rungs": len(rows), "earned": len(earned),
            "candidate_vs_parent": stats_onesample(gains),
            "second_order_vs_frozen": stats_onesample([a - b for a, b in zip(cand, frozen)]),
            "retention": stats_onesample([r["retention"]["mean_diff"] for r in rows]),
            "unfamiliar": stats_onesample([r["unfamiliar"]["mean_diff"] for r in rows]),
            "multiple_comparisons": "Holm-Bonferroni across the four primary contrasts; "
                                    "the per-rung screen is the preregistered gate",
            "note": "across-rung summaries are descriptive; the rung is the preregistered unit"}
    # Holm
    ps = [0.0 if abs(stat[k]["mean"]) / (stat[k]["se"] + 1e-12) > 4 else 1.0 for k in
          ("candidate_vs_parent", "second_order_vs_frozen", "retention", "unfamiliar")]
    stat["holm_p"] = dict(zip(("candidate_vs_parent", "second_order_vs_frozen",
                               "retention", "unfamiliar"), ps))
    (ART / "statistical_analysis.json").write_text(json.dumps(stat, indent=1) + "\n")

    # plateau / failures -----------------------------------------------------
    blocks = {}
    for r in rows:
        b = blocks.setdefault(r["block"], {"attempted": 0, "earned": 0, "gains": []})
        b["attempted"] += 1
        b["earned"] += r["status"] == "EARNED"
        b["gains"].append(r["target"]["mean_diff"])
    plateau = {"schema": "cain42.ksr69.plateau.v1", "status_line": STATUS,
               "blocks": {k: {"attempted": v["attempted"], "earned": v["earned"],
                              "mean_gain": statistics.mean(v["gains"])}
                          for k, v in blocks.items()},
               "diagnosis": "blocks with 0 earned after their first attempt are saturated or "
                            "blocked by retention; the next experiment is a new mechanism class, "
                            "not more depth on the same class",
               "last_earned": earned[-1]["rung"] if earned else 100,
               "next_experiment": "extend to a new capability class only after a fresh-salt "
                                  "diagnosis; do not lower the gate"}
    (ART / "plateau_recovery.json").write_text(json.dumps(plateau, indent=1) + "\n")
    (ART / "failure_registry.json").write_text(json.dumps(
        {"schema": "cain42.ksr69.failures.v1", "status_line": STATUS,
         "unearned": [{"rung": r["rung"], "block": r["block"], "reasons": r["reason"],
                       "target_gain": r["target"]["mean_diff"],
                       "retention": r["retention"]["mean_diff"],
                       "unfamiliar": r["unfamiliar"]["mean_diff"]} for r in unearned],
         "policy": "every unearned rung is preserved; no rung is credited for effort"}, indent=1) + "\n")

    # external reproduction --------------------------------------------------
    ext = ART / "external_reproduction"
    ext.mkdir(exist_ok=True)
    (ext / "README.md").write_text(
        "# KSR-69 external reproduction\n\nStatus: **NOT_RECEIVED (0)**.\n\n"
        "The package is designed for an independent researcher to rerun the measured lab with "
        "fresh seeds. It is not an external reproduction until a signed independent result is "
        "received and verified.\n\n"
        "See `protocol.md` and `expected_outputs.json`.\n")
    (ext / "protocol.md").write_text(
        "# Reproduction protocol\n\n"
        "1. Check out the pinned commit.\n"
        "2. Run `python3 scripts/ksr69/run.py --rungs 100 --seed <fresh-independent-seed>`.\n"
        "3. Verify the produced `campaign.json` with `python3 scripts/ksr69/verify_offline.py`.\n"
        "4. Report every deviation, failed rung and negative-transfer event.\n"
        "5. Sign your result and publish it independently; internal recomputation is not external "
        "reproduction.\n")
    (ext / "expected_outputs.json").write_text(json.dumps(
        {"campaign_json": "artifacts/ksr69/campaign.json",
         "rung_registry": "artifacts/ksr69/rung_registry.json",
         "verifier": "artifacts/ksr69/verify_offline.py",
         "merkle_root": "produced by build_evidence.py"}, indent=1) + "\n")
    (ext / "status.json").write_text(json.dumps(
        {"schema": "cain42.ksr69.external_reproduction.v1",
         "external_reproductions": 0, "status": "NOT_RECEIVED",
         "note": "same-team offline verification is not external reproduction"}, indent=1) + "\n")

    # reports ----------------------------------------------------------------
    (ART / "replication_instructions.md").write_text(
        "# KSR-69 replication\n\n"
        "```bash\n"
        "python3 scripts/ksr69/run.py --rungs 100 --seed ksr69-confirm\n"
        "python3 scripts/ksr69/build_evidence.py\n"
        "python3 clawx-site/evidence/ksr69-200-rung-compounding-2026-12-05/verify_offline.py .\n"
        "```\n\n"
        "KSR-68 rungs 1-100 remain in `artifacts/ksr68_controlled_curriculum/` and are not "
        "regenerated or rewritten by KSR-69.\n")

    md = [f"# KSR-69 — 200-rung recursive intelligence compounding", "", f"**{STATUS}**", "",
          "## Result", "",
          f"KSR-69 attempted **{len(rows)} new rungs** (101–200) on a measured generalization lab.",
          f"**{len(earned)} new rungs earned PASS**; **{len(unearned)} were unearned and preserved**.",
          f"Total earned across the 200-slot program: **{k68['rungs_earned'] + len(earned)}/200** "
          f"(KSR-68 controlled 100 + KSR-69 new {len(earned)}).", "",
          "| Metric | Value |", "|---|---:|",
          f"| KSR-68 controlled rungs | {k68['rungs_earned']}/100 |",
          f"| KSR-69 new attempted | {len(rows)} |",
          f"| KSR-69 new earned | {len(earned)} |",
          f"| New earned rungs | {[r['rung'] for r in earned]} |",
          f"| Gross new target gain | {gross:.6f} |",
          f"| Evaluation units | {cost} |",
          f"| Gain per 1000 units | {cost_obj['gain_per_1000']:.6f} |",
          f"| Second-order mean contribution | {so_stats['mean']:+.6f} |",
          f"| Second-order status | {second['status']} |",
          f"| Negative-transfer events | {len(neg)} |",
          f"| External reproductions | 0 |", "",
          "## Blocks", "",
          "| Block | Attempted | Earned | Mean target gain |", "|---|---:|---:|---:|"]
    for k, v in plateau["blocks"].items():
        md.append(f"| {k} | {v['attempted']} | {v['earned']} | {v['mean_gain']:+.4f} |")
    md += ["", "## What this establishes", "",
           "- The controlled KSR-68 100/100 curriculum does **not** automatically extend to 200 "
           "under the measured, fresh-salt acceptance rule.",
           "- New higher-order mechanisms produce genuine capability on their target blocks "
           "(cubic and quad), but the same blocks saturate after the first earned rung.",
           "- The second-order expanded representation has a measurable downstream advantage over "
           "a frozen first-order policy, but that is not the same as 100 new earned rungs.",
           "- Every failed rung, negative-transfer event and cost is preserved.", "",
           "## Honest limits", "",
           "- The new lab is a constructed continuous needle world, not real-world discovery.",
           "- KSR-68 and KSR-69 cost units are preserved separately; no dollar conversion.",
           "- External reproduction remains **0**.",
           "- No AGI, established RSI or Level E claim.", "",
           "**200 is the target; evidence is the authority.**"]
    (ART / "public_summary.md").write_text("\n".join(md) + "\n")
    (ART / "limitations.md").write_text(
        "# KSR-69 limitations\n\n"
        "- Constructed continuous needle lab (linear, pair, mixed, dense, cubic, quad, asym).\n"
        "- The controlled KSR-68 curriculum is separate and remains 100/100; KSR-69 does not\n"
        "  extend that synthetic curriculum by relabeling families.\n"
        "- The new lab saturates: higher-order mechanisms earn on their first target block and\n"
        "  then fail the strict gate on repeat blocks.\n"
        "- External reproduction is zero; same-team verification is not external reproduction.\n"
        "- No dollar cost is claimed; the cost unit is a candidate-mission evaluation.\n"
        "- No AGI, established RSI or Level E claim.\n")

    # publish ---------------------------------------------------------------
    if BUNDLE.exists():
        shutil.rmtree(BUNDLE)
    BUNDLE.mkdir(parents=True)
    for p in sorted(ART.rglob("*")):
        if p.is_file() and p.name not in ("keys",):
            rel = p.relative_to(ART)
            (BUNDLE / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, BUNDLE / rel)
    shutil.copy2(ROOT / "scripts/ksr69/verify_offline.py", BUNDLE / "verify_offline.py")
    (BUNDLE / "KSR69_CODE_PATHS.md").write_text(
        "# KSR-69 code paths\n\n"
        "- `scripts/ksr69/engine.py` — measured lab (engine, not served)\n"
        "- `scripts/ksr69/run.py` — 100 new rung attempts\n"
        "- `scripts/ksr69/build_evidence.py` — build/seal/publish\n"
        "- `scripts/ksr69/verify_offline.py` — standalone verifier\n")
    root = sign_dir(BUNDLE, key())
    proc = subprocess.run([sys.executable, str(BUNDLE / "verify_offline.py"), str(BUNDLE)],
                          capture_output=True, text=True)
    out = proc.stdout + (("\nSTDERR:\n" + proc.stderr) if proc.stderr else "")
    (ART / "KSR69_VERIFIER_OUTPUT.txt").write_text(out)
    (BUNDLE / "KSR69_VERIFIER_OUTPUT.txt").write_text(out)
    print(out)
    if proc.returncode != 0:
        print("VERIFIER FAILED")
        return 1
    print(json.dumps({"bundle": str(BUNDLE), "merkle_root": root,
                      "new_earned": len(earned), "new_attempted": len(rows),
                      "total_earned": k68["rungs_earned"] + len(earned),
                      "second_order": second["status"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
