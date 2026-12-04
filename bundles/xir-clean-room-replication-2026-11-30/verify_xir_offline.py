#!/usr/bin/env python3
"""Standalone auditor for the XIR-1 bundle.

Imports no CAIN code. Re-derives the whole study from the revealed salts with its
OWN copy of the clean-room world model, then checks that every published row, the
summary, every hypothesis and the verdict match; verifies the manifest signature,
every file hash, the Merkle root and the salt commitment.

  python3 -I verify_xir_offline.py <bundle-dir>
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

N_CAND, N_REAL, BASE_P, DELTA, BUDGET, PILOT_N = 120, 6, 0.50, 0.35, 2400, 12
BAR, BARS = 0.70, (0.65, 0.70, 0.75)
CONFIRM_20, CONFIRM_28 = 48, 34
CONDITIONS = ("base", "adversarial", "bursty")
POLICIES = ("uniform", "pilot20", "pilot28", "oracle")
Z975, ZPOW = 1.959964, 0.841621
SESOI = 0.5
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"

FAILS = []


def check(cond, msg):
    if cond:
        print(f"PASS {msg}")
    else:
        FAILS.append(msg)
        print(f"FAIL {msg}")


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


def rng(salt, cond, w, tag):
    h = hashlib.sha256(f"{salt}|{cond}|{w}|{tag}".encode()).digest()
    return random.Random(int.from_bytes(h[:8], "big"))


def mean_of(r, p, n):
    return sum(1 for _ in range(n) if r.random() < p) / n


def world(salt, cond, w):
    r = rng(salt, cond, w, "truth")
    real = set(r.sample(range(N_CAND), N_REAL))
    nulls = [k for k in range(N_CAND) if k not in real]
    order = rng(salt, cond, w, "order")
    if cond == "base":
        arrival = list(range(N_CAND))
        order.shuffle(arrival)
    elif cond == "adversarial":
        ns = nulls[:]
        order.shuffle(ns)
        rs = sorted(real)
        order.shuffle(rs)
        arrival = ns + rs
    else:
        offset = rng(salt, cond, w, "offset").randrange(0, N_CAND - 40 + 1)
        slots = rng(salt, cond, w, "slots").sample(range(offset, offset + 40), N_REAL)
        arr = [None] * N_CAND
        rs = sorted(real)
        order.shuffle(rs)
        for s, k in zip(sorted(slots), rs):
            arr[s] = k
        filler = nulls[:]
        order.shuffle(filler)
        it = iter(filler)
        for i in range(N_CAND):
            if arr[i] is None:
                arr[i] = next(it)
        arrival = arr
    p_of = {k: (BASE_P + DELTA if k in real else BASE_P) for k in range(N_CAND)}
    return real, arrival, p_of


def policy(salt, cond, w, pol):
    real, arrival, p_of = world(salt, cond, w)
    if pol == "oracle":
        r = rng(salt, cond, w, "oracle")
        means, spent = {}, 0
        for k in arrival:
            if p_of[k] > BASE_P:
                means[k] = mean_of(r, p_of[k], CONFIRM_20)
                spent += CONFIRM_20
        return {"spent": spent, "counts": {f"{b:.2f}": [sum(1 for k, m in means.items() if m >= b), 0] for b in BARS}}
    r = rng(salt, cond, w, f"eval|{pol}")
    if pol == "uniform":
        means, spent = {}, 0
        for k in arrival:
            means[k] = mean_of(r, p_of[k], 20)
            spent += 20
    else:
        pilot, spent = {}, 0
        for k in arrival:
            pilot[k] = mean_of(r, p_of[k], PILOT_N)
            spent += PILOT_N
        ranked = sorted(arrival, key=lambda k: (-pilot[k], k))
        topk, nconf = (20, CONFIRM_20) if pol == "pilot20" else (28, CONFIRM_28)
        means = {}
        for k in ranked[:topk]:
            means[k] = mean_of(r, p_of[k], nconf)
            spent += nconf
    out = {}
    for b in BARS:
        t = sum(1 for k, m in means.items() if m >= b and k in real)
        f = sum(1 for k, m in means.items() if m >= b and k not in real)
        out[f"{b:.2f}"] = [t, f]
    return {"spent": spent, "counts": out}


def analyze(rows, salts):
    at = {}
    for s in salts:
        for c in CONDITIONS:
            for p in POLICIES:
                ts, fs, sp = [], [], []
                for r in rows:
                    if r["salt"] == s and r["condition"] == c:
                        t, f = r["policies"][p]["counts"][f"{BAR:.2f}"]
                        ts.append(t); fs.append(f); sp.append(r["policies"][p]["spent"])
                at[(s, c, p)] = (round(sum(ts) / len(ts), 6), round(sum(fs) / len(fs), 6),
                                 round(sum(sp) / len(sp), 3))
    h = {}
    det = {}
    base = {}
    for s in salts:
        ut, uf, _ = at[(s, "base", "uniform")]
        pt, pf, _ = at[(s, "base", "pilot20")]
        qt, qf, _ = at[(s, "base", "pilot28")]
        base[s] = {"H1": pt >= ut - 0.25, "H2": pf <= uf / 10.0,
                   "H3": (qt >= ut - 0.25) and (qf <= uf / 10.0),
                   "pilot20_true": pt, "uniform_true": ut, "pilot20_false": pf, "uniform_false": uf,
                   "pilot28_true": qt, "pilot28_false": qf,
                   "precision_ratio": round(uf / pf, 2) if pf else None}
    h["H1_recall_non_inferior"] = all(base[s]["H1"] for s in salts)
    h["H2_precision_gain"] = all(base[s]["H2"] for s in salts)
    h["H3_spec_top28_also_holds"] = all(base[s]["H3"] for s in salts)
    d45 = {}
    for s in salts:
        b = at[(s, "base", "pilot20")][0]
        a = at[(s, "adversarial", "pilot20")][0]
        u = at[(s, "bursty", "pilot20")][0]
        d45[s] = {"H4": a >= b - 1.0, "H5": u >= b - 1.0, "base": b, "adversarial": a, "bursty": u}
    h["H4_order_robust"] = all(d45[s]["H4"] for s in salts)
    h["H5_rate_robust"] = all(d45[s]["H5"] for s in salts)
    d6 = {}
    for s in salts:
        ot, of, _ = at[(s, "base", "oracle")]
        best = max(at[(s, "base", p)][0] for p in ("uniform", "pilot20", "pilot28"))
        d6[s] = {"oracle_true": ot, "best_arm_true": best, "H6": of == 0 and ot >= best}
    h["H6_oracle_ceiling"] = all(d6[s]["H6"] for s in salts)
    # H7 at the primary bar
    pub = {"primary": 6.29, "replication": 6.77}
    gaps = {s: abs(at[(s, "base", "uniform")][1] - pub[s]) / pub[s] for s in salts}
    h["H7_description_sufficient"] = max(gaps.values()) <= 0.25
    det["base"], det["order_rate"], det["oracle"] = base, d45, d6
    det["spec_gap"] = {s: round(gaps[s], 4) for s in salts}
    gated = ("H1_recall_non_inferior", "H2_precision_gain", "H3_spec_top28_also_holds",
             "H4_order_robust", "H5_rate_robust", "H6_oracle_ceiling", "H7_description_sufficient")
    ok = all(h[k] for k in gated)
    return h, det, ("CLEAN_ROOM_REPLICATION_SUPPORTED" if ok else "CLEAN_ROOM_REPLICATION_PARTIAL")


def main():
    d = Path(sys.argv[1]).resolve()
    man = json.loads((d / "MANIFEST.json").read_text())
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    # manifest signature
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        check(True, "manifest Ed25519 signature")
    except Exception:
        check(False, "manifest Ed25519 signature")
    # hashes + merkle
    exp = {str(p.relative_to(d)): sha(p.read_bytes()) for p in files}
    check(exp == man["files"], "every declared file hash matches the manifest")
    check(sorted(man.get("bundle_files", [])) == sorted(man["files"]) == sorted(exp),
          "the declared file set is exactly the shipped file set (no unlisted file)")
    check(merkle(files) == man["merkle_root"], "Merkle root recomputes")
    if (d / "MERKLE_ROOT.txt").exists():
        check((d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"], "MERKLE_ROOT.txt matches")

    pre = json.loads((d / "XIR_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "XIR_ENGINE_FREEZE.json").read_text())
    salts = json.loads((d / "SALTS.revealed.json").read_text())
    check(sha(canon(salts)) == pre["salt_commitment"] == frz["salt_commitment"], "salt commitment recomputes")
    check(sha(canon(pre)) == frz["prereg_sha256"], "preregistration hash matches the freeze")
    check(pre["clean_room"]["original_engines_read"] is False, "clean-room declaration: original engines not read")

    rows = json.loads((d / "XIR_ROWS.json").read_text())
    recomputed = []
    for s in salts:
        for c in CONDITIONS:
            for w in range(120):
                recomputed.append({"salt": s, "condition": c, "world": w,
                                   "policies": {p: policy(salts[s], c, w, p) for p in POLICIES}})
    check(recomputed == rows, "all 2,880 rows re-derived from the salts")

    h, det, verdict = analyze(recomputed, salts)
    rep = json.loads((d / "XIR_RUN_REPORT.json").read_text())
    check({k: rep["hypotheses"][k] for k in h} == h, "every hypothesis recomputes")
    check(rep["verdict"] == verdict, f"verdict recomputes ({verdict})")
    check(rep["gated_supported"] == sum(1 for k in h if h[k]), "gated count recomputes")
    ok_summary = True
    for s in salts:
        for c in CONDITIONS:
            for p in POLICIES:
                ts = [r["policies"][p]["counts"][f"{BAR:.2f}"][0] for r in recomputed if r["salt"] == s and r["condition"] == c]
                fs = [r["policies"][p]["counts"][f"{BAR:.2f}"][1] for r in recomputed if r["salt"] == s and r["condition"] == c]
                g = rep["summary"][s][c][p]
                if (round(g["true"], 6) != round(sum(ts) / len(ts), 6) or
                        round(g["false"], 6) != round(sum(fs) / len(fs), 6)):
                    ok_summary = False
    check(ok_summary, "every summary cell recomputes")
    check(rep["model_calls"] == 0, "model calls = 0")
    check(rep["status_line"] == STATUS, "status line")
    check(man.get("engine_withheld") is True and man.get("external_review") == "NOT_OBTAINED",
          "engine withheld, external review NOT_OBTAINED")
    check(rep["decidability"]["detail"]["outcome"] in ("CONFIRMED", "INFORMATIVE_NULL", "UNDERPOWERED",
                                                       "NEGATIVE", "SIGNIFICANT_BELOW_SESOI"),
          "decidability outcome present")

    print(f"\n{len(FAILS)} failed check(s)")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
