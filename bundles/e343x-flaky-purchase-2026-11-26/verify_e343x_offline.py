#!/usr/bin/env python3
"""E343-X standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Recomputes every summary, hypothesis and the verdict from the raw cells, checks the
truthful-audit accounting, the freeze and salt commitments, the withheld source, the
designation, the deviations and the hash chain.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
CONFIG_NAMES = ("CLEAN", "E1_SINGLE", "E1_R3", "E1_R5", "E5_SINGLE", "E5_R3", "E5_R5",
                "E10_SINGLE", "E10_R3", "E10_R5")
EX = {"E343X_MANIFEST.json", "E343X_SIGNED_BODY.json", "E343X_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E343X_OMEGA_SEAL.json",
      "E343X_TAMPER_RESULTS.json"}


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
    out = {"cells": len(rows), "anomalies": sum(1 for r in rows if r.get("anomaly")),
           "configs": {}}
    wrong_rule_families = 0
    wrong_rule_certs = 0
    for name in CONFIG_NAMES:
        vals = [r["configs"][name] for r in rows]
        certs = sum(v["k"] for v in vals)
        unsound = sum(v["unsound"] for v in vals)
        wrong = sum(v["wrong_rule"] for v in vals)
        wrong_rule_certs += wrong
        wrong_rule_families += sum(1 for v in vals if v["wrong_rule"] > 0)
        clean = sum(1 for v in vals if v["clean_complete"])
        complete = sum(1 for v in vals if v["complete"])
        stops = {}
        for v in vals:
            key = v["stopped"] or "ok"
            stops[key] = stops.get(key, 0) + 1
        out["configs"][name] = {
            "cells": len(vals), "complete": complete,
            "complete_fraction": _frac(complete, len(vals)),
            "clean_complete": clean, "clean_complete_fraction": _frac(clean, len(vals)),
            "certs": certs, "unsound": unsound, "wrong_rule_certs": wrong,
            "ambiguous_certs": unsound - wrong,
            "corrupt_labels_on_certs": sum(v["corrupt_labels"] for v in vals),
            "unsound_fraction": _frac(unsound, certs),
            "mean_k": _frac(sum(v["k"] for v in vals), len(vals)),
            "mean_reads": _frac(sum(v["reads"] for v in vals), len(vals)),
            "total_reads": sum(v["reads"] for v in vals),
            "reads_per_clean_family": _frac(sum(v["reads"] for v in vals), clean),
            "stop_reasons": stops,
        }
    out["wrong_rule_families"] = wrong_rule_families
    out["wrong_rule_certificates"] = wrong_rule_certs
    out["total_certs"] = sum(out["configs"][n]["certs"] for n in CONFIG_NAMES)
    out["total_unsound"] = sum(out["configs"][n]["unsound"] for n in CONFIG_NAMES)
    cfg = out["configs"]
    out["frontier"] = {
        "clean_complete": cfg["CLEAN"]["clean_complete_fraction"],
        "e1_single": cfg["E1_SINGLE"]["complete_fraction"],
        "e1_r3": cfg["E1_R3"]["complete_fraction"],
        "e1_r5": cfg["E1_R5"]["complete_fraction"],
        "e5_single": cfg["E5_SINGLE"]["complete_fraction"],
        "e5_r3": cfg["E5_R3"]["complete_fraction"],
        "e5_r5": cfg["E5_R5"]["complete_fraction"],
        "e10_single": cfg["E10_SINGLE"]["complete_fraction"],
        "e10_r3": cfg["E10_R3"]["complete_fraction"],
        "e10_r5": cfg["E10_R5"]["complete_fraction"],
        "e5_best_reread": max(cfg["E5_R3"]["complete_fraction"] or 0,
                              cfg["E5_R5"]["complete_fraction"] or 0),
        "e10_best_reread": max(cfg["E10_R3"]["complete_fraction"] or 0,
                               cfg["E10_R5"]["complete_fraction"] or 0),
        "e10_r5_vs_r3_complete": round((cfg["E10_R5"]["complete_fraction"] or 0)
                                       - (cfg["E10_R3"]["complete_fraction"] or 0), 6),
        "e10_r5_vs_r3_reads_ratio": _frac(cfg["E10_R5"]["mean_reads"] or 0,
                                          cfg["E10_R3"]["mean_reads"] or 1),
        "e1_r3_vs_r5_complete_ratio": _frac(cfg["E1_R3"]["complete_fraction"] or 0,
                                            cfg["E1_R5"]["complete_fraction"] or 1),
        "e1_r3_vs_r5_reads_ratio": _frac(cfg["E1_R3"]["mean_reads"] or 0,
                                         cfg["E1_R5"]["mean_reads"] or 1),
        "e5_r3_vs_r5_complete_ratio": _frac(cfg["E5_R3"]["complete_fraction"] or 0,
                                            cfg["E5_R5"]["complete_fraction"] or 1),
        "e5_r3_vs_r5_reads_ratio": _frac(cfg["E5_R3"]["mean_reads"] or 0,
                                         cfg["E5_R5"]["mean_reads"] or 1),
    }
    return out


def _f(x):
    return 0.0 if x is None else x


def _hypotheses(s):
    f = s["frontier"]
    H = {}
    H["H1_flaky_reads_never_forge_evidence"] = (
        "SUPPORTED" if (s["total_unsound"] == 0 and s["wrong_rule_certificates"] == 0)
        else "NOT_SUPPORTED")
    h2 = (_f(f["clean_complete"]) >= 0.90 and _f(f["e1_single"]) <= 0.60
          and _f(f["e5_single"]) <= 0.25 and _f(f["e10_single"]) <= 0.25)
    H["H2_single_read_collapses_under_flakiness"] = "SUPPORTED" if h2 else "NOT_SUPPORTED"
    h3 = (_f(f["e5_best_reread"]) >= 0.70
          and _f(f["e5_best_reread"]) >= _f(f["e5_single"]) + 0.50
          and _f(f["e10_r5"]) >= 0.55
          and _f(f["e10_r5"]) >= _f(f["e10_single"]) + 0.50)
    H["H3_rereading_restores_availability"] = "SUPPORTED" if h3 else "NOT_SUPPORTED"
    h4 = (_f(f["e10_r5_vs_r3_complete"]) >= 0.25
          and _f(f["e10_r5_vs_r3_reads_ratio"]) >= 1.5)
    H["H4_five_reads_extend_the_high_noise_frontier"] = "SUPPORTED" if h4 else "NOT_SUPPORTED"
    h5 = all(_f(f[f"e{r}_r3_vs_r5_complete_ratio"]) >= 0.75
             and _f(f[f"e{r}_r3_vs_r5_reads_ratio"]) <= 0.70 for r in (1, 5))
    H["H5_three_reads_are_efficient_to_five_percent"] = "SUPPORTED" if h5 else "NOT_SUPPORTED"
    H["H6_replication"] = "PENDING"
    H["H7_external_review"] = "BLOCKED"
    return H


def decide(s, rep):
    H = _hypotheses(s)
    hr = _hypotheses(rep)
    keys = [k for k in H if k not in ("H6_replication", "H7_external_review")]
    H["H6_replication"] = ("SUPPORTED" if all(hr[k] == "SUPPORTED" for k in keys)
                           else "NOT_SUPPORTED")
    if H["H1_flaky_reads_never_forge_evidence"] != "SUPPORTED":
        verdict = "SILENT_CORRUPTION_FOUND"
    elif all(H[k] == "SUPPORTED" for k in H if k != "H7_external_review"):
        verdict = "FLAKY_READS_FAIL_CLOSED"
    else:
        verdict = "NOT_SUPPORTED"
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

    man = json.loads((d / "E343X_MANIFEST.json").read_text())
    pre = json.loads((d / "E343X_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E343X_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((d / "E343X_RUN_REPORT.json").read_text())
    salt = json.loads((d / "E343X_SALT_REVEALED.json").read_text())
    acc = json.loads((d / "E343X_ACCEPTANCE_REGISTRY.json").read_text())
    dev = json.loads((d / "E343X_DEVIATIONS.json").read_text())
    ext = json.loads((d / "E343X_EXTERNAL_REVIEW_STATUS.json").read_text())
    des = json.loads((d / "E343X_DESIGNATION.json").read_text())
    report_md = (d / "E343X_FINAL_REPORT.md").read_text()

    ck("manifest schema", man.get("schema") == "cain42.e343x.manifest.v1")
    ck("evolution", man.get("evolution") == "E343-X" and rep.get("evolution") == "E343-X")
    ck("status", man.get("status") == S and rep.get("status") == S)
    ck("designation", pre.get("evolution") == "E343-X" and "E343-X" in (pre.get("designation") or "")
       and des.get("published_as") == "E343-X")
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("manifest files", set(man["files"]) == {str(p.relative_to(d)) for p in files})
    ck("manifest hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(d))]
                              for p in files))
    ck("merkle", man["merkle_root"] == merkle(files))
    ck("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = json.loads((d / "E343X_SIGNED_BODY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon(body))
    ck("signature", True)
    ck("signed body binds merkle", body["merkle_root"] == man["merkle_root"])

    ck("prereg freeze", sha((d / "E343X_PREREGISTRATION.json").read_bytes())
       == frz["preregistration_sha256"] == rep["preregistration_sha256"])
    ck("freeze precedes run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(v)) == pre["salt_commitment_sha256"][k]
                               for k, v in salt["salts"].items()))
    ck("salt revealed after run", salt["revealed_at"] >= rep["generated_at"])

    leak = [p.name for p in d.rglob("*") if p.is_file() and p.name in
            ("run.py", "verify.py", "build_seq.py", "learner.py", "world.py", "grammar.py",
             "certificate.py", "oracles.py")]
    ck("source withheld", not leak)
    ck("no engine leak text", not any("from cain.cain2027" in p.read_text(errors="ignore")
                                      for p in d.rglob("*.py")
                                      if p.name != "verify_e343x_offline.py"))

    sets = rep["sets"]
    prow, rrow = sets["primary"]["rows"], sets["replication"]["rows"]
    allr = prow + rrow
    ck("cells", len(allr) == 24 and len(prow) == 12 and len(rrow) == 12)
    ck("cell schema", all(set(r) >= {"anchor", "configs"} for r in allr))
    ck("configs complete", all(all(c in r["configs"] for c in CONFIG_NAMES) for r in allr))
    sp, sr, sa = summarize(prow), summarize(rrow), summarize(allr)
    ck("summary primary", sp == rep["summaries"]["primary"])
    ck("summary replication", sr == rep["summaries"]["replication"])
    ck("summary all", sa == rep["summaries"]["all"])
    H, verdict = decide(sa, sr)
    ck("verdict", verdict == rep["verdict"])
    ck("hypotheses", all(H[k] == rep["hypotheses"][k]["verdict"]
                         for k in H if k != "H7_external_review"))
    ck("no anomalies", sa["anomalies"] == 0)
    ck("truthful-audit accounting",
       sa["total_unsound"] == sum(sa["configs"][c]["unsound"] for c in CONFIG_NAMES)
       and sa["total_certs"] == sum(sa["configs"][c]["certs"] for c in CONFIG_NAMES)
       and sa["total_unsound"] >= sa["wrong_rule_certificates"])
    expected_finding = {
        "cells": sa["cells"], "anomalies": sa["anomalies"],
        "total_certificates": sa["total_certs"], "unsound_certificates": sa["total_unsound"],
        "wrong_rule_certificates": sa["wrong_rule_certificates"],
        "wrong_rule_families": sa["wrong_rule_families"],
        "clean_complete": sa["frontier"]["clean_complete"],
        "e1_single": sa["frontier"]["e1_single"], "e1_r3": sa["frontier"]["e1_r3"],
        "e1_r5": sa["frontier"]["e1_r5"], "e5_single": sa["frontier"]["e5_single"],
        "e5_r3": sa["frontier"]["e5_r3"], "e5_r5": sa["frontier"]["e5_r5"],
        "e10_single": sa["frontier"]["e10_single"], "e10_r3": sa["frontier"]["e10_r3"],
        "e10_r5": sa["frontier"]["e10_r5"],
        "e5_best_reread": sa["frontier"]["e5_best_reread"],
        "e10_best_reread": sa["frontier"]["e10_best_reread"],
        "e10_r5_minus_r3_complete": sa["frontier"]["e10_r5_vs_r3_complete"],
        "e10_r5_over_r3_reads": sa["frontier"]["e10_r5_vs_r3_reads_ratio"],
        "e1_reads_r3_over_r5": sa["frontier"]["e1_r3_vs_r5_reads_ratio"],
        "e5_reads_r3_over_r5": sa["frontier"]["e5_r3_vs_r5_reads_ratio"],
    }
    ck("finding", all(rep["finding"][k] == v for k, v in expected_finding.items()))
    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in report_md)
    ck("acceptance", acc["verdict"] == rep["verdict"]
       and acc["all_pass"] == (rep["verdict"] == "FLAKY_READS_FAIL_CLOSED"))
    ck("external", ext["status"] == "NOT_OBTAINED")
    ck("deviations recorded", [x["id"] for x in dev.get("deviations", [])]
       == ["D0_namespace_restart", "D1_pre_result_reporting_fix"])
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
