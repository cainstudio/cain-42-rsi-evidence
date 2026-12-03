#!/usr/bin/env python3
"""E419-M v2 standalone verifier — imports no CAIN code (stdlib + cryptography only).

Recomputes the deterministic class table, re-runs the rank-reliability and split-half
Monte Carlo independently, re-verifies every memory signature and hash-chain link, checks
the salt commitment and freeze, and re-applies every hypothesis rule. A tampered row,
signature, number or verdict must fail.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

CHECKS: list[tuple[str, bool, str]] = []


def ck(name, cond, detail=""):
    CHECKS.append((name, bool(cond), str(detail)))


def sha(b):
    return hashlib.sha256(b.encode() if isinstance(b, str) else b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def merkle(hs):
    l = sorted(hs)
    if not l:
        return sha(b"")
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0]


def L(p):
    return json.loads(Path(p).read_text())


def matrix(rows, procs):
    m = {p: {} for p in procs}
    for r in rows:
        m[r["procedure"]][r["world"]] = int(r["accepted"])
    return m


def means(m, procs, ids):
    return {p: sum(m[p][i] for i in ids) / len(ids) for p in procs}


def avg_ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    ps = sorted(set(a) & set(b))
    x, y = [a[p] for p in ps], [b[p] for p in ps]
    rx, ry = avg_ranks(x), avg_ranks(y)
    n = len(ps)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
    dx = math.sqrt(sum((v - mx) ** 2 for v in rx))
    dy = math.sqrt(sum((v - my) ** 2 for v in ry))
    return num / (dx * dy) if dx and dy else 0.0


def top_set(m, k=3):
    return set(sorted(m, key=lambda p: (-m[p], p))[:k])


def jaccard(a, b):
    return len(a & b) / len(a | b) if (a or b) else 0.0


def mc_rho(mt, ids_t, ms, ids_s, N, reps, seed, procs):
    rng = random.Random(seed)
    ref = means(ms, procs, ids_s)
    rhos, t1, jac = [], 0, []
    for _ in range(reps):
        sub = rng.sample(ids_t, N)
        m = means(mt, procs, sub)
        rhos.append(spearman(m, ref))
        t1 += sorted(m, key=lambda p: (-m[p], p))[0] == sorted(ref, key=lambda p: (-ref[p], p))[0]
        jac.append(jaccard(top_set(m), top_set(ref)))
    return sum(rhos) / reps, t1 / reps, sum(jac) / reps


def mc_half(mt, ids_t, N, reps, seed, procs):
    rng = random.Random(seed)
    rs = []
    for _ in range(reps):
        sub = rng.sample(ids_t, 2 * N)
        rs.append(spearman(means(mt, procs, sub[:N]), means(mt, procs, sub[N:])))
    return sum(rs) / reps


def spot(n, bad, s):
    if bad == 0:
        return 0.0
    if s >= n or bad > n - s:
        return 1.0
    miss = 1.0
    for i in range(s):
        miss *= (n - bad - i) / (n - i)
    return 1.0 - miss


def main(bundle):
    B = Path(bundle)
    rep = L(B / "E419M_RUN_REPORT.json")
    rows = L(B / "E419M_ROWS.json")
    mem = L(B / "E419M_MEMORY.json")
    pre = L(B / "E419M_PREREGISTRATION.json")
    salts = L(B / "E419M_SALTS.json")
    commit = L(B / "E419M_SALTS_COMMITMENT.json")
    freeze = L(B / "E419M_PREREGISTRATION_FREEZE.json")
    man = L(B / "E419M_MANIFEST.json")

    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("manifest_signature", True)
    except (InvalidSignature, ValueError):
        ck("manifest_signature", False)
    files = {str(p.relative_to(B)): sha(p.read_bytes()) for p in B.rglob("*")
             if p.is_file() and "__pycache__" not in p.parts and p.name not in
             {"E419M_MANIFEST.json", "MANIFEST.json", "MERKLE_ROOT.txt"}}
    ck("manifest_file_hashes", set(man["files"]) <= set(files)
       and all(files[k] == v for k, v in man["files"].items()))
    ck("merkle_root", merkle(list(man["files"].values())) == man["merkle_root"], man["merkle_root"])

    ck("prereg_freeze", freeze["preregistration_sha256"] == sha((B / "E419M_PREREGISTRATION.json").read_bytes()))
    ck("salt_commitment", commit["salt_sha256"] == {k: sha(v + "|E419M|" + k) for k, v in salts.items()})
    ck("salt_combined", commit["combined_sha256"] == sha("|".join(f"{k}={v}" for k, v in sorted(salts.items()))))
    ck("status_line", pre.get("status_line") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("v1_preserved", (B / "E419M_V1_DIAGNOSTIC.json").exists())

    procs = rep["design"]["procedures"]
    ck("twelve_procedures", len(procs) == 12 and len(set(procs)) == 12)
    H = rep["hypotheses"]
    rec = {}

    for salt in ("primary", "replication"):
        ids_t = list(dict.fromkeys(r["world"] for r in rows[salt]["truth"]))
        ids_s = list(dict.fromkeys(r["world"] for r in rows[salt]["selection"]))
        mt = matrix(rows[salt]["truth"], procs)
        ms = matrix(rows[salt]["selection"], procs)
        ck(f"{salt}_rows", len(ids_t) == 40 and len(ids_s) == 40
           and all(len(mt[p]) == 40 and len(ms[p]) == 40 for p in procs))
        ct = []
        g = {}
        for p in procs:
            g.setdefault(tuple(mt[p][i] for i in ids_t), []).append(p)
        for sig, members in g.items():
            ct.append({"members": sorted(members), "mean": sum(sig) / len(sig)})
        ct.sort(key=lambda r: (-r["mean"], r["members"][0]))
        a = rep["analysis"][salt]
        ck(f"{salt}_classes", len(ct) == len(a["classes"])
           and all(abs(x["mean"] - y["mean"]) < 1e-9 and x["members"] == y["members"]
                   for x, y in zip(ct, a["classes"])))

        rel = {r["n_worlds"]: r for r in a["reliability"]}
        for N, seed in ((8, 9108), (32, 9132), (40, 9140)):
            rho, t1, jac = mc_rho(mt, ids_t, ms, ids_s, N, 1000, seed, procs)
            ck(f"{salt}_rho_{N}", abs(rho - rel[N]["rho_out"]) <= 0.08, f"{rho:.4f} vs {rel[N]['rho_out']}")
            ck(f"{salt}_top3j_{N}", abs(jac - rel[N]["top3_jaccard"]) <= 0.08)
        half = {h["n_per_half"]: h for h in a["split_half"]}
        for N, seed in ((4, 9204), (8, 9208), (16, 9216)):
            r = mc_half(mt, ids_t, N, 800, seed, procs)
            ck(f"{salt}_half_{N}", abs(r - half[N]["r_half"]) <= 0.08, f"{r:.4f} vs {half[N]['r_half']}")
        ck(f"{salt}_sb_arithmetic",
           all(abs(half[n]["predicted_double"] - 2 * half[n]["r_half"] / (1 + half[n]["r_half"])) < 1e-6
               for n in (4, 8)))

        # memory
        prev, good = "", 0
        pubs = mem[salt]["pubs"]
        for e in mem[salt]["entries"]:
            entry = {"schema": "cain42.smr.memory.entry.v1", "tenant": e["tenant"], "agent": e["agent"],
                     "kind": e["kind"], "key": e["key"], "value": e["value"],
                     "confidence": float(e["confidence"]), "nonce": e["nonce"],
                     "prev_hash": e["prev_hash"], "created_at": float(e["created_at"])}
            payload = canon(entry)
            ok = e["prev_hash"] == prev and sha(payload + bytes.fromhex(e["sig"])) == e["entry_hash"]
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubs[e["agent"]])).verify(
                    bytes.fromhex(e["sig"]), payload)
            except (InvalidSignature, KeyError, ValueError):
                ok = False
            good += ok
            prev = e["entry_hash"]
        ck(f"{salt}_memory_chain", good == len(mem[salt]["entries"]), f"{good}/{len(mem[salt]['entries'])}")
        ck(f"{salt}_memory_checks", all(mem[salt]["checks"].values()))
        evidences = [json.loads(e["value"]) for e in mem[salt]["entries"] if e["kind"] == "evidence"]
        trusted = max(evidences, key=lambda v: (v["accepted"] / v["n"], v["n"], v["procedure"]))
        tmean = sum(ms[trusted["procedure"]].values()) / len(ids_s)
        ck(f"{salt}_trusted_claim", trusted["agent"] == "mallory"
           and abs(tmean - rep["campaign"][salt]["truth_of_trusted"]) < 1e-6)
        # H8 exact arithmetic
        c5 = rep["campaign"][salt]
        ck(f"{salt}_fabrication", abs(c5["spot"][2]["p_detect_20bad"] - spot(40, 20, 4)) < 1e-6
           and abs(c5["spot"][5]["p_detect_one_row"] - spot(40, 1, 36)) < 1e-6)

        if salt == "primary":
            rec["H1"] = rel[8]["rho_out"] <= 0.50
            rec["H2"] = rel[32]["rho_out"] <= 0.85 and rel[40]["rho_out"] <= 0.90
            seq = [rel[n]["rho_out"] for n in rep["design"]["curve"]]
            rec["H3"] = all(seq[i + 1] >= seq[i] - 0.03 for i in range(len(seq) - 1))
            rec["H4"] = all(abs(half[n]["predicted_double"] - half[2 * n]["r_half"]) <= 0.10 for n in (4, 8))
            rec["H5"] = rel[40]["rho_out"] < 0.90
            rec["H6"] = rel[32]["rho_out"] - rel[8]["rho_out"] >= 0.15
            rec["H7"] = rel[32]["top3_jaccard"] >= 0.70
        else:
            rec["H9"] = all([rel[8]["rho_out"] <= 0.50,
                             rel[32]["rho_out"] <= 0.85 and rel[40]["rho_out"] <= 0.90,
                             rel[32]["rho_out"] - rel[8]["rho_out"] >= 0.15,
                             rel[32]["top3_jaccard"] >= 0.70])

    names = {"H1": "H1_eight_is_unreliable", "H2": "H2_thirty_two_still_short",
             "H3": "H3_reliability_monotone", "H4": "H4_spearman_brown",
             "H5": "H5_more_than_forty", "H6": "H6_pooling_gain",
             "H7": "H7_plateau_set_is_findable", "H9": "H9_replication"}
    for k, n in names.items():
        ck(f"verdict_{k}", H[n]["verdict"] == ("SUPPORTED" if rec[k] else "NOT_SUPPORTED"),
           f"report={H[n]['verdict']}")
    h8 = H["H8_fabrication_frontier"]
    ck("verdict_H8", h8["verdict"] == ("SUPPORTED" if (spot(40, 20, 4) >= 0.90
                                                        and spot(40, 1, 2) <= 0.10
                                                        and spot(40, 1, 36) >= 0.90) else "NOT_SUPPORTED"))
    ck("verdict_H10", H["H10_integrity"]["verdict"] == "SUPPORTED"
       and all(v for k, v in H["H10_integrity"].items() if k != "verdict"))
    ck("verdict_H11", H["H11_external_review"]["verdict"] == "BLOCKED")
    allok = all(v["verdict"] in ("SUPPORTED", "BLOCKED") for v in H.values())
    ck("top_verdict", rep["verdict"] == ("RANKING_RELIABILITY_MEASURED" if allok else "PARTIAL"))
    ck("no_model_calls", rep["resources"]["model_calls"] == 0 and rep["resources"]["api_usd"] == 0)
    ck("analysis_file_consistent", L(B / "E419M_ANALYSIS.json") == rep["analysis"])
    ex = L(B / "E419M_EXPLORATORY.json")
    pa = {r["n_worlds"]: r for r in rep["analysis"]["primary"]["reliability"]}
    ra = {r["n_worlds"]: r for r in rep["analysis"]["replication"]["reliability"]}
    ck("exploratory_consistent", ex["finding"]["top1_agreement_at_40"] ==
       {"primary": pa[40]["top1_agreement"], "replication": ra[40]["top1_agreement"]})

    passed = sum(1 for _, ok, _ in CHECKS if ok)
    for name, ok, detail in CHECKS:
        if not ok:
            print(f"FAIL {name} {detail}")
    print(f"E423-R OFFLINE VERIFY: {passed}/{len(CHECKS)} checks passed")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
