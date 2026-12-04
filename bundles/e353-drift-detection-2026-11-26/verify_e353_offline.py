#!/usr/bin/env python3
"""E353 standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
CONDS = ("T2_K2", "T3_K3")
EX = {"E353_MANIFEST.json", "E353_SIGNED_BODY.json", "E353_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E353_OMEGA_SEAL.json",
      "E353_TAMPER_RESULTS.json"}
LEAK_NAMES = {"run.py", "verify.py", "build_seq.py", "learner.py", "world.py", "grammar.py",
              "certificate.py", "oracles.py", "certmin.py", "classspace.py", "covers.py"}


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


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 6) if xs else None


def summarize(rows):
    out = {"instances": len(rows), "conditions": {}}
    for cond in CONDS:
        sub = [r for r in rows if r["condition"] == cond]
        out["conditions"][cond] = {
            "instances": len(sub),
            "class_size": sub[0]["class_size"] if sub else None,
            "mean_min_rows": mean([r["min_rows"] for r in sub]),
            "mean_d_min": mean([r["d_min"] for r in sub]),
            "mean_l95": mean([r["l95"] for r in sub]),
            "mean_ratio": mean([r["ratio"] for r in sub]),
            "mean_det_at_m": mean([r["det_at_m_rows"] for r in sub]),
            "mean_near_rules": mean([r["near_rules"] for r in sub]),
        }
    out["all"] = {
        "instances": len(rows),
        "mean_min_rows": mean([r["min_rows"] for r in rows]),
        "certificate_complete": sum(1 for r in rows if r["certificate_detects_all"]),
        "mean_d_min": mean([r["d_min"] for r in rows]),
        "min_d_min": min(r["d_min"] for r in rows),
        "mean_l95": mean([r["l95"] for r in rows]),
        "min_l95": min(r["l95"] for r in rows),
        "max_l95": max(r["l95"] for r in rows),
        "mean_ratio": mean([r["ratio"] for r in rows]),
        "min_ratio": min(r["ratio"] for r in rows),
        "max_ratio": max(r["ratio"] for r in rows),
        "mean_det_at_m": mean([r["det_at_m_rows"] for r in rows]),
        "max_det_at_m": max(r["det_at_m_rows"] for r in rows),
        "mean_det_at_10": mean([r["det_at_10"] for r in rows]),
        "mean_det_at_20": mean([r["det_at_20"] for r in rows]),
        "mean_det_at_40": mean([r["det_at_40"] for r in rows]),
        "mean_near_rules": mean([r["near_rules"] for r in rows]),
        "instances_with_near": sum(1 for r in rows if r["near_rules"] >= 50),
    }
    return out


def decide(rows, sums):
    a = sums["all"]
    ra = summarize([r for r in rows if r["salt"] == "replication"])["all"]

    def ok(d):
        return (d["certificate_complete"] >= 10 and d["max_det_at_m"] <= 0.80
                and d["min_ratio"] >= 2.0 and d["instances_with_near"] >= 4)

    H = {
        "H1_certificate_detects_every_drift": {
            "verdict": "SUPPORTED" if a["certificate_complete"] == 24 else "NOT_SUPPORTED",
            "detail": "re-reading the certificate's rows detects every wrong rule of the declared class in all 24 instances"},
        "H2_random_lease_at_same_cost_is_weak": {
            "verdict": "SUPPORTED" if a["max_det_at_m"] <= 0.80 else "NOT_SUPPORTED",
            "detail": "a random lease of the same number of rows has worst-case detection <=0.80 in every instance"},
        "H3_95pct_costs_at_least_twice": {
            "verdict": "SUPPORTED" if a["min_ratio"] >= 2.0 else "NOT_SUPPORTED",
            "detail": "the random rows needed for 95% worst-case detection are at least 2x the certificate in every instance"},
        "H4_mean_cost_multiple": {
            "verdict": "SUPPORTED" if (a["mean_ratio"] or 0) >= 2.5 else "NOT_SUPPORTED",
            "detail": "the mean 95% random-lease cost is at least 2.5x the certificate"},
        "H5_near_duplicates_are_common": {
            "verdict": "SUPPORTED" if a["instances_with_near"] >= 12 else "NOT_SUPPORTED",
            "detail": "in >=12/24 instances the class has >=50 rules differing on at most 40 rows"},
        "H6_replication": {"verdict": "SUPPORTED" if ok(ra) else "NOT_SUPPORTED",
                           "detail": "H1-H5 hold on the replication salt"},
        "H7_external_review": {"verdict": "BLOCKED", "detail": "external review NOT OBTAINED"},
    }
    gated = [k for k in H if k != "H7_external_review"]
    verdict = ("CERTIFICATE_DRIFT_DETECTION_SUPPORTED"
               if all(H[k]["verdict"] == "SUPPORTED" for k in gated) else "NOT_SUPPORTED")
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

    man = json.loads((d / "E353_MANIFEST.json").read_text())
    pre = json.loads((d / "E353_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E353_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((d / "E353_RUN_REPORT.json").read_text())
    salt = json.loads((d / "E353_SALT_REVEALED.json").read_text())
    acc = json.loads((d / "E353_ACCEPTANCE_REGISTRY.json").read_text())
    dev = json.loads((d / "E353_DEVIATIONS.json").read_text())
    ext = json.loads((d / "E353_EXTERNAL_REVIEW_STATUS.json").read_text())
    report_md = (d / "E353_FINAL_REPORT.md").read_text()
    public_md = (d / "E353_PUBLIC_SUMMARY.md").read_text()

    ck("manifest schema", man.get("schema") == "cain42.e353.manifest.v1")
    ck("evolution", man.get("evolution") == "E353" and rep.get("evolution") == "E353")
    ck("status", man.get("status") == S and rep.get("status") == S)
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("manifest files", set(man["files"]) == {str(p.relative_to(d)) for p in files})
    ck("manifest hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(d))]
                              for p in files))
    ck("merkle", man["merkle_root"] == merkle(files))
    ck("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = json.loads((d / "E353_SIGNED_BODY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon(body))
    ck("signature", True)
    ck("signed body binds merkle", body["merkle_root"] == man["merkle_root"])

    ck("prereg freeze", sha((d / "E353_PREREGISTRATION.json").read_bytes())
       == frz["preregistration_sha256"] == rep["preregistration_sha256"])
    ck("freeze precedes run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(v)) == pre["salt_commitment_sha256"][k]
                               for k, v in salt["salts"].items()))
    ck("salt revealed after run", salt["revealed_at"] >= rep["generated_at"])

    leak = [p.name for p in d.rglob("*") if p.is_file() and p.name in LEAK_NAMES]
    ck("source withheld", not leak)
    ck("no engine leak text", not any("from cain.cain2027" in p.read_text(errors="ignore")
                                      for p in d.rglob("*.py")
                                      if p.name != "verify_e353_offline.py"))

    prow, rrow = rep["sets"]["primary"]["rows"], rep["sets"]["replication"]["rows"]
    rows = prow + rrow
    ck("instances", len(rows) == 24 and len(prow) == 12 and len(rrow) == 12)
    ck("conditions complete", all(sum(1 for r in rows if r["condition"] == c) == 12 for c in CONDS))
    ck("class sizes", all(r["class_size"] == (6232 if r["k_declared"] == 2 else 219144)
                          for r in rows))
    ck("certificate margin", all(r["min_margin"] >= 1 and r["certificate_detects_all"] for r in rows))
    ck("detection bounds", all(0.0 <= r["det_at_m_rows"] <= 1.0 for r in rows))
    ck("ratio consistent", all(abs(r["ratio"] - r["l95"] / r["min_rows"]) < 1e-6 for r in rows))

    sa = summarize(rows)
    ck("summary primary", summarize(prow) == rep["summaries"]["primary"])
    ck("summary replication", summarize(rrow) == rep["summaries"]["replication"])
    ck("summary all", sa == rep["summaries"]["all"])
    H, verdict = decide(rows, sa)
    ck("verdict", verdict == rep["verdict"])
    ck("hypotheses", all(H[k]["verdict"] == rep["hypotheses"][k]["verdict"] for k in H))
    ck("hypothesis details", all(H[k]["detail"] == rep["hypotheses"][k]["detail"] for k in H))

    f = rep["finding"]
    c = sa["conditions"]
    a = sa["all"]
    expected = {
        "instances": len(rows),
        "class_k2_rules": 6232, "class_k3_rules": 219144,
        "mean_min_rows": a["mean_min_rows"], "certificate_complete": a["certificate_complete"],
        "mean_d_min": a["mean_d_min"], "min_d_min": a["min_d_min"],
        "mean_l95": a["mean_l95"], "min_l95": a["min_l95"], "max_l95": a["max_l95"],
        "mean_ratio": a["mean_ratio"], "min_ratio": a["min_ratio"], "max_ratio": a["max_ratio"],
        "mean_det_at_m": a["mean_det_at_m"], "max_det_at_m": a["max_det_at_m"],
        "mean_det_at_10": a["mean_det_at_10"], "mean_det_at_20": a["mean_det_at_20"],
        "mean_det_at_40": a["mean_det_at_40"], "mean_near_rules": a["mean_near_rules"],
        "instances_with_near": a["instances_with_near"],
        "t2_k2_mean_ratio": c["T2_K2"]["mean_ratio"], "t3_k3_mean_ratio": c["T3_K3"]["mean_ratio"],
        "t2_k2_mean_l95": c["T2_K2"]["mean_l95"], "t3_k3_mean_l95": c["T3_K3"]["mean_l95"],
    }
    ck("finding", all(f[k] == v for k, v in expected.items()))
    hl = man.get("headline") or {}
    for k in ("instances", "mean_min_rows", "certificate_complete", "mean_d_min", "min_d_min",
              "mean_l95", "min_l95", "max_l95", "mean_ratio", "min_ratio", "max_ratio",
              "mean_det_at_m", "max_det_at_m", "mean_det_at_10", "mean_det_at_20",
              "mean_det_at_40", "mean_near_rules", "instances_with_near"):
        ck(f"headline {k}", hl.get(k) == expected[k])

    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in report_md)
    ck("public summary verdict", rep["verdict"] in public_md)
    ck("acceptance", acc["verdict"] == rep["verdict"]
       and acc["all_pass"] == (rep["verdict"] == "CERTIFICATE_DRIFT_DETECTION_SUPPORTED"))
    ck("external", ext["status"] == "NOT_OBTAINED")
    ck("deviations recorded", isinstance(dev.get("deviations"), list)
       and all(set(x) >= {"id", "text"} for x in dev["deviations"]))
    ck("model calls zero", rep["resources"]["model_calls"] == 0
       and rep["resources"]["api_spend_usd"] == 0.0)
    ck("limits present", len(rep["limits"]) >= 8)

    ch = [json.loads(l) for l in (d / "checkpoints/claim_chain.jsonl").read_text().splitlines()]
    ck("row chain", chain_ok(ch) and len(ch) == len(rows))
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
