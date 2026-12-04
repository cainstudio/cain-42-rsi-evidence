#!/usr/bin/env python3
"""E283 offline verifier. Recomputes all cells and hypothesis tests from per-episode rows;
imports no CAIN code."""
import hashlib
import json
import math
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = {"world.py", "covers.py", "oracles.py", "learner.py", "run.py", "prereg.py"}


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


def sign_test(a, b):
    wins = sum(1 for x, y in zip(a, b) if x < y)
    losses = sum(1 for x, y in zip(a, b) if x > y)
    return {"gated_fewer": wins, "random_fewer": losses, "ties": len(a) - wins - losses,
            "p_one_sided": binom_sf(wins, wins + losses) if wins + losses else 1.0}


def mcnemar(a, b):
    oa = sum(1 for x, y in zip(a, b) if x and not y)
    ob = sum(1 for x, y in zip(a, b) if y and not x)
    return {"gated_only": oa, "plain_only": ob, "p_one_sided": binom_sf(oa, oa + ob) if oa + ob else 1.0}


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(n, ok, d=""):
        c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})

    man = json.loads((B / "E283_MANIFEST.json").read_text())
    ck("status", man.get("status") == S)
    ck("label", man.get("label") in ("AUDIT_GATED_ACTIVE_SUPPORTED", "NOT_SUPPORTED"))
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
    extra = {"E283_MANIFEST.json", "E283_SIGNED_BODY.json", "E283_VERIFICATION_RESULTS.json", "MANIFEST.json",
             "MERKLE_ROOT.txt", "PUBLICATION.json", "E283_OMEGA_SEAL.json", "E283_TAMPER_RESULTS.json"}
    ck("no unlisted", not (present - set(files) - extra), sorted(present - set(files) - extra)[:5])
    ck("code withheld", not any((B / n).exists() for n in ENG))

    pre = json.loads((B / "E283_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E283_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E283_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E283_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E283_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(rev["salts"][k])) == pre["salt_commitment_sha256"][k] for k in rev["salts"]))
    ck("external not faked", json.loads((B / "E283_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")

    rec = rep["checkpoint"]
    d = B / "checkpoints" / "gen0"
    ck("checkpoint chain", d.exists() and sha((d / "candidates.json").read_bytes()) == rec["candidates_sha256"]
       and sha((d / "scores.json").read_bytes()) == rec["scores_sha256"])
    ch = json.loads((d / "chain.json").read_text())
    ck("checkpoint hash", sha(json.dumps({k: v for k, v in ch.items() if k != "hash"}, sort_keys=True).encode()) == ch["hash"])
    ck("resume", rep["hypotheses"]["H8_checkpoint_resume"].get("resume") is True)

    total_false = 0
    total_ep = 0
    for salt, st in rep["sets"].items():
        ck(f"{salt} cells", len(st["cells"]) == 9, len(st["cells"]))
        for cell, v in st["cells"].items():
            rr = v["rows"]
            sm = v["summary"]
            total_ep += len(rr)
            ck(f"{salt} {cell} n", len(rr) == 48 and sm.get("n") == len(rr), f'{sm.get("n")} vs {len(rr)}')
            ck(f"{salt} {cell} correct", sum(1 for r in rr if r["correct"]) == sm["correct"])
            ck(f"{salt} {cell} verified", sum(1 for r in rr if r["verified"]) == sm["verified"])
            ck(f"{salt} {cell} false", sum(1 for r in rr if r["false_accept"]) == sm["false_accept"])
            ck(f"{salt} {cell} accepted", sum(1 for r in rr if r["accepted"]) == sm["accepted"])
            ck(f"{salt} {cell} labels", abs(sum(r["learning_labels"] + r["pre_audit_labels"] for r in rr) / len(rr) - sm["mean_labels_to_claim"]) < 1e-12)
            ck(f"{salt} {cell} total", abs(sum(r["total_labels"] for r in rr) / len(rr) - sm["mean_total_labels"]) < 1e-12)
            total_false += sm["false_accept"]

    def cell(salt, panel, arm):
        return rep["sets"][salt]["cells"][f"{panel}|{arm}"]

    H = rep["hypotheses"]
    p = cell("primary", "one_random", "gated")["summary"]
    pl = cell("primary", "one_random", "plain")["summary"]
    r = cell("primary", "one_random", "random")["summary"]
    g_rows = cell("primary", "one_random", "gated")["rows"]
    p_rows = cell("primary", "one_random", "plain")["rows"]
    r_rows = cell("primary", "one_random", "random")["rows"]
    mc = mcnemar([x["correct"] for x in g_rows], [x["correct"] for x in p_rows])
    st = sign_test([x["learning_labels"] + x["pre_audit_labels"] for x in g_rows],
                   [x["learning_labels"] + x["pre_audit_labels"] for x in r_rows])
    red = 1 - p["mean_labels_to_claim"] / r["mean_labels_to_claim"]
    ck("H2 mcnemar", H["H2_beats_plain"]["mcnemar"] == mc, mc)
    ck("H3 sign", H["H3_keeps_efficiency"]["sign_test"] == st, st)
    ck("H5 false", H["H5_no_false_accept"]["false_accepts"] == total_false, f"{total_false} vs {H['H5_no_false_accept']['false_accepts']}")
    ck("episodes", total_ep == 864, total_ep)

    h1 = p["verified"] >= 45
    h2 = mc["gated_only"] > mc["plain_only"] and mc["p_one_sided"] < 0.05
    h3 = red >= 0.15 and st["gated_fewer"] > st["random_fewer"] and st["p_one_sided"] < 0.01
    rp = cell("replication", "one_random", "gated")["summary"]
    rpl = cell("replication", "one_random", "plain")["summary"]
    rr = cell("replication", "one_random", "random")["summary"]
    rg = cell("replication", "one_random", "gated")["rows"]
    rplr = cell("replication", "one_random", "plain")["rows"]
    rrr = cell("replication", "one_random", "random")["rows"]
    rmc = mcnemar([x["correct"] for x in rg], [x["correct"] for x in rplr])
    rst = sign_test([x["learning_labels"] + x["pre_audit_labels"] for x in rg],
                    [x["learning_labels"] + x["pre_audit_labels"] for x in rrr])
    rred = 1 - rp["mean_labels_to_claim"] / rr["mean_labels_to_claim"]
    h4 = (rp["verified"] >= 45 and rmc["gated_only"] > rmc["plain_only"] and rmc["p_one_sided"] < 0.05
          and rred >= 0.15 and rst["p_one_sided"] < 0.01)
    h5 = total_false == 0
    h6 = cell("primary", "honest", "gated")["summary"]["verified"] >= 47
    h7 = cell("primary", "one_targeted", "gated")["summary"]["verified"] >= 45
    h8 = H["H8_checkpoint_resume"].get("resume") is True
    exp = {"H1_gated_verifies": h1, "H2_beats_plain": h2, "H3_keeps_efficiency": h3,
           "H4_replication": h4, "H5_no_false_accept": h5, "H6_honest": h6,
           "H7_targeted": h7, "H8_checkpoint_resume": h8}
    for k, ok in exp.items():
        want = "SUPPORTED" if ok else "NOT_SUPPORTED"
        ck(f"{k} verdict", H[k]["verdict"] == want, f'{H[k]["verdict"]} vs {want}')
    verdict = "AUDIT_GATED_ACTIVE_SUPPORTED" if all(exp.values()) else "NOT_SUPPORTED"
    ck("verdict", verdict == rep["verdict"] == man["label"], f'{verdict} vs {rep["verdict"]}')

    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e283.verify.v1", "checks": len(c), "passed": passed,
                      "failed": [x for x in c if not x["ok"]], "verdict": verdict}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
