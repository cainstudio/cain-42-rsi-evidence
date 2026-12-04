#!/usr/bin/env python3
"""E286 offline verifier. Recomputes every audit summary and hypothesis test; imports no CAIN code."""
import hashlib
import json
import math
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = {"world.py", "covers.py", "oracles.py", "learner.py", "audit.py", "run.py", "prereg.py"}
POLICIES = ("r20", "r40", "r80", "r120", "r160", "b40", "full")
PANELS = ("honest", "one_random", "one_targeted")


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


def binom_sf(b, n):
    if n == 0:
        return 1.0
    return sum(math.comb(n, k) for k in range(b, n + 1)) / (2 ** n)


def mcnemar(a, b):
    # a = r120 false flags, b = r20 false flags; the hypothesis is that r120 has fewer.
    a_only = sum(1 for x, y in zip(a, b) if x and not y)
    b_only = sum(1 for x, y in zip(a, b) if y and not x)
    n = a_only + b_only
    return {"r120_only_false": a_only, "r20_only_false": b_only, "n_discordant": n,
            "p_one_sided": binom_sf(b_only, n) if n else 1.0}


def summarize(rows):
    n = len(rows)
    return {"n": n, "claims": sum(1 for r in rows if r["claimed"]),
            "claim_correct": sum(1 for r in rows if r["claim_correct"]),
            "accepted": sum(1 for r in rows if r["accepted"]),
            "accepted_correct": sum(1 for r in rows if r["accepted_correct"]),
            "false_accept": sum(1 for r in rows if r["false_accept"]),
            "mean_audit_labels": sum(r["audit_labels"] for r in rows) / n,
            "mean_total_labels": sum(r["total_labels"] for r in rows) / n}


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(n, ok, d=""):
        c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})

    man = json.loads((B / "E286_MANIFEST.json").read_text())
    ck("status", man.get("status") == S)
    ck("label", man.get("label") in ("AUDIT_STRENGTH_SUPPORTED", "NOT_SUPPORTED"))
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
    extra = {"E286_MANIFEST.json", "E286_SIGNED_BODY.json", "E286_VERIFICATION_RESULTS.json", "MANIFEST.json",
             "MERKLE_ROOT.txt", "PUBLICATION.json", "E286_OMEGA_SEAL.json", "E286_TAMPER_RESULTS.json"}
    ck("no unlisted", not (present - set(files) - extra), sorted(present - set(files) - extra)[:5])
    ck("code withheld", not any((B / n).exists() for n in ENG))

    pre = json.loads((B / "E286_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E286_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E286_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E286_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E286_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(rev["salts"][k])) == pre["salt_commitment_sha256"][k] for k in rev["salts"]))
    ck("external not faked", json.loads((B / "E286_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")

    rec = rep["checkpoint"]
    d = B / "checkpoints" / "gen0"
    ck("checkpoint chain", d.exists() and sha((d / "candidates.json").read_bytes()) == rec["candidates_sha256"]
       and sha((d / "scores.json").read_bytes()) == rec["scores_sha256"])
    ch = json.loads((d / "chain.json").read_text())
    ck("checkpoint hash", sha(json.dumps({k: v for k, v in ch.items() if k != "hash"}, sort_keys=True).encode()) == ch["hash"])
    ck("resume", rep["hypotheses"]["H6_checkpoint_resume"].get("resume") is True)

    all_rows = []
    for salt, st in rep["sets"].items():
        rows = st["rows"]
        ck(f"{salt} n", len(rows) == 1008, len(rows))
        all_rows += rows
        for policy in POLICIES:
            sm = st["summary"][policy]
            exp = summarize([r for r in rows if r["policy"] == policy])
            ck(f"{salt} {policy} summary", exp == sm, f"{exp} vs {sm}")
            for panel in PANELS:
                k = f"{panel}|{policy}"
                exp = summarize([r for r in rows if r["policy"] == policy and r["panel"] == panel])
                ck(f"{salt} {k} summary", exp == st["summary"][k], f"{exp} vs {st['summary'][k]}")

    rows_p = rep["sets"]["primary"]["rows"]
    rows_r = rep["sets"]["replication"]["rows"]
    r160_false = sum(1 for r in all_rows if r["policy"] == "r160" and r["false_accept"])
    full_bad = [r for r in all_rows if r["policy"] == "full"
                and (r["false_accept"] or (r["accepted_correct"] != r["claim_correct"]))]
    f20 = {(r["panel"], r["world"]): r["false_accept"] for r in rows_p if r["policy"] == "r20"}
    f120 = {(r["panel"], r["world"]): r["false_accept"] for r in rows_p if r["policy"] == "r120"}
    keys = sorted(f20)
    mc = mcnemar([f120[k] for k in keys], [f20[k] for k in keys])
    H = rep["hypotheses"]
    ck("H3 violations", H["H3_full_protocol"]["violations"] == len(full_bad), f'{H["H3_full_protocol"]["violations"]} vs {len(full_bad)}')
    ck("H2 mcnemar", H["H2_r120_beats_r20"]["mcnemar"].get("r120_only_false") == mc["r120_only_false"] and H["H2_r120_beats_r20"]["mcnemar"].get("r20_only_false") == mc["r20_only_false"] and abs(H["H2_r120_beats_r20"]["mcnemar"].get("p_one_sided",-1) - mc["p_one_sided"]) < 1e-12, mc)
    p160 = rep["sets"]["primary"]["summary"]["one_random|r160"]
    q160 = rep["sets"]["replication"]["summary"]["one_random|r160"]
    exp = {"H1_r160_no_false": r160_false == 0,
           "H2_r120_beats_r20": mc["r20_only_false"] > mc["r120_only_false"] and mc["p_one_sided"] < 0.01,
           "H3_full_protocol": not full_bad,
           "H4_r160_keeps_true": p160["accepted_correct"] >= 38,
           "H5_replication": q160["false_accept"] == 0 and q160["accepted_correct"] >= 38,
           "H6_checkpoint_resume": H["H6_checkpoint_resume"].get("resume") is True}
    for k, ok in exp.items():
        want = "SUPPORTED" if ok else "NOT_SUPPORTED"
        ck(f"{k} verdict", H[k]["verdict"] == want, f'{H[k]["verdict"]} vs {want}')
    verdict = "AUDIT_STRENGTH_SUPPORTED" if all(exp.values()) else "NOT_SUPPORTED"
    ck("verdict", verdict == rep["verdict"] == man["label"], f'{verdict} vs {rep["verdict"]}')
    ck("decisions", len(all_rows) == 2016, len(all_rows))

    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e286.verify.v1", "checks": len(c), "passed": passed,
                      "failed": [x for x in c if not x["ok"]], "verdict": verdict}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
