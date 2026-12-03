#!/usr/bin/env python3
"""E275 offline verifier. Recomputes the primary/partial summaries and cost from shipped rows
and the API ledger; imports no CAIN code."""
import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = {"world.py", "active.py", "model.py", "run.py", "prereg.py"}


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


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(n, ok, d=""):
        c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})

    man = json.loads((B / "E275_MANIFEST.json").read_text())
    ck("status", man.get("status") == S)
    ck("label", man.get("label") in ("NOT_SUPPORTED", "MODEL_PRIOR_ACTIVE_SUPPORTED"))
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("signature", True)
    except Exception as ex:
        ck("signature", False, ex)
    files = man.get("files", {})
    ck("files", all((B / k).exists() for k in files))
    ck("hashes", not [k for k, h in files.items() if (B / k).exists() and sha((B / k).read_bytes()) != h])
    ck("merkle", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts}
    extra = {"E275_MANIFEST.json", "E275_SIGNED_BODY.json", "E275_VERIFICATION_RESULTS.json", "MANIFEST.json",
             "MERKLE_ROOT.txt", "PUBLICATION.json", "E275_OMEGA_SEAL.json", "E275_TAMPER_RESULTS.json"}
    ck("no unlisted", not (present - set(files) - extra), sorted(present - set(files) - extra)[:5])
    ck("code withheld", not any((B / n).exists() for n in ENG))

    pre = json.loads((B / "E275_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E275_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E275_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E275_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E275_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(rev["salts"][k])) == pre["salt_commitment_sha256"][k] for k in rev["salts"]))
    ck("external not faked", json.loads((B / "E275_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")

    rec = rep["checkpoint"]
    d = B / "checkpoints" / "gen0"
    ck("checkpoint chain", d.exists() and sha((d / "candidates.json").read_bytes()) == rec["candidates_sha256"]
       and sha((d / "scores.json").read_bytes()) == rec["scores_sha256"])
    ch = json.loads((d / "chain.json").read_text())
    ck("checkpoint hash", sha(json.dumps({k: v for k, v in ch.items() if k != "hash"}, sort_keys=True).encode()) == ch["hash"])
    ck("resume", rep["hypotheses"]["H8_checkpoint_resume"].get("resume") is True)

    rows = json.loads((B / "E275_ROWS.json").read_text())
    ck("primary n", len(rows["primary"]) == 50, len(rows["primary"]))
    ck("replication partial", 0 < len(rows["replication"]) < 50, len(rows["replication"]))
    for name in ("primary", "replication"):
        rr = rows[name]
        sm = rep["sets"][name]["summary"]
        acc = sum(r["model"]["accuracy"] for r in rr) / len(rr)
        ck(f"{name} model acc", abs(acc - sm["model_accuracy"]) < 1e-12)
        ck(f"{name} valid", sum(1 for r in rr if r["model"]["valid"]) == sm["model_valid"])
        ck(f"{name} exact", sum(1 for r in rr if r["model"]["exact"]) == sm["model_exact"])
        ck(f"{name} hybrid id", sum(1 for r in rr if r["hybrid"]["identified"]) == sm["hybrid_identified"])
        ck(f"{name} pure id", sum(1 for r in rr if r["pure"]["identified"]) == sm["pure_identified"])
        ck(f"{name} random id", sum(1 for r in rr if r["random"]["identified"]) == sm["random_identified"])
        ck(f"{name} hybrid mean", abs(sum(r["hybrid"]["queries"] for r in rr) / len(rr) - sm["hybrid_mean"]) < 1e-12)
        ck(f"{name} pure mean", abs(sum(r["pure"]["queries"] for r in rr) / len(rr) - sm["pure_mean"]) < 1e-12)
        ck(f"{name} table", abs(sum(r["table_accuracy"] for r in rr) / len(rr) - sm["table_accuracy"]) < 1e-12)

    p = rep["sets"]["primary"]["summary"]
    q = rep["sets"]["replication"]["summary"]
    H = rep["hypotheses"]
    h1 = p["model_accuracy"] >= 0.82
    h2 = p["model_accuracy"] - p["random_rule_accuracy"] >= 0.15
    h3 = p["hybrid_identified"] >= 45
    h4 = p["hybrid_mean"] <= 1.10 * p["pure_mean"]
    h5 = "INCOMPLETE_BUDGET" if len(rows["replication"]) < 50 else (
        "SUPPORTED" if (q["model_accuracy"] >= 0.82 and q["hybrid_identified"] >= 45 and q["hybrid_mean"] <= 1.10 * q["pure_mean"]) else "NOT_SUPPORTED")
    cap_at = any(r[arm]["identified"] and r[arm].get("cap_at_identification")
                 for st_ in ("primary", "replication") for r in rows[st_] for arm in ("pure", "hybrid", "random"))
    exact_ok = all((not r[arm]["identified"] or r[arm]["exact_at_end"])
                   for st_ in ("primary", "replication") for r in rows[st_] for arm in ("pure", "hybrid", "random"))
    h6 = (not cap_at) and exact_ok
    b = rep["budget"]
    h7 = b["settled_usd"] <= b["cap_usd"] and b["completed_requests"] == 100
    h8 = H["H8_checkpoint_resume"].get("resume") is True
    exp = {"H1_model_accuracy": "SUPPORTED" if h1 else "NOT_SUPPORTED",
           "H2_model_gt_random": "SUPPORTED" if h2 else "NOT_SUPPORTED",
           "H3_hybrid_exact": "SUPPORTED" if h3 else "NOT_SUPPORTED",
           "H4_hybrid_non_inferior": "SUPPORTED" if h4 else "NOT_SUPPORTED",
           "H5_replication": h5,
           "H6_exactness": "SUPPORTED" if h6 else "NOT_SUPPORTED",
           "H7_cost": "SUPPORTED" if h7 else "NOT_SUPPORTED",
           "H8_checkpoint_resume": "SUPPORTED" if h8 else "NOT_SUPPORTED"}
    for k, want in exp.items():
        ck(f"{k} verdict", H[k]["verdict"] == want, f'{H[k]["verdict"]} vs {want}')
    verdict = "MODEL_PRIOR_ACTIVE_SUPPORTED" if all(v == "SUPPORTED" for v in exp.values()) else "NOT_SUPPORTED"
    ck("verdict", verdict == rep["verdict"] == man["label"], f'{verdict} vs {rep["verdict"]}')
    ck("budget stop", rep.get("label") == "NOT_SUPPORTED_BUDGET_STOP" and b["completed_requests"] < 100, b)

    ledger = [json.loads(l) for l in (B / "E275_API_LEDGER.jsonl").read_text().splitlines()]
    settled = [x for x in ledger if x.get("event") == "settle"]
    spent = sum(x.get("usd", 0) for x in settled)
    ck("ledger calls", len(settled) == b["completed_requests"], f"{len(settled)} vs {b['completed_requests']}")
    ck("ledger spend", abs(spent - b["settled_usd"]) < 1e-6, f"{spent} vs {b['settled_usd']}")
    ck("cap respected", spent <= b["cap_usd"] + 1e-9, spent)
    ck("no key in bundle", not any("sk-ant-" in p.read_text(errors="ignore")
                                  for p in B.rglob("*") if p.is_file() and p.suffix in (".json", ".jsonl", ".md", ".txt")))

    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e275.verify.v1", "checks": len(c), "passed": passed,
                      "failed": [x for x in c if not x["ok"]], "verdict": verdict}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
