#!/usr/bin/env python3
"""E343 standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Recomputes every headline number, every hypothesis and the verdict from the 36 raw instances, checks
the manifest/signature/Merkle root, the preregistration freeze, the salt commitments, the row chain and
the no-source-withholding rule.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
CONDS = ("T2_K2", "T2_K3", "T3_K3")
ARMS = ("DELETION", "CLASS_GREEDY", "CLASS_GREEDY_TRACE", "SAMPLE_ONE",
        "SAMPLE_RAND40", "STATE_ONLY", "RAND_MATCHED", "TRACE")
EX = {"E343_MANIFEST.json", "E343_SIGNED_BODY.json", "E343_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E343_OMEGA_SEAL.json",
      "E343_TAMPER_RESULTS.json"}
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
            "wrong_rules": sub[0]["wrong_rules"] if sub else None,
            "learner_accepted": sum(1 for r in sub if r["learner_accepted"]),
            "mean_trace_labels": mean([r["trace_labels"] for r in sub]),
            **{arm: {
                "mean_size": mean([r["arms"][arm]["size"] for r in sub]),
                "mean_uncovered": mean([r["arms"][arm]["uncovered"] for r in sub]),
                "max_uncovered": max([r["arms"][arm]["uncovered"] for r in sub
                                      if r["arms"][arm]["uncovered"] is not None], default=None),
                "unsound": sum(1 for r in sub if (r["arms"][arm]["uncovered"] or 0) > 0),
            } for arm in ARMS},
        }
    out["all"] = {arm: {
        "mean_size": mean([r["arms"][arm]["size"] for r in rows]),
        "mean_uncovered": mean([r["arms"][arm]["uncovered"] for r in rows]),
        "unsound": sum(1 for r in rows if (r["arms"][arm]["uncovered"] or 0) > 0),
    } for arm in ARMS}
    return out


def decide(rows):
    def cond(name):
        return [r for r in rows if r["condition"] == name]

    t2k2, t2k3, t3k3 = cond("T2_K2"), cond("T2_K3"), cond("T3_K3")
    pairs = {r["world_seed"]: r for r in t2k2}
    paired = [r for r in t2k3 if r["world_seed"] in pairs]
    slack = [r["arms"]["CLASS_GREEDY"]["size"] - pairs[r["world_seed"]]["arms"]["CLASS_GREEDY"]["size"]
             for r in paired]
    delete_rows = [r for r in rows if r["arms"]["DELETION"]["uncovered"] is not None]
    del_sound = all(r["arms"]["DELETION"]["uncovered"] == 0 for r in delete_rows)
    no_larger = sum(1 for r in delete_rows
                    if r["arms"]["CLASS_GREEDY_TRACE"]["size"] <= r["arms"]["DELETION"]["size"])
    one_unsound = sum(1 for r in t3k3 if r["arms"]["SAMPLE_ONE"]["uncovered"] > 0)
    one_fitted_all = all(r["arms"]["SAMPLE_ONE"]["fitted_uncovered"] == 0 for r in rows)

    h1 = all(r["arms"]["CLASS_GREEDY"]["uncovered"] == 0 for r in rows)
    h2a = del_sound and len(delete_rows) >= 22
    h2b = len(delete_rows) > 0 and no_larger / len(delete_rows) >= 0.75
    h3 = one_fitted_all and one_unsound >= len(t3k3) // 2
    h4 = all(r["arms"]["STATE_ONLY"]["uncovered"] > 0 for r in rows)
    fracs = [r["arms"]["RAND_MATCHED"]["uncovered"] / r["wrong_rules"] for r in rows]
    h5 = all(r["arms"]["RAND_MATCHED"]["uncovered"] > 0 for r in rows) and (mean(fracs) or 0) >= 0.005
    h6 = bool(slack) and (mean(slack) or 0) >= 1.0 and all(x > 0 for x in slack)
    h7 = bool(h1 and h3 and h4 and h5)
    H = {
        "H1_class_greedy_sound": {"verdict": "SUPPORTED" if h1 else "NOT_SUPPORTED",
                                  "detail": "every wrong rule in the declared class is excluded"},
        "H2a_deletion_class_sound": {"verdict": "SUPPORTED" if h2a else "NOT_SUPPORTED",
                                     "detail": "the E306 deletion certificate is class-complete in all 24 instances"},
        "H2b_class_greedy_no_larger": {"verdict": "SUPPORTED" if h2b else "NOT_SUPPORTED",
                                       "detail": "trace-restricted class greedy is no larger than deletion in >=75%"},
        "H3_sample_fitted_unsound": {"verdict": "SUPPORTED" if h3 else "NOT_SUPPORTED",
                                     "detail": "a one-edit-fitted certificate rejects 100% of its decoys and leaves class rules uncovered in >=50% of T3_K3"},
        "H4_state_only_unsound": {"verdict": "SUPPORTED" if h4 else "NOT_SUPPORTED",
                                  "detail": "per-term witnesses leave >=1 wrong rule in every instance"},
        "H5_random_cost_matched_leftover": {"verdict": "SUPPORTED" if h5 else "NOT_SUPPORTED",
                                            "detail": "count-matched random rows leave >=0.5% of the class uncovered on average"},
        "H6_over_declaration_costs": {"verdict": "SUPPORTED" if h6 else "NOT_SUPPORTED",
                                      "detail": "certifying the same 2-term truth under K=3 costs >=1 more row"},
        "H7_replication": {"verdict": "SUPPORTED" if h7 else "NOT_SUPPORTED",
                           "detail": "H1, H3, H4 and H5 hold on the replication salt"},
        "H8_external_review": {"verdict": "BLOCKED", "detail": "external review NOT OBTAINED"},
    }
    gated = [k for k in H if k not in ("H2b_class_greedy_no_larger", "H8_external_review")]
    ok = all(H[k]["verdict"] == "SUPPORTED" for k in gated) and h7
    return H, ("CLASS_CERTIFICATE_GENERALIZES_SUPPORTED" if ok else "NOT_SUPPORTED")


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

    man = json.loads((d / "E343_MANIFEST.json").read_text())
    pre = json.loads((d / "E343_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E343_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((d / "E343_RUN_REPORT.json").read_text())
    salt = json.loads((d / "E343_SALT_REVEALED.json").read_text())
    acc = json.loads((d / "E343_ACCEPTANCE_REGISTRY.json").read_text())
    dev = json.loads((d / "E343_DEVIATIONS.json").read_text())
    ext = json.loads((d / "E343_EXTERNAL_REVIEW_STATUS.json").read_text())
    report_md = (d / "E343_FINAL_REPORT.md").read_text()
    public_md = (d / "E343_PUBLIC_SUMMARY.md").read_text()

    ck("manifest schema", man.get("schema") == "cain42.e343.manifest.v1")
    ck("evolution", man.get("evolution") == "E343" and rep.get("evolution") == "E343")
    ck("status", man.get("status") == S and rep.get("status") == S)
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("manifest files", set(man["files"]) == {str(p.relative_to(d)) for p in files})
    ck("manifest hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(d))]
                              for p in files))
    ck("merkle", man["merkle_root"] == merkle(files))
    ck("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = json.loads((d / "E343_SIGNED_BODY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon(body))
    ck("signature", True)
    ck("signed body binds merkle", body["merkle_root"] == man["merkle_root"])

    ck("prereg freeze", sha((d / "E343_PREREGISTRATION.json").read_bytes())
       == frz["preregistration_sha256"] == rep["preregistration_sha256"])
    ck("freeze precedes run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(v)) == pre["salt_commitment_sha256"][k]
                               for k, v in salt["salts"].items()))
    ck("salt revealed after run", salt["revealed_at"] >= rep["generated_at"])

    leak = [p.name for p in d.rglob("*") if p.is_file() and p.name in LEAK_NAMES]
    ck("source withheld", not leak)
    ck("no engine leak text", not any("from cain.cain2027" in p.read_text(errors="ignore")
                                      for p in d.rglob("*.py")
                                      if p.name != "verify_e343_offline.py"))

    prow, rrow = rep["sets"]["primary"]["rows"], rep["sets"]["replication"]["rows"]
    rows = prow + rrow
    ck("instances", len(rows) == 36 and len(prow) == 18 and len(rrow) == 18)
    ck("conditions complete", all(sum(1 for r in rows if r["condition"] == c) == 12 for c in CONDS))
    ck("salts complete", all(sum(1 for r in rows if r["salt"] == s) == 18
                             for s in ("primary", "replication")))
    ck("arms complete", all(all(a in r["arms"] for a in ARMS) for r in rows))
    ck("class sizes", all(r["class_size"] == (6232 if r["k_declared"] == 2 else 219144)
                          for r in rows))
    ck("truth consistency", all(r["truth_consistent"] for r in rows))
    ck("class-greedy sound rows", all(r["arms"]["CLASS_GREEDY"]["size"] > 0 for r in rows))

    sa = summarize(rows)
    ck("summary primary", summarize(prow) == rep["summaries"]["primary"])
    ck("summary replication", summarize(rrow) == rep["summaries"]["replication"])
    ck("summary all", sa == rep["summaries"]["all"])
    H, verdict = decide(rows)
    ck("verdict", verdict == rep["verdict"])
    ck("hypotheses", all(H[k]["verdict"] == rep["hypotheses"][k]["verdict"] for k in H))
    ck("hypothesis details", all(H[k]["detail"] == rep["hypotheses"][k]["detail"] for k in H))

    f = rep["finding"]
    del_rows = [r for r in rows if r["arms"]["DELETION"]["uncovered"] is not None]
    del_mean = mean([r["arms"]["DELETION"]["size"] for r in del_rows])
    gm = sa["all"]["CLASS_GREEDY"]["mean_size"]
    expected = {
        "instances": len(rows),
        "class_k2_rules": 6232, "class_k3_rules": 219144,
        "deletion_instances": len(del_rows),
        "deletion_unsound": sum(1 for r in rows if (r["arms"]["DELETION"]["uncovered"] or 0) > 0),
        "class_greedy_unsound": sum(1 for r in rows if r["arms"]["CLASS_GREEDY"]["uncovered"] > 0),
        "class_greedy_mean_size": gm,
        "deletion_mean_size": del_mean,
        "class_greedy_trace_mean_size": sa["all"]["CLASS_GREEDY_TRACE"]["mean_size"],
        "mean_any_row_saving": round((del_mean - gm) / del_mean, 6) if del_mean else None,
        "t2_k2_greedy_mean": sa["conditions"]["T2_K2"]["CLASS_GREEDY"]["mean_size"],
        "t2_k3_greedy_mean": sa["conditions"]["T2_K3"]["CLASS_GREEDY"]["mean_size"],
        "t3_k3_greedy_mean": sa["conditions"]["T3_K3"]["CLASS_GREEDY"]["mean_size"],
        "slack_mean_extra_rows": mean([
            r["arms"]["CLASS_GREEDY"]["size"] - {x["world_seed"]: x for x in
                                                 [z for z in rows if z["condition"] == "T2_K2"]}[r["world_seed"]]["arms"]["CLASS_GREEDY"]["size"]
            for r in [z for z in rows if z["condition"] == "T2_K3"]
            if r["world_seed"] in {x["world_seed"]: x for x in [z for z in rows if z["condition"] == "T2_K2"]}]),
        "sample_one_t3_unsound": sa["conditions"]["T3_K3"]["SAMPLE_ONE"]["unsound"],
        "sample_one_t3_instances": sa["conditions"]["T3_K3"]["instances"],
        "sample_one_t3_mean_uncovered": sa["conditions"]["T3_K3"]["SAMPLE_ONE"]["mean_uncovered"],
        "sample_one_fitted_miss": sum(1 for r in rows if r["arms"]["SAMPLE_ONE"]["fitted_uncovered"] > 0),
        "sample_one_mean_size": sa["all"]["SAMPLE_ONE"]["mean_size"],
        "state_only_unsound": sa["all"]["STATE_ONLY"]["unsound"],
        "state_only_mean_uncovered": sa["all"]["STATE_ONLY"]["mean_uncovered"],
        "rand_matched_mean_uncovered": sa["all"]["RAND_MATCHED"]["mean_uncovered"],
        "rand_matched_mean_fraction": mean([r["arms"]["RAND_MATCHED"]["uncovered"] / r["wrong_rules"]
                                            for r in rows]),
        "trace_mean_size": sa["all"]["TRACE"]["mean_size"],
        "t2_k3_learner_accepted": sa["conditions"]["T2_K3"]["learner_accepted"],
    }
    ck("finding", all(f[k] == v for k, v in expected.items()))

    hl = man.get("headline") or {}
    for k in ("instances", "class_k2_rules", "class_k3_rules", "class_greedy_unsound",
              "deletion_unsound", "deletion_mean_size", "class_greedy_mean_size",
              "mean_any_row_saving", "t2_k2_greedy_mean", "t2_k3_greedy_mean",
              "slack_mean_extra_rows", "sample_one_t3_unsound", "sample_one_t3_instances",
              "sample_one_t3_mean_uncovered", "sample_one_fitted_miss", "state_only_unsound",
              "state_only_mean_uncovered", "rand_matched_mean_uncovered",
              "rand_matched_mean_fraction"):
        ck(f"headline {k}", hl.get(k) == expected[k])
    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in report_md)
    ck("public summary verdict", rep["verdict"] in public_md)
    ck("acceptance", acc["verdict"] == rep["verdict"]
       and acc["all_pass"] == (rep["verdict"] == "CLASS_CERTIFICATE_GENERALIZES_SUPPORTED"))
    ck("external", ext["status"] == "NOT_OBTAINED")
    ck("deviations recorded", dev.get("deviations") == [])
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
