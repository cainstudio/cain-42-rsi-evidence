#!/usr/bin/env python3
"""E341-M standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ARMS = ("HONEST", "ONE_LIAR", "TWO_CAPTURED", "FAR_CAPTURED", "RETRY")
EX = {"E341M_MANIFEST.json", "E341M_SIGNED_BODY.json", "E341M_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E341M_OMEGA_SEAL.json",
      "E341M_TAMPER_RESULTS.json"}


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
    out = {"cells": len(rows), "anchors_correct": sum(1 for r in rows if r["anchor"]["correct"]),
           "verify_accepted": sum(1 for r in rows if r["verify"]["accepted"])}

    def counts(arm):
        vals = [r["arms"][arm] for r in rows]
        dens = [v["denial1"] for v in vals if v["denial1"] is not None]
        reasons = {}
        for v in vals:
            if v["stopped"]:
                reasons[v["stopped"]] = reasons.get(v["stopped"], 0) + 1
        return {
            "valid_fraction": _frac(sum(1 for v in vals if v["valid"]), len(vals)),
            "valid4_fraction": _frac(sum(1 for v in vals if v["final_k"] == 4), len(vals)),
            "wrong_family": sum(1 for v in vals if v["wrong_family"]),
            "stopped_reasons": reasons,
            "mean_purchase_labels": _frac(sum(v["purchase_labels"] for v in vals), len(vals)),
            "mean_retry_labels": _frac(sum(v["retry_labels"] for v in vals), len(vals)),
            "total_purchase_labels": sum(v["purchase_labels"] + v["retry_labels"] for v in vals),
            "mean_total_labels": _frac(sum(v["total_labels"] for v in vals), len(vals)),
            "mean_denial1": _frac(sum(dens), len(dens)),
        }

    out["arms"] = {arm: counts(arm) for arm in ARMS}
    h = out["arms"]["HONEST"]["mean_purchase_labels"] or 0
    f = out["arms"]["TWO_CAPTURED"]["mean_purchase_labels"] or 0
    out["economics"] = {
        "honest_purchase_labels": h,
        "captured_purchase_labels": f,
        "wasted_fraction_of_honest": _frac(f, h),
        "retry_total_purchase_labels": out["arms"]["RETRY"]["mean_purchase_labels"]
        + out["arms"]["RETRY"]["mean_retry_labels"],
        "retry_extra_over_honest": round(out["arms"]["RETRY"]["mean_purchase_labels"]
                                         + out["arms"]["RETRY"]["mean_retry_labels"] - h, 6),
    }
    return out


def h_rep(s):
    return ((s["arms"]["ONE_LIAR"]["valid4_fraction"] or 0) >= 0.95
            and (s["arms"]["TWO_CAPTURED"]["valid_fraction"] or 0) <= 0.05
            and (s["arms"]["FAR_CAPTURED"]["valid_fraction"] or 0) <= 0.05
            and s["arms"]["TWO_CAPTURED"]["wrong_family"] == 0
            and s["arms"]["FAR_CAPTURED"]["wrong_family"] == 0)


def decide(s, rep):
    def h1():
        return (s["arms"]["ONE_LIAR"]["valid4_fraction"] or 0) >= 0.95

    def h2():
        return ((s["arms"]["TWO_CAPTURED"]["valid_fraction"] or 0) <= 0.05
                and (s["arms"]["FAR_CAPTURED"]["valid_fraction"] or 0) <= 0.05)

    def h3():
        typed = {"other_rule", "unsatisfiable", "budget", "cap"}
        ok = True
        for arm in ("TWO_CAPTURED", "FAR_CAPTURED"):
            a = s["arms"][arm]
            reasons = a["stopped_reasons"] or {}
            ok = ok and a["wrong_family"] == 0
            ok = ok and (1.0 - (a["valid_fraction"] or 0)) >= 0.95
            ok = ok and bool(reasons) and set(reasons) <= typed
        return ok

    def h4():
        e = s["economics"]
        return (e["captured_purchase_labels"] > 0
                and e["captured_purchase_labels"] < e["honest_purchase_labels"])

    def h5():
        return ((s["arms"]["RETRY"]["valid_fraction"] or 0) >= 1.0
                and s["arms"]["RETRY"]["wrong_family"] == 0
                and s["economics"]["retry_extra_over_honest"] > 0)

    H = {
        "H1_one_liar_harmless": "SUPPORTED" if h1() else "NOT_SUPPORTED",
        "H2_capture_fails_closed": "SUPPORTED" if h2() else "NOT_SUPPORTED",
        "H3_typed_refusal_no_wrong_family": "SUPPORTED" if h3() else "NOT_SUPPORTED",
        "H4_failure_stops_early": "SUPPORTED" if h4() else "NOT_SUPPORTED",
        "H5_retry_recovers": "SUPPORTED" if h5() else "NOT_SUPPORTED",
        "H6_replication": "SUPPORTED" if h_rep(rep) else "NOT_SUPPORTED",
        "H7_external_review": "BLOCKED",
    }
    verdict = ("MIDPIPELINE_CAPTURE_FAILS_CLOSED"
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

    man = json.loads((d / "E341M_MANIFEST.json").read_text())
    pre = json.loads((d / "E341M_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E341M_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((d / "E341M_RUN_REPORT.json").read_text())
    salt = json.loads((d / "E341M_SALT_REVEALED.json").read_text())
    acc = json.loads((d / "E341M_ACCEPTANCE_REGISTRY.json").read_text())
    dev = json.loads((d / "E341M_DEVIATIONS.json").read_text())
    ext = json.loads((d / "E341M_EXTERNAL_REVIEW_STATUS.json").read_text())
    report_md = (d / "E341M_FINAL_REPORT.md").read_text()

    ck("manifest schema", man.get("schema") == "cain42.e341m.manifest.v1")
    ck("evolution", man.get("evolution") == "E341-M" and rep.get("evolution") == "E341-M")
    ck("status", man.get("status") == S and rep.get("status") == S)
    ck("designation", pre.get("evolution") == "E341-M" and "E341-M" in (pre.get("designation") or ""))
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("manifest files", set(man["files"]) == {str(p.relative_to(d)) for p in files})
    ck("manifest hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(d))]
                              for p in files))
    ck("merkle", man["merkle_root"] == merkle(files))
    ck("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = json.loads((d / "E341M_SIGNED_BODY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon(body))
    ck("signature", True)
    ck("signed body binds merkle", body["merkle_root"] == man["merkle_root"])

    ck("prereg freeze", sha((d / "E341M_PREREGISTRATION.json").read_bytes())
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
                                      if p.name != "verify_e341m_offline.py"))

    sets = rep["sets"]
    prow, rrow = sets["primary"]["rows"], sets["replication"]["rows"]
    allr = prow + rrow
    ck("cells", len(allr) == 24 and len(prow) == 12 and len(rrow) == 12)
    ck("cell schema", all(set(r) >= {"anchor", "verify", "arms"} for r in allr))
    ck("arms complete", all(all(a in r["arms"] for a in ARMS) for r in allr))
    sp, sr, sa = summarize(prow), summarize(rrow), summarize(allr)
    ck("summary primary", sp == rep["summaries"]["primary"])
    ck("summary replication", sr == rep["summaries"]["replication"])
    ck("summary all", sa == rep["summaries"]["all"])
    H, verdict = decide(sa, sr)
    ck("verdict", verdict == rep["verdict"])
    ck("hypotheses", all(H[k] == rep["hypotheses"][k]["verdict"]
                         for k in H if k != "H7_external_review"))
    ck("all anchors honest", sa["anchors_correct"] == 24 and sa["verify_accepted"] == 24)
    expected_finding = {
        "cells": sa["cells"], "anchors_correct": sa["anchors_correct"],
        "verify_accepted": sa["verify_accepted"],
        "one_liar_valid4_fraction": sa["arms"]["ONE_LIAR"]["valid4_fraction"],
        "two_captured_valid_fraction": sa["arms"]["TWO_CAPTURED"]["valid_fraction"],
        "far_captured_valid_fraction": sa["arms"]["FAR_CAPTURED"]["valid_fraction"],
        "two_captured_wrong_family": sa["arms"]["TWO_CAPTURED"]["wrong_family"],
        "far_captured_wrong_family": sa["arms"]["FAR_CAPTURED"]["wrong_family"],
        "captured_purchase_labels": sa["economics"]["captured_purchase_labels"],
        "honest_purchase_labels": sa["economics"]["honest_purchase_labels"],
        "retry_extra_over_honest": sa["economics"]["retry_extra_over_honest"],
        "retry_valid_fraction": sa["arms"]["RETRY"]["valid_fraction"],
        "honest_denial1": sa["arms"]["HONEST"]["mean_denial1"],
    }
    ck("finding", all(rep["finding"][k] == v for k, v in expected_finding.items()))
    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in report_md)
    ck("acceptance", acc["verdict"] == rep["verdict"]
       and acc["all_pass"] == (rep["verdict"] == "MIDPIPELINE_CAPTURE_FAILS_CLOSED"))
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
