#!/usr/bin/env python3
"""E350 standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
CONDS = ("T2_K2", "T3_K3")
EX = {"E350_MANIFEST.json", "E350_SIGNED_BODY.json", "E350_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E350_OMEGA_SEAL.json",
      "E350_TAMPER_RESULTS.json"}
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
            "mean_min_hidden": mean([r["min_hidden"] for r in sub]),
            "min_global_regions": sum(1 for r in sub if r["min_global_regions"] > 0),
            "mean_floor": mean([r["floor"] for r in sub]),
            "mean_aug4_hidden": mean([r["aug4_hidden"] for r in sub]),
            "mean_div_extra": mean([r["div_extra"] for r in sub]),
            "mean_div_hidden": mean([r["div_hidden"] for r in sub]),
            "mean_div_ratio": mean([r["div_ratio"] for r in sub]),
            "div_reaches_floor": sum(1 for r in sub if r["floor"] and r["div_hidden"] <= r["floor"]),
            "mean_rand_hidden": mean([r["rand_hidden"] for r in sub]),
        }
    out["all"] = {
        "instances": len(rows),
        "mean_min_rows": mean([r["min_rows"] for r in rows]),
        "mean_min_hidden": mean([r["min_hidden"] for r in rows]),
        "min_min_hidden": min(r["min_hidden"] for r in rows),
        "max_min_hidden": max(r["min_hidden"] for r in rows),
        "min_global_regions": sum(1 for r in rows if r["min_global_regions"] > 0),
        "mean_floor": mean([r["floor"] for r in rows]),
        "min_floor": min(r["floor"] for r in rows),
        "max_floor": max(r["floor"] for r in rows),
        "mean_aug4_hidden": mean([r["aug4_hidden"] for r in rows]),
        "mean_aug4_rows": mean([r["aug4_rows"] for r in rows]),
        "aug4_above_floor": sum(1 for r in rows if r["aug4_hidden"] > r["floor"]),
        "mean_div_extra": mean([r["div_extra"] for r in rows]),
        "max_div_extra": max(r["div_extra"] for r in rows),
        "mean_div_hidden": mean([r["div_hidden"] for r in rows]),
        "mean_div_ratio": mean([r["div_ratio"] for r in rows]),
        "div_below_min": sum(1 for r in rows if r["div_hidden"] < r["min_hidden"]),
        "div_within_4x_floor": sum(1 for r in rows
                                   if r["floor"] and r["div_hidden"] <= 4 * r["floor"]),
        "div_reaches_floor": sum(1 for r in rows if r["floor"] and r["div_hidden"] <= r["floor"]),
        "mean_rand_hidden": mean([r["rand_hidden"] for r in rows]),
        "rand_below_div": sum(1 for r in rows if r["rand_hidden"] < r["div_hidden"]),
        "mean_div_seconds": mean([r["seconds"]["div"] for r in rows]),
        "elapsed_s": None,
    }
    return out


def decide(rows, sums):
    a = sums["all"]
    ra = summarize([r for r in rows if r["salt"] == "replication"])["all"]

    def ok(d):
        return (d["mean_min_hidden"] is not None and d["min_min_hidden"] >= 50
                and d["min_global_regions"] >= 4
                and d["min_floor"] > 0
                and d["div_below_min"] >= 10
                and d["div_within_4x_floor"] >= 10
                and d["aug4_above_floor"] >= 10)

    H = {
        "H1_minimum_is_regionally_exposed": {
            "verdict": "SUPPORTED" if a["min_min_hidden"] >= 50 else "NOT_SUPPORTED",
            "detail": "the minimum certificate is hidden by some single-region fault for >=50 wrong rules in every instance"},
        "H2_global_blind_regions_exist": {
            "verdict": "SUPPORTED" if a["min_global_regions"] >= 8 else "NOT_SUPPORTED",
            "detail": "in >=8/24 instances some region contains the whole certificate, so one feature fault blinds the entire audit"},
        "H3_structural_floor": {
            "verdict": "SUPPORTED" if a["min_floor"] > 0 else "NOT_SUPPORTED",
            "detail": "every instance has at least one wrong rule whose entire difference lies inside one region (hidden for every certificate)"},
        "H4_diversity_repair": {
            "verdict": "SUPPORTED" if (a["div_below_min"] >= 22 and a["div_within_4x_floor"] >= 20) else "NOT_SUPPORTED",
            "detail": ">=22/24 instances strictly reduce exposure and >=20/24 land within 4x of the structural floor"},
        "H5_row_margin_is_not_diversity": {
            "verdict": "SUPPORTED" if a["aug4_above_floor"] >= 20 else "NOT_SUPPORTED",
            "detail": "row-margin augmentation to 4 still leaves more hidden rules than the structural floor in >=20/24"},
        "H6_replication": {"verdict": "SUPPORTED" if ok(ra) else "NOT_SUPPORTED",
                           "detail": "H1-H5 hold on the replication salt"},
        "H7_external_review": {"verdict": "BLOCKED", "detail": "external review NOT OBTAINED"},
    }
    gated = [k for k in H if k != "H7_external_review"]
    verdict = ("REGIONAL_BLINDNESS_QUANTIFIED_SUPPORTED"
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

    man = json.loads((d / "E350_MANIFEST.json").read_text())
    pre = json.loads((d / "E350_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E350_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((d / "E350_RUN_REPORT.json").read_text())
    salt = json.loads((d / "E350_SALT_REVEALED.json").read_text())
    acc = json.loads((d / "E350_ACCEPTANCE_REGISTRY.json").read_text())
    dev = json.loads((d / "E350_DEVIATIONS.json").read_text())
    ext = json.loads((d / "E350_EXTERNAL_REVIEW_STATUS.json").read_text())
    report_md = (d / "E350_FINAL_REPORT.md").read_text()
    public_md = (d / "E350_PUBLIC_SUMMARY.md").read_text()

    ck("manifest schema", man.get("schema") == "cain42.e350.manifest.v1")
    ck("evolution", man.get("evolution") == "E350" and rep.get("evolution") == "E350")
    ck("status", man.get("status") == S and rep.get("status") == S)
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("manifest files", set(man["files"]) == {str(p.relative_to(d)) for p in files})
    ck("manifest hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(d))]
                              for p in files))
    ck("merkle", man["merkle_root"] == merkle(files))
    ck("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = json.loads((d / "E350_SIGNED_BODY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon(body))
    ck("signature", True)
    ck("signed body binds merkle", body["merkle_root"] == man["merkle_root"])

    ck("prereg freeze", sha((d / "E350_PREREGISTRATION.json").read_bytes())
       == frz["preregistration_sha256"] == rep["preregistration_sha256"])
    ck("freeze precedes run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(v)) == pre["salt_commitment_sha256"][k]
                               for k, v in salt["salts"].items()))
    ck("salt revealed after run", salt["revealed_at"] >= rep["generated_at"])

    leak = [p.name for p in d.rglob("*") if p.is_file() and p.name in LEAK_NAMES]
    ck("source withheld", not leak)
    ck("no engine leak text", not any("from cain.cain2027" in p.read_text(errors="ignore")
                                      for p in d.rglob("*.py")
                                      if p.name != "verify_e350_offline.py"))

    prow, rrow = rep["sets"]["primary"]["rows"], rep["sets"]["replication"]["rows"]
    rows = prow + rrow
    ck("instances", len(rows) == 24 and len(prow) == 12 and len(rrow) == 12)
    ck("conditions complete", all(sum(1 for r in rows if r["condition"] == c) == 12 for c in CONDS))
    ck("class sizes", all(r["class_size"] == (6232 if r["k_declared"] == 2 else 219144)
                          for r in rows))
    ck("hidden within class", all(0 <= r["min_hidden"] <= r["wrong_rules"] for r in rows))
    ck("floor within class", all(0 < r["floor"] <= r["wrong_rules"] for r in rows))
    ck("div deterministic bound", all(len(r["div_hidden_per_region"]) == 16 for r in rows))

    sa = summarize(rows)

    def norm(x):
        y = json.loads(json.dumps(x))
        y["all"]["elapsed_s"] = None
        return y

    ck("summary primary", summarize(prow) == norm(rep["summaries"]["primary"]))
    ck("summary replication", summarize(rrow) == norm(rep["summaries"]["replication"]))
    ck("summary all", norm(sa) == norm(rep["summaries"]["all"]))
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
        "mean_min_rows": a["mean_min_rows"],
        "mean_min_hidden": a["mean_min_hidden"], "min_min_hidden": a["min_min_hidden"],
        "max_min_hidden": a["max_min_hidden"],
        "min_global_regions": a["min_global_regions"],
        "mean_floor": a["mean_floor"], "min_floor": a["min_floor"], "max_floor": a["max_floor"],
        "mean_aug4_rows": a["mean_aug4_rows"], "mean_aug4_hidden": a["mean_aug4_hidden"],
        "aug4_above_floor": a["aug4_above_floor"],
        "mean_div_extra": a["mean_div_extra"], "max_div_extra": a["max_div_extra"],
        "mean_div_hidden": a["mean_div_hidden"], "mean_div_ratio": a["mean_div_ratio"],
        "div_below_min": a["div_below_min"], "div_within_4x_floor": a["div_within_4x_floor"],
        "div_reaches_floor": a["div_reaches_floor"],
        "mean_rand_hidden": a["mean_rand_hidden"], "rand_below_div": a["rand_below_div"],
        "t2_k2_mean_min_hidden": c["T2_K2"]["mean_min_hidden"],
        "t3_k3_mean_min_hidden": c["T3_K3"]["mean_min_hidden"],
        "t2_k2_mean_floor": c["T2_K2"]["mean_floor"],
        "t3_k3_mean_floor": c["T3_K3"]["mean_floor"],
        "mean_div_seconds": a["mean_div_seconds"],
    }
    ck("finding", all(f[k] == v for k, v in expected.items()))
    hl = man.get("headline") or {}
    for k in ("instances", "mean_min_hidden", "min_min_hidden", "max_min_hidden",
              "min_global_regions", "mean_floor", "min_floor", "max_floor",
              "mean_aug4_hidden", "aug4_above_floor", "mean_div_extra", "mean_div_hidden",
              "div_within_4x_floor", "div_reaches_floor", "rand_below_div"):
        ck(f"headline {k}", hl.get(k) == expected[k])

    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in report_md)
    ck("public summary verdict", rep["verdict"] in public_md)
    ck("acceptance", acc["verdict"] == rep["verdict"]
       and acc["all_pass"] == (rep["verdict"] == "REGIONAL_BLINDNESS_QUANTIFIED_SUPPORTED"))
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
