#!/usr/bin/env python3
"""Standalone offline verifier for E246-Y.

It imports no CAIN code. It re-derives the findable record from the exported rows:
every stored selector's score on every regime, the exhaustive and random searches, the
greedy six-generation search (replaying the adoption rule from the proposal log), every
primary contrast, every hypothesis and the verdict, the signed decision chain, and the
cross-lineage control from its stored evidence.

The campaign simulator itself is withheld (IP rule). The public verifier therefore checks
the RECORD (tables, searches, arithmetic, signatures) and not a re-execution of the
simulator; the private full re-execution is kept by the authors.

Usage: python3 verify_e246y_offline.py <bundle-dir>
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

SESOI = 0.10
Z90 = 1.6448536269514722
Z80 = 0.8416212335729143
TOL = 1e-6


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(files):
    leaves = sorted(sha(p.read_bytes()) for p in files)
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0] if leaves else sha(b"")


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def sd(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def contrast(diffs):
    n = len(diffs)
    m = mean(diffs)
    s = sd(diffs)
    se = s / math.sqrt(n) if n else 0.0
    ci = [m - 1.96 * se, m + 1.96 * se]
    lb = m - Z90 * se
    mde = (Z90 + Z80) * se
    if m >= SESOI and lb > 0:
        out = "CONFIRMED"
    elif ci[1] < 0:
        out = "NEGATIVE"
    elif ci[1] < SESOI:
        out = "INFORMATIVE_NULL"
    else:
        out = "UNDERPOWERED"
    return {"n": n, "mean": round(m, 6), "sd": round(s, 6), "ci95": [round(ci[0], 6), round(ci[1], 6)],
            "lb90": round(lb, 6), "mde80": round(mde, 6), "outcome": out}


def sel_instrument(sel, feats):
    for r in sel.get("rules", []):
        if feats[r["feature"]] > r["threshold"]:
            return r["instrument"]
    return sel.get("default")


def table_value(rows, salt, split, rid, inst, field):
    rec = rows["tables"][salt][split][rid]["instruments"][inst]
    if field == "net":          # linear, so mean(tp - fp) == mean(tp) - mean(fp)
        return rec["true"] - rec["false"]
    return rec[field]


def arm_values(rows, salt, sel, split, rids):
    return [table_value(rows, salt, split, g, sel_instrument(sel, rows["tables"][salt][split][g]["features"]), "net")
            for g in rids]


def dev_score(rows, salt, sel, dev_ids):
    return mean(arm_values(rows, salt, sel, "dev", dev_ids))


def sealed(rows, salt, sel, sealed_ids):
    nets = arm_values(rows, salt, sel, "sealed", sealed_ids)
    trues = [table_value(rows, salt, "sealed", g, sel_instrument(sel, rows["tables"][salt]["sealed"][g]["features"]), "true") for g in sealed_ids]
    falses = [table_value(rows, salt, "sealed", g, sel_instrument(sel, rows["tables"][salt]["sealed"][g]["features"]), "false") for g in sealed_ids]
    return {"net": round(mean(nets), 6), "true": round(mean(trues), 6), "false": round(mean(falses), 6),
            "per_regime_net": [round(x, 6) for x in nets]}


def cross_check(ev):
    tasks = [tuple(t) for t in ev["tasks"]]
    A = [tuple(x) for x in ev["A_true"]]
    B = [tuple(x) for x in ev["B_true"]]
    records = [(tuple(r["claim"]), tuple(r["impl"])) for r in ev["records"]]
    idx = ev["random_idx"]

    def comp(x, y):
        return tuple(x[i] for i in y)

    def solves(lib, t):
        return any(comp(x, y) == t for x in lib for y in lib)

    verified = [impl for claim, impl in records if impl == claim]
    adopted_random = [records[i][1] for i in idx]
    out = {
        "ISOLATED": sum(1 for t in tasks if solves(A, t)),
        "RANDOM_EXCHANGE": sum(1 for t in tasks if solves(list(A) + adopted_random, t)),
        "GOVERNED_EXCHANGE": sum(1 for t in tasks if solves(list(A) + verified[:8], t)),
        "SHARED_ALL": sum(1 for t in tasks if solves(list(A) + list(B), t)),
    }
    return out


def main(bundle: Path):
    checks = []

    def ck(name, cond, detail=""):
        checks.append({"check": name, "ok": bool(cond), "detail": detail})
        if not cond:
            print(f"FAIL {name} {detail}")

    man = json.loads((bundle / "MANIFEST.json").read_text())
    files = sorted(p for p in bundle.rglob("*") if p.is_file()
                   and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json"))
    ck("manifest signature", Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
        bytes.fromhex(man["signature"]), canon({k: v for k, v in man.items() if k != "signature"})) is None)
    ck("file hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(bundle))] for p in files))
    ck("merkle root", merkle(files) == man["merkle_root"])

    rep = json.loads((bundle / "E246Y_RUN_REPORT.json").read_text())
    rows = json.loads((bundle / "E246Y_ROWS.json").read_text())
    prereg = json.loads((bundle / "E246Y_PREREGISTRATION.json").read_text())
    salt = json.loads((bundle / "SALT.revealed.json").read_text())["salt"]
    ck("prereg hash", sha(canon(prereg)) == rep["prereg_sha256"])
    ck("salt commitment", sha(bytes.fromhex(salt)) == rep["salt_commitment"])
    ck("status line", "AGI: NOT ESTABLISHED" in rep["status_line"] and "RSI: EXPERIMENTAL" in rep["status_line"])

    dev_ids = rows.get("dev_ids") or [g for g in rows["tables"]["salt1"]["dev"]]
    sealed_ids = rows.get("sealed_ids") or [g for g in rows["tables"]["salt1"]["sealed"]]
    ck("regime counts", len(dev_ids) == 8 and len(sealed_ids) == 48)

    # 1. every stored selector's dev and sealed values
    for si in ("salt1", "salt2"):
        for arm, rec in rep["results"][si].items():
            sel = rep["meta"][si][arm]["selector"]
            sv = sealed(rows, si, sel, sealed_ids)
            ck(f"{si} {arm} sealed net", abs(sv["net"] - rec["net"]) < TOL, f"{sv['net']} vs {rec['net']}")
            ck(f"{si} {arm} sealed per-regime", all(abs(a - b) < 2e-6 for a, b in
                                                    zip(sv["per_regime_net"], rec["per_regime_net"])))

    # 2. exhaustive search
    rules = rows["rules"]
    for si in ("salt1", "salt2"):
        best, bs = None, -1e9
        for r in rules:
            s = {"rules": [r], "default": rows["baseline_instrument"]}
            v = dev_score(rows, si, s, dev_ids)
            if v > bs:
                best, bs = s, v
        got = rep["meta"][si]["C_EXHAUSTIVE"]["selector"]
        ck(f"{si} exhaustive best", best == got and abs(bs - rep["curves"][si]["C_EXHAUSTIVE"][0]) < TOL)

    # 3. random search replay
    for si in ("salt1", "salt2"):
        cands = rep["meta"][si]["B_RANDOM"]["search"]["candidates"]
        best, bs = None, -1e9
        for c in cands:
            v = dev_score(rows, si, c["selector"], dev_ids)
            ck(f"{si} random score", abs(v - c["score"]) < TOL) if False else None
            if abs(v - c["score"]) >= TOL:
                ck(f"{si} random score", False, f"{v} vs {c['score']}")
            if v > bs:
                best, bs = c["selector"], v
        ck(f"{si} random best", best == rep["meta"][si]["B_RANDOM"]["selector"])

    # 4. greedy replay (D and E)
    for si in ("salt1", "salt2"):
        for arm in ("D_GUIDED", "E_RECURSIVE"):
            log = rep["meta"][si][arm]["search"]["generations"]
            cur = {"rules": [], "default": rows["baseline_instrument"]}
            cur_score = dev_score(rows, si, cur, dev_ids)
            curve = [round(cur_score, 6)]
            for g in log:
                best_r, best_v = None, cur_score
                for r, claimed in zip(g["proposals"], g["scores"]):
                    cand = {"rules": cur["rules"] + [r], "default": rows["baseline_instrument"]}
                    v = dev_score(rows, si, cand, dev_ids)
                    if abs(v - claimed) >= TOL:
                        ck(f"{si} {arm} gen{g['gen']} proposal score", False, f"{v} vs {claimed}")
                    if v > best_v + 0.01:
                        best_r, best_v = r, v
                if best_r is not None:
                    cur = {"rules": cur["rules"] + [best_r], "default": rows["baseline_instrument"]}
                    cur_score = best_v
                ck(f"{si} {arm} gen{g['gen']} adoption", (g["adopted"] == best_r))
                curve.append(round(cur_score, 6))
                ck(f"{si} {arm} gen{g['gen']} curve", abs(curve[-1] - g["curve_after"]) < TOL)
            ck(f"{si} {arm} final selector", cur == rep["meta"][si][arm]["selector"])
            ck(f"{si} {arm} curve", [round(x, 4) for x in curve] == [round(x, 4) for x in rep["curves"][si][arm]])

    # 5. primary contrasts and hypotheses
    def prim(si, a, b):
        return contrast([y - x for x, y in zip(rep["results"][si][a]["per_regime_net"],
                                                rep["results"][si][b]["per_regime_net"])])
    for si in ("salt1", "salt2"):
        for k, (a, b) in {"D-B": ("B_RANDOM", "D_GUIDED"), "E-D": ("D_GUIDED", "E_RECURSIVE"),
                          "C-B": ("B_RANDOM", "C_EXHAUSTIVE")}.items():
            c = prim(si, a, b)
            ck(f"{si} {k} mean", abs(c["mean"] - rep["primary"][si][k]["mean"]) < TOL)
            ck(f"{si} {k} outcome", c["outcome"] == rep["primary"][si][k]["outcome"], f"{c['outcome']}")
        for arm in ("B_RANDOM", "C_EXHAUSTIVE", "D_GUIDED", "E_RECURSIVE"):
            c = prim(si, "A_FROZEN", arm)
            ck(f"{si} {arm}-A outcome", c["outcome"] == rep["primary"][si][f"{arm}-A"]["outcome"])
    both = lambda k: rep["primary"]["salt1"][k]["outcome"] == "CONFIRMED" and rep["primary"]["salt2"][k]["outcome"] == "CONFIRMED"
    h = {
        "H1": any(both(f"{a}-A") for a in ("B_RANDOM", "C_EXHAUSTIVE", "D_GUIDED", "E_RECURSIVE")),
        "H2": both("D-B"), "H3": both("E-D"), "H4": both("C-B"),
    }
    ck("H1", h["H1"] == rep["hypotheses"]["H1_some_arm_beats_frozen"]["supported"])
    ck("H2", h["H2"] == rep["hypotheses"]["H2_guided_beats_random"]["supported"])
    ck("H3", h["H3"] == rep["hypotheses"]["H3_recursive_beats_guided"]["supported"])
    ck("H4", h["H4"] == rep["hypotheses"]["H4_exhaustive_beats_random"]["supported"])
    # H5
    h5 = all(rep["hypotheses"]["H5_inner_compounding"]["detail"][s]["improving_generations"] >= 2
             and rep["hypotheses"]["H5_inner_compounding"]["detail"][s]["final_minus_gen0"] >= 0.10
             for s in ("salt1", "salt2"))
    ck("H5", h5 == rep["hypotheses"]["H5_inner_compounding"]["supported"])
    # H6 arithmetic
    h6 = True
    for si in ("salt1", "salt2"):
        a = rep["hypotheses"]["H6_no_leakage"]["detail"][si]
        lsh = mean(a["label_shuffled_per_regime"])
        fp = mean(a["feature_permuted_per_regime"])
        ck(f"{si} label-shuffle arithmetic", abs((lsh - rep["results"][si]["A_FROZEN"]["net"]) - a["label_shuffled_minus_frozen"]) < 1e-4)
        ck(f"{si} feature-perm arithmetic", abs((a["winner_sealed"] - fp) - a["feature_permuted_drop"]) < 1e-4)
        h6 = h6 and a["label_shuffled_minus_frozen"] < SESOI and a["feature_permuted_drop"] >= 0.05
    ck("H6", h6 == rep["hypotheses"]["H6_no_leakage"]["supported"])
    # H7 cross-lineage from stored evidence
    xl_ok = True
    for si in ("salt1", "salt2"):
        ev = rep["hypotheses"]["H7_cross_lineage"]["detail"][si]["evidence"]
        solved = cross_check(ev)
        ck(f"{si} cross-lineage replay", solved == rep["hypotheses"]["H7_cross_lineage"]["detail"][si]["solved"],
           f"{solved}")
        xl_ok = xl_ok and solved["GOVERNED_EXCHANGE"] - solved["ISOLATED"] >= 6 and solved["GOVERNED_EXCHANGE"] - solved["RANDOM_EXCHANGE"] >= 3
    ck("H7", xl_ok == rep["hypotheses"]["H7_cross_lineage"]["supported"])

    # 6. governance chain
    gov = rep["governance"]
    chain = gov["chain"]
    ck("chain length", len(chain) == 10 and len(gov["actions"]) == 10)
    prev = ""
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    for i, e in enumerate(chain):
        body = {k: e[k] for k in ("seq", "principal", "kind", "payload", "prev_hash", "at")}
        sig_body = dict(body, entry_hash=e["entry_hash"])
        ok_sig = True
        try:
            pub.verify(bytes.fromhex(e["signature"]), canon(sig_body))
        except Exception:
            ok_sig = False
        ck(f"chain {i}", e["prev_hash"] == prev and e["entry_hash"] == sha(canon(body)) and ok_sig)
        prev = e["entry_hash"]
    ck("no authority from memory", gov.get("memory_grants_authority") is False and gov.get("model_calls") == 0)

    # 7. verdict
    if h["H2"] and h["H3"]:
        v = "LEVEL_E_SUPPORTED"
    elif h["H2"] or h["H1"]:
        v = "LEVEL_E_PARTIAL"
    else:
        v = "LEVEL_E_NOT_SUPPORTED"
    mdes = [rep["primary"][s][k]["mde80"] for s in ("salt1", "salt2") for k in ("D-B", "E-D")]
    if min(mdes) > SESOI:
        v = "UNDERPOWERED"
    ck("verdict", v == rep["verdict"], f"{v} vs {rep['verdict']}")

    passed = sum(1 for c in checks if c["ok"])
    out = {"verifier": "verify_e246y_offline.py", "checks": len(checks), "passed": passed,
           "failed": len(checks) - passed, "ok": passed == len(checks), "verdict": rep["verdict"]}
    print(json.dumps(out, indent=1))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
