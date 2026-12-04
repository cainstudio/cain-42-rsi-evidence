#!/usr/bin/env python3
"""E340-P standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Recomputes every hypothesis and the verdict from the raw cells, checks the row chain, the
preregistration/freeze ordering, the salt commitments, the manifest, the designation and that no
engine source is published. Record-level: it validates the recorded rows and the decision rule.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ARMS = ("NAIVE", "VERIFY", "VERIFY_HALF", "VERIFY_SPOT5", "BUY_THEN_AUDIT",
        "VERIFY_FAMILY_AUDIT")
EX = {"E340P_MANIFEST.json", "E340P_SIGNED_BODY.json", "E340P_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E340P_OMEGA_SEAL.json",
      "E340P_TAMPER_RESULTS.json"}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(paths):
    leaves = sorted(sha(p.read_bytes()) for p in paths)
    if not leaves:
        return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0]


def _frac(n, d):
    return round(n / d, 6) if d else None


def summarize(rows):
    wrong = [r for r in rows if r["anchor"]["accepted"] and not r["anchor"]["correct"]]
    good = [r for r in rows if r["anchor"]["accepted"] and r["anchor"]["correct"]]
    out = {"cells": len(rows), "wrong_anchors": len(wrong), "correct_anchors": len(good)}

    def counts(arm):
        acc = [r for r in rows if r["arms"][arm]["accepted"]]
        dens = [r["arms"][arm]["denial1"] for r in acc if r["arms"][arm]["denial1"] is not None]
        return {
            "accepted": len(acc),
            "wrong_family": sum(1 for r in rows if r["arms"][arm]["wrong_family"]),
            "wrong_family_fraction": _frac(sum(1 for r in wrong if r["arms"][arm]["wrong_family"]), len(wrong)),
            "false_refusal_fraction": _frac(sum(1 for r in good if r["arms"][arm]["false_refusal"]), len(good)),
            "total_pre_cost": sum(r["arms"][arm]["pre_cost"] for r in rows),
            "total_post_cost": sum(r["arms"][arm]["post_cost"] for r in rows),
            "total_labels": sum(r["arms"][arm]["total_labels"] for r in rows),
            "mean_total_labels": _frac(sum(r["arms"][arm]["total_labels"] for r in rows), len(rows)),
            "purchase_labels_spent": sum(r["purchase"]["extra_labels"] for r in rows
                                         if r["arms"][arm]["bought"]),
            "families_for_true_rules": sum(1 for r in good if r["arms"][arm]["accepted"]),
            "families_for_false_rules": sum(1 for r in rows if r["arms"][arm]["wrong_family"]),
            "mean_denial1": _frac(sum(dens), len(dens)),
        }

    out["arms"] = {arm: counts(arm) for arm in ARMS}
    out["two_decoy_naive_wrong_fraction"] = _frac(
        sum(1 for r in rows if r["p1"] == "two_decoy3" and r["arms"]["NAIVE"]["wrong_family"]),
        sum(1 for r in rows if r["p1"] == "two_decoy3"))
    naive = out["arms"]["NAIVE"]["total_labels"]
    verify = out["arms"]["VERIFY"]["total_labels"]
    bta = out["arms"]["BUY_THEN_AUDIT"]["total_labels"]
    vfa = out["arms"]["VERIFY_FAMILY_AUDIT"]["total_labels"]
    out["economics"] = {
        "naive_total_labels": naive,
        "verify_total_labels": verify,
        "buy_then_audit_total_labels": bta,
        "verify_family_audit_total_labels": vfa,
        "verify_net_saving": naive - verify,
        "ordering_price": bta - verify,
        "family_audit_price": vfa - verify,
    }
    return out


def h1_rep(s):
    return (s["two_decoy_naive_wrong_fraction"] or 0) >= 0.95


def h2_rep(s):
    return (s["arms"]["VERIFY"]["wrong_family"] == 0
            and (s["arms"]["VERIFY"]["false_refusal_fraction"] or 0) <= 0.05)


def h3_rep(s):
    return (s["arms"]["BUY_THEN_AUDIT"]["wrong_family"] == 0
            and s["economics"]["ordering_price"] >= 500)


def h5_rep(s):
    return s["economics"]["verify_net_saving"] > 0


def decide(s, rep):
    H = {
        "H1_hazard": "SUPPORTED" if h1_rep(s) else "NOT_SUPPORTED",
        "H2_pipeline_exact": "SUPPORTED" if h2_rep(s) else "NOT_SUPPORTED",
        "H3_order_matters": "SUPPORTED" if (s["arms"]["BUY_THEN_AUDIT"]["wrong_family"] == 0
                                            and s["economics"]["ordering_price"] >= 1000) else "NOT_SUPPORTED",
        "H4_partial_unsound": "SUPPORTED" if s["arms"]["VERIFY_SPOT5"]["wrong_family"] > 0 else "NOT_SUPPORTED",
        "H5_self_funding": "SUPPORTED" if s["economics"]["verify_net_saving"] > 0 else "NOT_SUPPORTED",
        "H6_replication": ("SUPPORTED" if (h1_rep(rep) and h2_rep(rep) and h3_rep(rep)
                                           and h5_rep(rep)) else "NOT_SUPPORTED"),
        "H7_external_review": "BLOCKED",
    }
    verdict = ("END_TO_END_PIPELINE_EXACT"
               if all(H[k] == "SUPPORTED" for k in H if k != "H7_external_review")
               else "NOT_SUPPORTED")
    return H, verdict


def chain_ok(chain):
    prev = "0" * 64
    for i, x in enumerate(chain):
        if x["i"] != i or x["prev"] != prev:
            return False
        prev = x["hash"]
    return True


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []

    def ck(name, cond):
        checks.append((name, bool(cond)))

    man = json.loads((d / "E340P_MANIFEST.json").read_text())
    pre = json.loads((d / "E340P_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E340P_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((d / "E340P_RUN_REPORT.json").read_text())
    salt = json.loads((d / "E340P_SALT_REVEALED.json").read_text())
    acc = json.loads((d / "E340P_ACCEPTANCE_REGISTRY.json").read_text())
    dev = json.loads((d / "E340P_DEVIATIONS.json").read_text())
    ext = json.loads((d / "E340P_EXTERNAL_REVIEW_STATUS.json").read_text())
    report_md = (d / "E340P_FINAL_REPORT.md").read_text()

    ck("manifest schema", man.get("schema") == "cain42.e340p.manifest.v1")
    ck("evolution", man.get("evolution") == "E340-P" and rep.get("evolution") == "E340-P")
    ck("status", man.get("status") == S and rep.get("status") == S)
    ck("designation", pre.get("evolution") == "E340-P" and "E340-P" in (pre.get("designation") or ""))
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("manifest files", set(man["files"]) == {str(p.relative_to(d)) for p in files})
    ck("manifest hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(d))]
                              for p in files))
    ck("merkle", man["merkle_root"] == merkle(files))
    ck("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = json.loads((d / "E340P_SIGNED_BODY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon(body))
    ck("signature", True)
    ck("signed body binds merkle", body["merkle_root"] == man["merkle_root"])

    ck("prereg freeze", sha((d / "E340P_PREREGISTRATION.json").read_bytes())
       == frz["preregistration_sha256"] == rep["preregistration_sha256"])
    ck("freeze precedes run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(v)) == pre["salt_commitment_sha256"][k]
                               for k, v in salt["salts"].items()))
    ck("salt revealed after run", salt["revealed_at"] >= rep["generated_at"])

    leak = [p.name for p in d.rglob("*") if p.is_file() and p.name in
            ("run.py", "verify.py", "build_seq.py", "learner.py", "world.py", "grammar.py",
             "certificate.py", "oracles.py", "family.py")]
    ck("source withheld", not leak)
    ck("no engine leak text", not any("from cain.cain2027" in p.read_text(errors="ignore")
                                      for p in d.rglob("*.py")
                                      if p.name != "verify_e340p_offline.py"))

    sets = rep["sets"]
    prow, rrow = sets["primary"]["rows"], sets["replication"]["rows"]
    allr = prow + rrow
    ck("cells", len(allr) == 96 and len(prow) == 48 and len(rrow) == 48)
    ck("cell schema", all(set(r) >= {"p1", "anchor", "purchase", "arms"} for r in allr))
    ck("arms complete", all(all(a in r["arms"] for a in ARMS) for r in allr))
    sp, sr, sa = summarize(prow), summarize(rrow), summarize(allr)
    ck("summary primary", sp == rep["summaries"]["primary"])
    ck("summary replication", sr == rep["summaries"]["replication"])
    ck("summary all", sa == rep["summaries"]["all"])
    H, verdict = decide(sa, sr)
    ck("verdict", verdict == rep["verdict"])
    ck("hypotheses", all(H[k] == rep["hypotheses"][k]["verdict"]
                         for k in H if k != "H7_external_review"))
    ck("wrong anchor count", sa["wrong_anchors"] == 32 and sa["correct_anchors"] == 64)
    expected_finding = {
        "cells": sa["cells"], "wrong_anchors": sa["wrong_anchors"],
        "correct_anchors": sa["correct_anchors"],
        "naive_wrong_families": sa["arms"]["NAIVE"]["wrong_family"],
        "naive_wrong_fraction": sa["two_decoy_naive_wrong_fraction"],
        "verify_wrong_families": sa["arms"]["VERIFY"]["wrong_family"],
        "verify_false_refusal_fraction": sa["arms"]["VERIFY"]["false_refusal_fraction"],
        "verify_families_true": sa["arms"]["VERIFY"]["families_for_true_rules"],
        "buy_then_audit_wrong_families": sa["arms"]["BUY_THEN_AUDIT"]["wrong_family"],
        "ordering_price": sa["economics"]["ordering_price"],
        "spot5_wrong_families": sa["arms"]["VERIFY_SPOT5"]["wrong_family"],
        "half_wrong_families": sa["arms"]["VERIFY_HALF"]["wrong_family"],
        "verify_net_saving": sa["economics"]["verify_net_saving"],
        "mean_denial1": sa["arms"]["VERIFY"]["mean_denial1"],
        "family_audit_price": sa["economics"]["family_audit_price"],
    }
    ck("finding", all(rep["finding"][k] == v for k, v in expected_finding.items()))
    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in report_md)
    ck("acceptance", acc["verdict"] == rep["verdict"]
       and acc["all_pass"] == (rep["verdict"] == "END_TO_END_PIPELINE_EXACT"))
    ck("external", ext["status"] == "NOT_OBTAINED")
    ck("deviations recorded", dev.get("deviations") == [])
    ck("model calls zero", rep["resources"]["model_calls"] == 0
       and rep["resources"]["api_spend_usd"] == 0.0)
    ck("limits present", len(rep["limits"]) >= 8)

    ch = [json.loads(l) for l in (d / "checkpoints/claim_chain.jsonl").read_text().splitlines()]
    ck("row chain", chain_ok(ch) and len(ch) == len(allr))
    ck("row chain head", ch[-1]["hash"] == rep["checkpoint"]["head"])
    cp = json.loads((d / "checkpoints/claim_chain.json").read_text())
    ck("checkpoint", cp["count"] == len(ch) and cp["head"] == ch[-1]["hash"]
       and cp["mid"] == ch[len(ch) // 2]["hash"])

    bad = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
