#!/usr/bin/env python3
"""Standalone verifier for PDI-1. Imports no CAIN code (stdlib + cryptography).

Re-derives every one of the 576 worlds from the revealed salts with an independent
implementation, recomputes the arms, the exactly-consistent sets, every hypothesis and the
verdict, and verifies the signed manifest and Merkle root.

    python3 -I verify_pdi1_offline.py <bundle-dir>
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
import statistics
import sys
from pathlib import Path

NF = 8
ROWS = list(itertools.product([0, 1], repeat=NF))
FULL = (1 << 256) - 1
LITS = [(i, v) for i in range(NF) for v in (0, 1)]
PAIRS = list(itertools.combinations(range(NF), 2))
FAMILIES = ("F1", "F2", "F3")
METHODS = ("agreement32", "joint32", "joint64", "joint96", "disamb96", "random32", "oracle")
STEP, MAX_ROWS, WORLDS, SESOI = 32, 96, 96, 0.10
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(files):
    l = sorted(sha(p.read_bytes()) for p in files)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def bits(rows, fn):
    m = 0
    for k, r in enumerate(rows):
        if fn(r):
            m |= 1 << k
    return m


def litm(rows):
    return [bits(rows, lambda r, i=i, v=v: r[i] == v) for (i, v) in LITS]


def atomm(rows):
    return {p: bits(rows, lambda r, p=p: r[p[0]] ^ r[p[1]]) for p in PAIRS}


def world(salt, fam, w):
    seed = hashlib.sha256(f"{salt}:{fam}:{w}".encode()).hexdigest()
    rnd = random.Random(bytes.fromhex(seed))
    a, b = rnd.sample(range(NF), 2)
    rest = [x for x in range(NF) if x not in (a, b)]
    c, d = rnd.sample(rest, 2)
    e = rnd.choice([x for x in range(NF) if x not in (a, b, c, d)])

    def fn(r):
        x = r[a] ^ r[b]
        y = x if fam == "F2" else (x or r[c] or r[d]) if fam == "F1" else (x or r[c] or r[d] or r[e])
        return 1 if y else 0

    return seed, tuple(sorted((a, b))), fn


def consistent(rows, ys):
    n = len(rows)
    tgt = sum(1 << k for k, v in enumerate(ys) if v)
    bad = ((1 << n) - 1) ^ tgt
    cover = 0
    for m in litm(rows):
        if m & bad == 0:
            cover |= m
    return [p for p, m in atomm(rows).items() if m & bad == 0 and ((cover | m) & tgt) == tgt]


def solves(p, ys):
    tgt = sum(1 << k for k, v in enumerate(ys) if v)
    bad = FULL ^ tgt
    cover = 0
    for m in litm(ROWS):
        if m & bad == 0:
            cover |= m
    atom = atomm(ROWS)[p]
    return bool(atom & bad == 0 and ((cover | atom) & tgt) == tgt)


def agreement(rows, ys):
    tgt = sum(1 << k for k, v in enumerate(ys) if v)
    am = atomm(rows)
    return max(PAIRS, key=lambda p: ((am[p] & tgt).bit_count(), -PAIRS.index(p)))


def one(salt, fam, w):
    seed, true, fn = world(salt, fam, w)
    ys = [fn(r) for r in ROWS]
    rnd = random.Random(bytes.fromhex(seed))
    perm = rnd.sample(range(256), 256)
    rows = [ROWS[i] for i in perm]
    yp = [ys[i] for i in perm]
    cons = {k: consistent(rows[:k], yp[:k]) for k in (32, 64, 96)}
    cur, used = list(cons[32]), 32
    while len(cur) > 1 and used < MAX_ROWS:
        used += STEP
        keep = set(cons[used])
        cur = [p for p in cur if p in keep]
    dis = cur[0] if cur else agreement(rows[:32], yp[:32])
    picks = {"agreement32": agreement(rows[:32], yp[:32]),
             "joint32": cons[32][0] if cons[32] else agreement(rows[:32], yp[:32]),
             "joint64": cons[64][0] if cons[64] else agreement(rows[:64], yp[:64]),
             "joint96": cons[96][0] if cons[96] else agreement(rows[:96], yp[:96]),
             "disamb96": dis, "random32": rnd.choice(PAIRS), "oracle": true}
    ur = {"agreement32": 32, "joint32": 32, "joint64": 64, "joint96": 96, "disamb96": used,
          "random32": 32, "oracle": 0}
    return {"salt": salt, "family": fam, "world": w, "seed": seed, "true": list(true),
            "n_consistent": {str(k): len(cons[k]) for k in (32, 64, 96)},
            "true_consistent": {str(k): true in cons[k] for k in (32, 64, 96)},
            "chosen": {m: list(picks[m]) for m in METHODS},
            "solved": {m: solves(picks[m], ys) for m in METHODS},
            "identified": {m: tuple(picks[m]) == true for m in METHODS}, "rows_used": ur}


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    n = len(d)
    m = mean(d)
    sd = statistics.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    wins = sum(1 for x in d if x > 0)
    nt = sum(1 for x in d if x != 0)
    p = (sum(math.comb(nt, k) for k in range(wins, nt + 1)) / 2 ** nt) if nt else 1.0
    return {"n": n, "mean": m, "sd": sd, "mde": 2.802 * sd / math.sqrt(n) if n else 0.0,
            "ci95": [m - 1.96 * se, m + 1.96 * se], "wins": wins, "nonties": nt, "p": p,
            "required_n": math.ceil((2.802 * sd / SESOI) ** 2) if sd else 0}


def summarize(rows):
    return {"n": len(rows),
            "solved": {m: mean([float(r["solved"][m]) for r in rows]) for m in METHODS},
            "identified": {m: mean([float(r["identified"][m]) for r in rows]) for m in METHODS},
            "mean_rows": {m: mean([r["rows_used"][m] for r in rows]) for m in METHODS},
            "mean_consistent": {k: mean([r["n_consistent"][k] for r in rows]) for k in ("32", "64", "96")},
            "true_consistent": {k: mean([float(r["true_consistent"][k]) for r in rows]) for k in ("32", "64", "96")},
            "ambiguous32": mean([float(r["n_consistent"]["32"] > 1) for r in rows]),
            "unique96": mean([float(r["n_consistent"]["96"] == 1) for r in rows]),
            "contrasts": {
                "disamb_vs_joint32": paired([float(r["solved"]["disamb96"]) for r in rows],
                                            [float(r["solved"]["joint32"]) for r in rows]),
                "disamb_vs_agreement32": paired([float(r["solved"]["disamb96"]) for r in rows],
                                                [float(r["solved"]["agreement32"]) for r in rows]),
                "joint96_vs_joint32": paired([float(r["solved"]["joint96"]) for r in rows],
                                             [float(r["solved"]["joint32"]) for r in rows]),
                "ident_disamb_vs_joint32": paired([float(r["identified"]["disamb96"]) for r in rows],
                                                  [float(r["identified"]["joint32"]) for r in rows])}}


def decide(S, nsalt):
    p, f2, f3 = S["F1"], S["F2"], S["F3"]
    c = p["contrasts"]["disamb_vs_joint32"]
    H = {
        "H1_repair_reaches_ceiling": {"value": p["solved"]["disamb96"],
                                      "supported": p["solved"]["disamb96"] >= 0.98},
        "H2_repair_beats_32row_guess": {
            "value": {"mean": c["mean"], "ci95": c["ci95"], "mcnemar": c["p"], "wins": c["wins"]},
            "supported": c["mean"] >= 0.15 and c["ci95"][0] > 0},
        "H3_ambiguity_is_the_mechanism": {
            "value": {"mean32": p["mean_consistent"]["32"], "mean96": p["mean_consistent"]["96"],
                      "true_consistent32": p["true_consistent"]["32"], "unique96": p["unique96"]},
            "supported": p["mean_consistent"]["32"] >= 2.0 and p["mean_consistent"]["96"] == 1.0
                         and p["true_consistent"]["32"] == 1.0},
        "H4_identification": {"value": {"disamb": p["identified"]["disamb96"],
                                        "joint32": p["identified"]["joint32"]},
                              "supported": p["identified"]["disamb96"] >= 0.98 and
                                           p["identified"]["joint32"] <= 0.85},
        "H5_bounded_cost": {"value": {"mean_rows": p["mean_rows"]["disamb96"],
                                      "disamb": p["solved"]["disamb96"],
                                      "joint96": p["solved"]["joint96"]},
                            "supported": p["mean_rows"]["disamb96"] <= 80 and
                                         p["solved"]["disamb96"] >= p["solved"]["joint96"] - 0.02},
        "H6_heldout_families": {"value": {"F3_disamb": f3["solved"]["disamb96"],
                                          "F3_joint32": f3["solved"]["joint32"],
                                          "F2_disamb": f2["solved"]["disamb96"]},
                                "supported": f3["solved"]["disamb96"] >= 0.90 and
                                             f3["contrasts"]["disamb_vs_joint32"]["mean"] >= 0.10 and
                                             f2["solved"]["disamb96"] >= 0.98},
        "H7_both_salts": {"value": {f"salt{i+1}": S[f"primary_salt{i+1}"]["contrasts"]["disamb_vs_joint32"]["mean"]
                                    for i in range(nsalt)},
                          "supported": all(S[f"primary_salt{i+1}"]["contrasts"]["disamb_vs_joint32"]["mean"] > 0
                                           for i in range(nsalt))},
    }
    core = ("H1_repair_reaches_ceiling", "H2_repair_beats_32row_guess", "H3_ambiguity_is_the_mechanism",
            "H4_identification", "H5_bounded_cost", "H6_heldout_families", "H7_both_salts")
    v = ("PRIMITIVE_DISAMBIGUATION_SUPPORTED" if all(H[k]["supported"] for k in core)
         else "PARTIAL" if H["H2_repair_beats_32row_guess"]["supported"] and H["H4_identification"]["supported"]
         else "NOT_SUPPORTED")
    return H, v


def close(a, b, tol=1e-9):
    if isinstance(a, dict):
        return isinstance(b, dict) and set(a) == set(b) and all(close(a[k], b[k], tol) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return abs(float(a) - float(b)) <= 1e-6
    return a == b


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    man = json.loads((root / "MANIFEST.json").read_text())
    checks = []
    def ck(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})
    files = sorted(p for p in root.rglob("*") if p.is_file()
                   and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt",
                                      "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    ck("manifest.files_match", {str(p.relative_to(root)): sha(p.read_bytes()) for p in files} == man["files"])
    ck("manifest.merkle", merkle(files) == man["merkle_root"] ==
       (root / "MERKLE_ROOT.txt").read_text().strip())
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        body = {k: v for k, v in man.items() if k != "signature"}
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("manifest.signature", True)
    except Exception as e:  # noqa: BLE001
        ck("manifest.signature", False, str(e)[:160])

    pre = json.loads((root / "PDI1_PREREGISTRATION.json").read_text())
    ck("prereg.sha256", sha(canon({k: v for k, v in pre.items() if k != "prereg_sha256"})) == pre["prereg_sha256"])
    salts = json.loads((root / "SALTS_REVEALED.json").read_text())
    ck("salts.commitment", sha(json.dumps(salts).encode()) == pre["salt_commitment"] == man["salts_commitment"])
    ck("prereg.in_manifest", man["prereg_sha256"] == pre["prereg_sha256"])
    rep = json.loads((root / "PDI1_RUN_REPORT.json").read_text())
    ck("report.status", rep.get("status") == STATUS)
    ck("report.model_calls_zero", rep.get("model_calls") == 0)
    ck("rows.count", len(rep["rows"]) == len(salts) * len(FAMILIES) * WORLDS,
       str(len(rep["rows"])))

    expected = []
    for salt in salts:
        for fam in FAMILIES:
            for w in range(WORLDS):
                expected.append(one(salt, fam, w))
    mismatch = 0
    for got, exp in zip(rep["rows"], expected):
        if not (got["seed"] == exp["seed"] and got["true"] == exp["true"]
                and got["chosen"] == exp["chosen"] and got["solved"] == exp["solved"]
                and got["identified"] == exp["identified"]
                and got["n_consistent"] == exp["n_consistent"]
                and got["true_consistent"] == exp["true_consistent"]
                and got["rows_used"] == exp["rows_used"]):
            mismatch += 1
    ck("rows.rederived_exactly", mismatch == 0, f"{mismatch} mismatched rows")

    S = {}
    for fam in FAMILIES:
        S[fam] = summarize([r for r in expected if r["family"] == fam])
    S["primary"] = S["F1"]
    for i, salt in enumerate(salts):
        S[f"primary_salt{i+1}"] = summarize([r for r in expected if r["family"] == "F1" and r["salt"] == salt])
        S[f"F3_salt{i+1}"] = summarize([r for r in expected if r["family"] == "F3" and r["salt"] == salt])
    H, verdict = decide(S, len(salts))
    for fam in FAMILIES:
        ck(f"summary.{fam}.solved", close(S[fam]["solved"], rep["summary"][fam]["solved"]))
        ck(f"summary.{fam}.identified", close(S[fam]["identified"], rep["summary"][fam]["identified"]))
        ck(f"summary.{fam}.mean_rows", close(S[fam]["mean_rows"], rep["summary"][fam]["mean_rows"]))
        ck(f"summary.{fam}.consistent", close(S[fam]["mean_consistent"], rep["summary"][fam]["mean_consistent"]))
    for i in range(len(salts)):
        ck(f"summary.primary_salt{i+1}", close(S[f"primary_salt{i+1}"]["contrasts"],
                                                rep["summary"][f"primary_salt{i+1}"]["contrasts"]))
    hok = (set(H) == set(rep["hypotheses"]) and
           all(H[k]["supported"] == rep["hypotheses"][k]["supported"] and
               close(H[k]["value"], rep["hypotheses"][k]["value"]) for k in H))
    ck("hypotheses.recomputed", hok)
    ck("verdict.recomputed", verdict == rep["verdict"] == man["verdict"])

    ok = all(c["ok"] for c in checks)
    print(json.dumps({"ok": ok, "checks_passed": sum(1 for c in checks if c["ok"]),
                      "checks_total": len(checks), "verdict": verdict,
                      "failed": [c for c in checks if not c["ok"]]}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
