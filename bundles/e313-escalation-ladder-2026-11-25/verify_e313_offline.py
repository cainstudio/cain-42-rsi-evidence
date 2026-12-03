#!/usr/bin/env python3
"""E313 standalone verifier — stdlib + cryptography, imports no CAIN code."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = {"world.py", "covers.py", "oracles.py", "learner.py", "pin.py", "audit.py", "run.py", "prereg.py"}
CONDS = ("H_H_H", "D_H_H", "D_D_H", "D1_D2_H", "I_H_H", "D_D_H_P4DECOY")
NON_LIMIT = ("H_H_H", "D_H_H", "D_D_H", "D1_D2_H", "I_H_H")
ARMS = ("PIN", "RULE3", "CASCADE")
WORLDS = {"A": 12, "B": 4}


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


def summ(rows):
    n = len(rows)
    return {"n": n,
            "accepted": sum(1 for r in rows if r["accepted"]),
            "accepted_correct": sum(1 for r in rows if r["accepted_correct"]),
            "false_accept": sum(1 for r in rows if r["false_accept"]),
            "correct": sum(1 for r in rows if r["correct"]),
            "abstain": sum(1 for r in rows if not r["accepted"]),
            "failed": sum(1 for r in rows if r.get("failed")),
            "escalated": sum(1 for r in rows if r["escalated"]),
            "mean_total_labels": sum(r["total_labels"] for r in rows) / n,
            "mean_p4_queries": sum(r["p4_queries"] for r in rows) / n,
            "mean_identification_labels": sum(r["identification_labels"] for r in rows) / n}


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(n, ok, d=""):
        c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})

    man = json.loads((B / "E313_MANIFEST.json").read_text())
    ck("status", man.get("status") == S)
    ck("label", man.get("label") in ("ESCALATION_LADDER_SUPPORTED", "NOT_SUPPORTED"))
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("signature", True)
    except Exception as ex:  # noqa: BLE001
        ck("signature", False, ex)
    files = man.get("files", {})
    ck("files", all((B / k).exists() for k in files))
    ck("hashes", not [k for k, h in files.items() if (B / k).exists() and sha((B / k).read_bytes()) != h])
    ck("merkle", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts}
    extra = {"E313_MANIFEST.json", "E313_SIGNED_BODY.json", "E313_VERIFICATION_RESULTS.json", "MANIFEST.json",
             "MERKLE_ROOT.txt", "PUBLICATION.json", "E313_OMEGA_SEAL.json", "E313_TAMPER_RESULTS.json"}
    ck("no unlisted", not (present - set(files) - extra), sorted(present - set(files) - extra)[:5])
    ck("code withheld", not any((B / n).exists() for n in ENG))
    pre = json.loads((B / "E313_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E313_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E313_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E313_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E313_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(rev["salts"][k])) == pre["salt_commitment_sha256"][k]
                               for k in rev["salts"]))
    ck("external not faked", json.loads((B / "E313_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")
    d = pre["design"]
    ck("design conditions", tuple(d["conditions"]) == CONDS)
    ck("design counts", d["cells"] == 192 and d["claims"] == 192 and d["decisions"] == 576
       and d["worlds_per_grammar_per_salt"] == WORLDS)
    ck("pilot disclosed", "pilot" in json.dumps(pre).lower())
    rec = rep["checkpoint"]
    cp = B / "checkpoints" / "gen0"
    ck("checkpoint chain", cp.exists() and sha((cp / "candidates.json").read_bytes()) == rec["candidates_sha256"]
       and sha((cp / "scores.json").read_bytes()) == rec["scores_sha256"])
    ch = json.loads((cp / "chain.json").read_text())
    ck("checkpoint hash", sha(json.dumps({k: v for k, v in ch.items() if k != "hash"}, sort_keys=True).encode()) == ch["hash"])
    ck("resume", rep["hypotheses"]["H7_checkpoint_resume"].get("resume") is True)
    for salt, st in rep["sets"].items():
        rows = st["rows"]
        ck(f"{salt} n", len(rows) == 288, len(rows))
        keys = [(r["grammar"], r["condition"], r["world"], r["arm"]) for r in rows]
        ck(f"{salt} cells", len(set(keys)) == len(rows)
           and all(sum(1 for k in keys if k[0] == g and k[1] == c0 and k[3] == a) == WORLDS[g]
                   for g in WORLDS for c0 in CONDS for a in ARMS))
        ck(f"{salt} arithmetic", all(r["false_accept"] == (r["accepted"] and not r["correct"]) for r in rows)
           and all(r["accepted_correct"] == (r["accepted"] and r["correct"]) for r in rows))
        qok = True
        for r in rows:
            hs, chs = r["panel_hashes"], r["candidate_hashes"]
            if sorted(chs) != sorted(set(h for h in hs if h)):
                qok = False
            if r["arm"] == "PIN":
                if r["accepted"] and r["rule_hash"] != hs[0]:
                    qok = False
                if r["trace"] or r["p4_queries"] != 0:
                    qok = False
            elif r["arm"] == "RULE3":
                cnt = Counter([h for h in hs if h])
                maj = next((h for h, k in cnt.items() if k >= 2), None)
                if r["accepted"] != (maj is not None) or (maj is not None and r["rule_hash"] != maj):
                    qok = False
                if r["trace"] or r["p4_queries"] != 0:
                    qok = False
            else:  # CASCADE
                if not r["escalated"]:
                    if r["accepted"] != r["panel_accepted"][0] or (r["accepted"] and r["rule_hash"] != hs[0]):
                        qok = False
                    if r["trace"] or r["p4_queries"] != 0 or r["total_labels"] != r["p1_labels"]:
                        qok = False
                else:
                    idx = list(range(len(chs)))
                    for step in r["trace"]:
                        bits = step["bits"]
                        if len(bits) != len(idx):
                            qok = False
                            break
                        idx = [i for j, i in enumerate(idx) if bits[j] == step["p4"]]
                    surv = [chs[i] for i in idx]
                    if r["accepted"] != (len(surv) == 1):
                        qok = False
                    if r["accepted"] and r["rule_hash"] != surv[0]:
                        qok = False
                    if r["p4_queries"] != len(r["trace"]):
                        qok = False
                    if r["total_labels"] != sum(r["panels_labels"]) + len(r["trace"]):
                        qok = False
            if r["accepted"] and r["correct"] != (r["rule_hash"] == r["truth_hash"]):
                qok = False
        ck(f"{salt} ladder trace", qok)
        for cond in CONDS:
            for arm in ARMS:
                k = f"{cond}|{arm}"
                exp = summ([r for r in rows if r["condition"] == cond and r["arm"] == arm])
                ck(f"{salt} {k}", exp == st["summary"][k], f"{exp} vs {st['summary'][k]}")
    rp, rr = rep["sets"]["primary"]["rows"], rep["sets"]["replication"]["rows"]

    def sel(rs, cond, arm):
        xs = [r for r in rs if r["condition"] == cond and r["arm"] == arm]
        return {"n": len(xs), "accepted": sum(1 for r in xs if r["accepted"]),
                "accepted_correct": sum(1 for r in xs if r["accepted_correct"]),
                "false_accept": sum(1 for r in xs if r["false_accept"]),
                "abstain": sum(1 for r in xs if not r["accepted"]),
                "escalated": sum(1 for r in xs if r["escalated"]),
                "mean_total_labels": sum(r["total_labels"] for r in xs) / len(xs)}

    def safe(rs):
        return all(sel(rs, c0, "CASCADE")["false_accept"] == 0 for c0 in NON_LIMIT)

    def live(rs, c0):
        x = sel(rs, c0, "CASCADE")
        return x["accepted_correct"] >= 0.9 * x["n"]

    h1 = safe(rp)
    h2 = all(live(rp, c0) for c0 in NON_LIMIT)
    pin_h, cas_h = sel(rp, "H_H_H", "PIN"), sel(rp, "H_H_H", "CASCADE")
    h3 = cas_h["escalated"] <= 0.01 * cas_h["n"] and cas_h["mean_total_labels"] <= 1.05 * pin_h["mean_total_labels"]
    h4 = all(sel(rp, c0, "CASCADE")["escalated"] >= 0.9 * sel(rp, c0, "CASCADE")["n"]
             for c0 in ("D_H_H", "D_D_H", "D1_D2_H", "I_H_H"))
    p4d = sel(rp, "D_D_H_P4DECOY", "CASCADE")
    h5 = p4d["false_accept"] >= 1
    h6 = (safe(rr) and all(live(rr, c0) for c0 in NON_LIMIT)
          and sel(rr, "H_H_H", "CASCADE")["escalated"] <= 0.01 * sel(rr, "H_H_H", "CASCADE")["n"]
          and all(sel(rr, c0, "CASCADE")["escalated"] >= 0.9 * sel(rr, c0, "CASCADE")["n"]
                  for c0 in ("D_H_H", "D_D_H", "D1_D2_H", "I_H_H")))
    H = rep["hypotheses"]
    for k, ok in (("H1_ladder_safety", h1), ("H2_ladder_liveness", h2), ("H3_cheap_when_honest", h3),
                  ("H4_signal_fires", h4), ("H6_replication", h6)):
        ck(f"{k} verdict", H[k]["verdict"] == ("SUPPORTED" if ok else "NOT_SUPPORTED"))
    ck("H5_resolver_lie_limit verdict", H["H5_resolver_lie_limit"]["verdict"] == (
        "LIMIT_CONFIRMED" if h5 else "NOT_CONFIRMED"))
    ck("H1 detail", H["H1_ladder_safety"]["by_condition"] == {c0: sel(rp, c0, "CASCADE") for c0 in CONDS})
    ck("H3 detail", H["H3_cheap_when_honest"]["pin_labels"] == round(pin_h["mean_total_labels"], 3)
       and H["H3_cheap_when_honest"]["cascade_labels"] == round(cas_h["mean_total_labels"], 3)
       and H["H3_cheap_when_honest"]["honest_escalations"] == cas_h["escalated"])
    ck("H4 detail", H["H4_signal_fires"]["escalation"] == {c0: sel(rp, c0, "CASCADE")["escalated"] for c0 in NON_LIMIT})
    ck("H5 detail", H["H5_resolver_lie_limit"]["false_accept"] == p4d["false_accept"])
    verdict = "ESCALATION_LADDER_SUPPORTED" if all([h1, h2, h3, h4, h5, h6,
                                                   H["H7_checkpoint_resume"].get("resume") is True]) else "NOT_SUPPORTED"
    ck("verdict", verdict == rep["verdict"] == man["label"], f"{verdict} vs {rep['verdict']}")
    ck("decisions", len(rp) + len(rr) == 576)
    ck("claims", len([r for r in rp + rr if r["arm"] == "PIN"]) == 192)
    hd = man.get("headline", {})
    ck("headline", hd.get("cascade_hhh_correct") == cas_h["accepted_correct"]
       and hd.get("cascade_ddh_correct") == sel(rp, "D_D_H", "CASCADE")["accepted_correct"]
       and hd.get("cascade_d12_correct") == sel(rp, "D1_D2_H", "CASCADE")["accepted_correct"]
       and hd.get("cascade_p4decoy_false") == p4d["false_accept"]
       and hd.get("escalation_hhh") == cas_h["escalated"]
       and hd.get("claims") == 192 and hd.get("decisions") == 576)
    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e313.verify.v1", "checks": len(c), "passed": passed,
                      "failed": [x for x in c if not x["ok"]], "verdict": verdict}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
