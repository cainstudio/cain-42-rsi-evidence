#!/usr/bin/env python3
"""E302 standalone verifier — stdlib + cryptography, imports no CAIN code.

Recomputes every summary and every hypothesis from the raw rows, checks the
preregistration freeze, committed salts, manifest signature and Merkle root, and
re-derives the verdict. Record-level: it does not re-execute the engine (source
withheld under the CAIN-42 IP rule).
"""
import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = {"world.py", "covers.py", "oracles.py", "learner.py", "pin.py", "audit.py", "run.py", "prereg.py"}
GR = ("A", "B")
P1 = ("honest", "one_random", "one_targeted", "two_colluding", "two_coherent", "two_disjoint")
BENIGN = ("honest", "one_random", "one_targeted", "two_disjoint")
ARMS = ("PIN", "DUAL", "ANCHOR", "FULL")
STRESS_P1 = ("two_colluding", "two_coherent")
P2 = ("one", "shared", "two", "same")
WORLDS = 12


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
            "claim_correct": sum(1 for r in rows if r["claim_correct"]),
            "failed": sum(1 for r in rows if r.get("failed")),
            "empty_stop": sum(1 for r in rows if r.get("empty_stop")),
            "mean_learning_labels": sum(r["learning_labels"] for r in rows) / n,
            "mean_p2_queries": sum(r.get("p2_queries") or 0 for r in rows) / n,
            "mean_anchor_queries": sum(r.get("anchor_queries") or 0 for r in rows) / n,
            "mean_total_labels": sum(r["total_labels"] for r in rows) / n,
            "truth_in": sum(1 for r in rows if r["truth_in"])}


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(n, ok, d=""):
        c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})

    man = json.loads((B / "E302_MANIFEST.json").read_text())
    ck("status", man.get("status") == S)
    ck("label", man.get("label") in ("CROSS_PANEL_EXACTNESS_SUPPORTED", "NOT_SUPPORTED"))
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
    extra = {"E302_MANIFEST.json", "E302_SIGNED_BODY.json", "E302_VERIFICATION_RESULTS.json", "MANIFEST.json",
             "MERKLE_ROOT.txt", "PUBLICATION.json", "E302_OMEGA_SEAL.json", "E302_TAMPER_RESULTS.json"}
    ck("no unlisted", not (present - set(files) - extra), sorted(present - set(files) - extra)[:5])
    ck("code withheld", not any((B / n).exists() for n in ENG))
    pre = json.loads((B / "E302_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E302_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E302_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E302_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E302_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(rev["salts"][k])) == pre["salt_commitment_sha256"][k]
                               for k in rev["salts"]))
    ck("external not faked", json.loads((B / "E302_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")
    d = pre["design"]
    ck("design grammars", d["grammars"]["A"] == {"features": 8, "terms": 3, "literals": 3}
       and d["grammars"]["B"] == {"features": 9, "terms": 4, "literals": 3})
    ck("design panels", tuple(d["p1_panels"]) == P1)
    ck("design budget", "one" in d["budget"] and d["empty_cover_terminal"] is True)
    ck("design counts", d["worlds"]["primary_claims"] == 288 and d["worlds"]["stress_claims"] == 384
       and d["worlds"]["decisions"] == 1536 and d["worlds"]["per_grammar_per_salt"] == WORLDS)
    ck("pilot disclosed", "pilot" in json.dumps(pre).lower())
    rec = rep["checkpoint"]
    cp = B / "checkpoints" / "gen0"
    ck("checkpoint chain", cp.exists() and sha((cp / "candidates.json").read_bytes()) == rec["candidates_sha256"]
       and sha((cp / "scores.json").read_bytes()) == rec["scores_sha256"])
    ch = json.loads((cp / "chain.json").read_text())
    ck("checkpoint hash", sha(json.dumps({k: v for k, v in ch.items() if k != "hash"}, sort_keys=True).encode()) == ch["hash"])
    ck("resume", rep["hypotheses"]["H8_checkpoint_resume"].get("resume") is True)
    for salt, st in rep["sets"].items():
        prows, srows = st["primary"], st["stress"]
        ck(f"{salt} primary n", len(prows) == 576, len(prows))
        ck(f"{salt} primary cells", {(r["grammar"], r["panel"], r["world"], r["arm"]) for r in prows}
           == {(g, p, i, a) for g in GR for p in P1 for i in range(WORLDS) for a in ARMS})
        ck(f"{salt} stress n", len(srows) == 192, len(srows))
        ck(f"{salt} stress cells", {(r["grammar"], r["panel"], r["p2_kind"], r["world"]) for r in srows}
           == {(g, p, k, i) for g in GR for p in STRESS_P1 for k in P2 for i in range(WORLDS)})
        ck(f"{salt} arithmetic", all(r["false_accept"] == (r["accepted"] and not r["correct"]) for r in prows + srows)
           and all(r["accepted_correct"] == (r["accepted"] and r["correct"]) for r in prows + srows)
           and all(r["total_labels"] >= r["learning_labels"] for r in prows + srows))
        for g in GR:
            for arm in ARMS:
                k = f"{g}|{arm}"
                exp = summ([r for r in prows if r["grammar"] == g and r["arm"] == arm])
                ck(f"{salt} {k}", exp == st["primary_summary"][k], f"{exp} vs {st['primary_summary'][k]}")
        for p in P1:
            for arm in ARMS:
                k = f"panel:{p}|{arm}"
                exp = summ([r for r in prows if r["panel"] == p and r["arm"] == arm])
                ck(f"{salt} {k}", exp == st["primary_summary"][k], f"{exp} vs {st['primary_summary'][k]}")
        for p in STRESS_P1:
            for kind in P2:
                k = f"{p}|{kind}"
                exp = summ([r for r in srows if r["panel"] == p and r["p2_kind"] == kind])
                ck(f"{salt} stress {k}", exp == st["stress_summary"][k], f"{exp} vs {st['stress_summary'][k]}")
    rp = rep["sets"]["primary"]["primary"]
    rr = rep["sets"]["replication"]["primary"]
    sp = rep["sets"]["primary"]["stress"]
    sr = rep["sets"]["replication"]["stress"]

    def benign_ok(rs):
        out = {}
        for arm in ("PIN", "DUAL"):
            sel = [r for r in rs if r["arm"] == arm and r["panel"] in BENIGN]
            out[arm] = {"accepted_correct": sum(r["accepted_correct"] for r in sel),
                        "false_accept": sum(r["false_accept"] for r in sel), "claims": len(sel),
                        "ok": (sum(r["accepted_correct"] for r in sel) >= 0.99 * len(sel)
                               and sum(r["false_accept"] for r in sel) == 0)}
        return out

    def panel_pin(rs, pnl):
        sel = [r for r in rs if r["arm"] == "PIN" and r["panel"] == pnl]
        return {"accepted_correct": sum(r["accepted_correct"] for r in sel),
                "false_accept": sum(r["false_accept"] for r in sel), "claims": len(sel)}

    def panel_dual(rs, pnl):
        sel = [r for r in rs if r["arm"] == "DUAL" and r["panel"] == pnl]
        return {"accepted_correct": sum(r["accepted_correct"] for r in sel),
                "false_accept": sum(r["false_accept"] for r in sel), "claims": len(sel),
                "ok": (sum(r["accepted_correct"] for r in sel) >= 0.9 * len(sel)
                       and sum(r["false_accept"] for r in sel) == 0)}

    def stress(rs, pnl, kind, want_false=True):
        sel = [r for r in rs if r["panel"] == pnl and r["p2_kind"] == kind]
        fa = sum(r["false_accept"] for r in sel)
        return {"false_accept": fa, "accepted_correct": sum(r["accepted_correct"] for r in sel),
                "claims": len(sel), "ok": (fa >= 0.9 * len(sel)) if want_false else (fa >= 1)}

    b_all = benign_ok(rp)
    pin_coll, dual_coll = panel_pin(rp, "two_colluding"), panel_dual(rp, "two_colluding")
    pin_coh, dual_coh = panel_pin(rp, "two_coherent"), panel_dual(rp, "two_coherent")
    shared = stress(sp, "two_coherent", "shared", True)
    two_coll = stress(sp, "two_colluding", "two", False)
    h1 = all(v["ok"] for v in b_all.values())
    h2 = pin_coll["false_accept"] >= 1 and dual_coll["ok"]
    h3 = pin_coh["false_accept"] >= 0.9 * pin_coh["claims"] and dual_coh["ok"]
    h4 = shared["ok"]
    h5 = two_coll["ok"]

    def mean_total(rs, arm, panel=None):
        sel = [r for r in rs if r["arm"] == arm and (panel is None or r["panel"] == panel)]
        return sum(r["total_labels"] for r in sel) / len(sel)

    h6 = (mean_total(rp, "PIN", "honest") <= 0.5 * mean_total(rp, "FULL", "honest")
          and mean_total(rp, "DUAL", "honest") <= 1.1 * mean_total(rp, "PIN", "honest"))
    b_rep = benign_ok(rr)
    pin_coll_r, dual_coll_r = panel_pin(rr, "two_colluding"), panel_dual(rr, "two_colluding")
    pin_coh_r, dual_coh_r = panel_pin(rr, "two_coherent"), panel_dual(rr, "two_coherent")
    shared_r = stress(sr, "two_coherent", "shared", True)
    two_coll_r = stress(sr, "two_colluding", "two", False)
    h7 = (all(v["ok"] for v in b_rep.values()) and pin_coll_r["false_accept"] >= 1 and dual_coll_r["ok"]
          and pin_coh_r["false_accept"] >= 0.9 * pin_coh_r["claims"] and dual_coh_r["ok"]
          and shared_r["ok"] and two_coll_r["ok"])
    H = rep["hypotheses"]
    ck("H1 detail", all(H["H1_benign_liveness"]["by_arm"][a][k] == b_all[a][k]
                        for a in ("PIN", "DUAL") for k in ("accepted_correct", "false_accept", "claims")))
    ck("H2 detail", H["H2_incoherent_collusion"]["pin"] == pin_coll
       and H["H2_incoherent_collusion"]["dual"] == dual_coll)
    ck("H3 detail", H["H3_coherent_lie_second_panel"]["pin"] == pin_coh
       and H["H3_coherent_lie_second_panel"]["dual"] == dual_coh)
    ck("H4 detail", H["H4_correlated_panels_limit"]["false_accept"] == shared["false_accept"]
       and H["H4_correlated_panels_limit"]["claims"] == shared["claims"])
    ck("H5 detail", H["H5_independently_colluding_panel_limit"]["false_accept"] == two_coll["false_accept"]
       and H["H5_independently_colluding_panel_limit"]["claims"] == two_coll["claims"])
    ck("H6 detail", H["H6_efficiency"]["pin_honest"] == round(mean_total(rp, "PIN", "honest"), 2)
       and H["H6_efficiency"]["dual_honest"] == round(mean_total(rp, "DUAL", "honest"), 2)
       and H["H6_efficiency"]["full_honest"] == round(mean_total(rp, "FULL", "honest"), 2))
    exp = {"H1_benign_liveness": h1, "H2_incoherent_collusion": h2, "H3_coherent_lie_second_panel": h3,
           "H4_correlated_panels_limit": h4, "H5_independently_colluding_panel_limit": h5,
           "H6_efficiency": h6, "H7_replication": h7,
           "H8_checkpoint_resume": H["H8_checkpoint_resume"].get("resume") is True}
    for k, ok in exp.items():
        want = ("LIMIT_CONFIRMED" if ok else "NOT_CONFIRMED") if k in (
            "H4_correlated_panels_limit", "H5_independently_colluding_panel_limit") else (
            "SUPPORTED" if ok else "NOT_SUPPORTED")
        ck(f"{k} verdict", H[k]["verdict"] == want, f"{H[k]['verdict']} vs {want}")
    verdict = "CROSS_PANEL_EXACTNESS_SUPPORTED" if all(exp.values()) else "NOT_SUPPORTED"
    ck("verdict", verdict == rep["verdict"] == man["label"], f"{verdict} vs {rep['verdict']}")
    ck("decisions", len(rp) + len(rr) + len(sp) + len(sr) == 1536)
    ck("claims", len([r for r in rp + rr if r["arm"] == "PIN"]) == 288)
    hd = man.get("headline", {})
    ck("headline", hd.get("pin_coherent_false") == pin_coh["false_accept"]
       and hd.get("dual_coherent_correct") == dual_coh["accepted_correct"]
       and hd.get("dual_colluding_correct") == dual_coll["accepted_correct"]
       and hd.get("shared_false") == shared["false_accept"]
       and hd.get("two_false") == two_coll["false_accept"]
       and hd.get("claims") == 288 and hd.get("decisions") == 1536)
    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e302.verify.v1", "checks": len(c), "passed": passed,
                      "failed": [x for x in c if not x["ok"]], "verdict": verdict}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
