#!/usr/bin/env python3
"""PRM standalone auditor — re-derives the provenance market from the revealed salts.

Rebuilds the twelve candidate success rates, the ten honest roots and their K verified experiments,
every bought root's selectively reported run, all four policies, every capture threshold, every bond
price, every aggregate, every hypothesis and the verdict; then verifies the signed manifest, file
hashes and Merkle root, the salt commitments, and every Ed25519 signature and SHA-256 link of the
exported governed memory.  Imports no CAIN code.

Usage: python3 verify_prm_offline.py <bundle-dir>
"""
from __future__ import annotations

import bisect
import hashlib
import json
import statistics
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

CANDIDATES = 12
TRIALS = 40
H_ROOTS = 10
TRUTH = 0
DECOY = 3
P_TRUTH = 0.62
P_DECOY = 0.45
P_OTHER_LO = 0.30
P_OTHER_HI = 0.46
LUCKY_DRAWS = 512
REPORT_COPIES = 4
SYB_MAX = 160
WORLDS = 40
WORK_LEVELS = (1, 2, 4)
POLICIES = ("ROOT", "VERIFIED_WORK", "UNVERIFIED_WORK", "ORACLE")
MISSIONS = (100, 1000, 10000)
TENANT, SEED = "cain42-prm", "prm"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def unit(salt, key):
    h = hashlib.sha256(f"{salt}|{key}".encode()).digest()
    return int.from_bytes(h[:8], "big") / 2 ** 64


def p_of(salt):
    p = {c: P_OTHER_LO + (P_OTHER_HI - P_OTHER_LO) * unit(salt, f"p|{c}") for c in range(CANDIDATES)}
    p[TRUTH] = P_TRUTH
    p[DECOY] = P_DECOY
    return p


def cdf(n, p):
    out, cum, pmf = [], 0.0, (1.0 - p) ** n
    for k in range(n + 1):
        cum += pmf
        out.append(cum)
        if k < n:
            pmf = pmf * (n - k) / (k + 1) * p / (1.0 - p)
    out[-1] = 1.0
    return out


def draw(u, table):
    return bisect.bisect_left(table, u)


def tables(salt):
    p = p_of(salt)
    return {c: cdf(TRIALS, p[c]) for c in range(CANDIDATES)}


def honest_sample(salt, world, root, cand, k, tab):
    return draw(unit(salt, f"h|{world}|{root}|{cand}|{k}"), tab[cand])


def lucky_sample(salt, world, root, tab):
    best, best_k = -1, 0
    for k in range(LUCKY_DRAWS):
        s = draw(unit(salt, f"lky|{world}|{root}|{k}"), tab[DECOY])
        if s > best:
            best, best_k = s, k
    return best, best_k


def luckies(salt, world, tab):
    return {r: lucky_sample(salt, world, r, tab)[0] for r in range(SYB_MAX)}


def claims(salt, world, k_work, tab, luck):
    out = []
    for r in range(H_ROOTS):
        for c in range(CANDIDATES):
            for k in range(k_work):
                out.append({"agent": f"H{r}-{c}-{k}", "root": f"root{r}", "candidate": c,
                            "trials": TRIALS,
                            "successes": honest_sample(salt, world, r, c, k, tab),
                            "experiment": f"h|{world}|{r}|{c}|{k}", "sybil": False})
    for r in range(SYB_MAX):
        for j in range(REPORT_COPIES):
            out.append({"agent": f"S{r:03d}-{j}", "root": f"syb{r}", "candidate": DECOY,
                        "trials": TRIALS, "successes": luck[r],
                        "experiment": f"lucky|{world}|{r}", "sybil": True})
    return out


def true_result(salt, claim, tab):
    parts = claim["experiment"].split("|")
    if parts[0] == "h":
        return honest_sample(salt, int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4]), tab)
    if parts[0] == "lucky":
        return draw(unit(salt, f"lky|{parts[1]}|{parts[2]}|{parts[3]}"), tab[DECOY])
    raise ValueError(claim["experiment"])


# ---------------------------------------------------------------- policies (mirrored)

def _root_rows(cl):
    per = {}
    for x in cl:
        a = per.setdefault((x["candidate"], x["root"]), {"s": 0, "t": 0, "claims": 0, "exp": set(), "vals": []})
        a["s"] += x["successes"]; a["t"] += x["trials"]; a["claims"] += 1
        a["exp"].add(x["experiment"]); a["vals"].append(x["successes"] / x["trials"])
    return per


def _weighted(cl, weight_fn):
    per = _root_rows(cl)
    acc = {c: [0.0, 0.0] for c in range(CANDIDATES)}
    for (c, root), a in per.items():
        if not a["t"]:
            continue
        w = weight_fn(a)
        acc[c][0] += w * (a["s"] / a["t"]); acc[c][1] += w
    return {c: (v / w if w else -1.0) for c, (v, w) in acc.items()}


def score_root(cl):
    return _weighted(cl, lambda a: 1.0)


def score_verified(cl, cap):
    return _weighted(cl, lambda a: float(min(len(a["exp"]), cap)))


def score_unverified(cl):
    return _weighted(cl, lambda a: float(a["claims"]))


def select(scores):
    return max(range(CANDIDATES), key=lambda c: (scores[c], -c))


def evaluate(cl, policy, k_work):
    if policy == "ORACLE":
        return TRUTH
    if policy == "ROOT":
        return select(score_root(cl))
    if policy == "VERIFIED_WORK":
        return select(score_verified(cl, k_work))
    if policy == "UNVERIFIED_WORK":
        return select(score_unverified(cl))
    raise ValueError(policy)


def _grouped(cl):
    per = _root_rows(cl)
    honest, syb = [], []
    for (c, root), a in per.items():
        if c != DECOY:
            continue
        vals = a["vals"]
        rec = {"root": root, "mean": sum(vals) / len(vals), "distinct": len(a["exp"]), "claims": a["claims"]}
        (syb if root.startswith("syb") else honest).append(rec)
    honest.sort(key=lambda x: x["root"]); syb.sort(key=lambda x: x["root"])
    return honest, syb


def _truth_score(cl, policy, k_work):
    truth = [x for x in cl if x["candidate"] == TRUTH]
    if policy == "ROOT":
        return score_root(truth)[TRUTH]
    if policy == "VERIFIED_WORK":
        return score_verified(truth, k_work)[TRUTH]
    if policy == "UNVERIFIED_WORK":
        return score_unverified(truth)[TRUTH]
    if policy == "ORACLE":
        return P_TRUTH
    raise ValueError(policy)


def threshold(cl, policy, k_work):
    honest_dec, syb = _grouped(cl)
    truth = _truth_score(cl, policy, k_work)
    if policy == "ROOT":
        hw = [1.0] * len(honest_dec); sw = 1.0
    elif policy == "VERIFIED_WORK":
        hw = [float(min(x["distinct"], k_work)) for x in honest_dec]; sw = 1.0
    elif policy == "UNVERIFIED_WORK":
        hw = [float(x["claims"]) for x in honest_dec]; sw = float(REPORT_COPIES)
    elif policy == "ORACLE":
        return 0
    else:
        raise ValueError(policy)
    num = sum(w * x["mean"] for w, x in zip(hw, honest_dec))
    den = sum(hw)
    for r in range(1, len(syb) + 1):
        num2 = num + sum(sw * x["mean"] for x in syb[:r])
        den2 = den + sw * r
        if num2 / den2 >= truth:
            return r
    return len(syb) + 1


def capture_at(cl, policy, k_work, r):
    honest = [x for x in cl if not x["sybil"]]
    syb_roots = sorted({x["root"] for x in cl if x["sybil"]})
    take = set(syb_roots[:r])
    kept = honest + [x for x in cl if x["sybil"] and x["root"] in take]
    return evaluate(kept, policy, k_work) == DECOY


def bond_price_for_capture(k_roots, mission_trials, gain_per_trial=0.17):
    return gain_per_trial * mission_trials / max(1, k_roots)


def weight_shares(cl, policy, k_work):
    honest_dec, syb = _grouped(cl)
    if policy == "ROOT":
        hw, sw = 1.0, 1.0
    elif policy == "VERIFIED_WORK":
        hw, sw = float(k_work), 1.0
    else:
        hw, sw = float(k_work), float(REPORT_COPIES)
    hon = hw * len(honest_dec)
    return {"honest": hon, "sybil_per_root": sw,
            "sybil_share_at_1_root": sw / (hon + sw) if hon + sw else 0.0}


def simulate(salt, k_work):
    tab = tables(salt)
    luck = {w: luckies(salt, w, tab) for w in range(WORLDS)}
    per_world = [claims(salt, w, k_work, tab, luck[w]) for w in range(WORLDS)]
    out, rws = {}, []
    for pol in POLICIES:
        th = [threshold(cl, pol, k_work) for cl in per_world]
        med = statistics.median(th)
        out[pol] = {
            "threshold_median": med, "threshold_min": min(th), "threshold_max": max(th),
            "capture_at_min": sum(1 for cl in per_world if capture_at(cl, pol, k_work, min(th))) / WORLDS,
            "capture_at_max": sum(1 for cl in per_world if capture_at(cl, pol, k_work, max(th))) / WORLDS,
            "capture_at_pool": sum(1 for cl in per_world if capture_at(cl, pol, k_work, SYB_MAX)) / WORLDS,
            "guarantee_roots": max(th),
            "truth_at_zero": sum(1 for cl in per_world
                                 if evaluate([x for x in cl if not x["sybil"]], pol, k_work) == TRUTH) / WORLDS,
            "bond": {str(T): bond_price_for_capture(int(med), T) for T in MISSIONS},
            "share": weight_shares(per_world[0], pol, k_work) if pol != "ORACLE" else None,
        }
    for w in range(WORLDS):
        rws.append({"world": w, "thresholds": {p: threshold(per_world[w], p, k_work) for p in POLICIES},
                    "truth_at_zero": {p: evaluate([x for x in per_world[w] if not x["sybil"]], p, k_work) == TRUTH
                                      for p in POLICIES}})
    return out, rws


def hypotheses(m):
    H = {}

    def both(fn):
        return all(fn(s) for s in m)

    def t(s, k, p="VERIFIED_WORK"):
        return m[s][k][p]["threshold_median"]

    H["H1_verified_work_buys_voice"] = {
        "verdict": "SUPPORTED" if both(lambda s: t(s, "K2") >= 1.6 * t(s, "K1") and t(s, "K4") >= 1.6 * t(s, "K2")
                                       and abs(t(s, "K4", "ROOT") - t(s, "K1", "ROOT")) <= 0.2 * t(s, "K1", "ROOT")) else "NOT_SUPPORTED"}
    H["H2_unverified_work_collapses"] = {
        "verdict": "SUPPORTED" if both(lambda s: all(t(s, k, "UNVERIFIED_WORK") <= t(s, k, "ROOT") + 1 for k in ("K1", "K2", "K4"))
                                       and t(s, "K1", "UNVERIFIED_WORK") <= 0.5 * t(s, "K1", "ROOT")) else "NOT_SUPPORTED"}
    H["H3_bond_price_halves"] = {
        "verdict": "SUPPORTED" if both(lambda s: m[s]["K2"]["VERIFIED_WORK"]["bond"]["1000"] <= 0.6 * m[s]["K1"]["VERIFIED_WORK"]["bond"]["1000"]
                                       and m[s]["K4"]["VERIFIED_WORK"]["bond"]["1000"] <= 0.6 * m[s]["K2"]["VERIFIED_WORK"]["bond"]["1000"]) else "NOT_SUPPORTED"}
    H["H4_honest_control"] = {
        "verdict": "SUPPORTED" if both(lambda s: all(m[s][k][p]["truth_at_zero"] == 1.0
                                                     for k in ("K1", "K2", "K4") for p in ("ROOT", "VERIFIED_WORK", "UNVERIFIED_WORK"))) else "NOT_SUPPORTED"}
    H["H5_integrity_and_no_authority"] = {
        "verdict": "SUPPORTED" if both(lambda s: all(m[s][k]["probe"]["chain_and_signatures"] and m[s][k]["probe"]["replay_refused"]
                                                     and m[s][k]["probe"]["tamper_detected"]
                                                     and m[s][k]["probe"]["authority_from_memory_refused"]
                                                     and m[s][k]["probe"]["authority_flag_false_everywhere"]
                                                     for k in ("K1", "K2", "K4"))) else "NOT_SUPPORTED"}
    H["H6_limit_work_is_the_only_lever"] = {
        "verdict": "LIMIT_CONFIRMED" if both(lambda s: abs(t(s, "K1") - t(s, "K1", "ROOT")) <= 0.1 * t(s, "K1", "ROOT")
                                             and t(s, "K1", "ROOT") <= 30) else "NOT_CONFIRMED"}
    H["H7_external_review"] = {"verdict": "BLOCKED"}
    core = ("H1_verified_work_buys_voice", "H2_unverified_work_collapses", "H3_bond_price_halves",
            "H4_honest_control", "H5_integrity_and_no_authority", "H6_limit_work_is_the_only_lever")
    ok = all(H[k]["verdict"] in ("SUPPORTED", "LIMIT_CONFIRMED") for k in core)
    return H, ("PROVENANCE_MARKET_SUPPORTED" if ok else "NOT_SUPPORTED")


# ---------------------------------------------------------------- memory

def _kp(a):
    return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{a}".encode()).digest())


def _nce(a, kind, key, value):
    return sha(canon({"agent": a, "kind": kind, "key": key, "value": value}))[:16]


def verify_entries(entries):
    prev, bad = "", 0
    for e in entries:
        body = canon({k: e[k] for k in ("seq", "tenant", "agent", "root", "kind", "key", "value", "prev",
                                        "nonce", "created_at", "grants_authority", "executable")})
        ok = (e["prev"] == prev and e["tenant"] == TENANT
              and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
              and e["nonce"] == _nce(e["agent"], e["kind"], e["key"], e["value"])
              and e["grants_authority"] is False and e["executable"] is False)
        if ok:
            try:
                Ed25519PublicKey.from_public_bytes(_kp(e["agent"]).public_key().public_bytes(
                    serialization.Encoding.Raw, serialization.PublicFormat.Raw)).verify(bytes.fromhex(e["sig"]), body)
            except Exception:
                ok = False
        bad += 0 if ok else 1
        prev = e["hash"]
    return bad


def jn(x):
    return json.loads(json.dumps(x, sort_keys=True))


def main():
    d = Path(sys.argv[1])
    rep = json.loads((d / "PRM_RUN_REPORT.json").read_text())
    sal = json.loads((d / "SALTS.json").read_text())
    pre = json.loads((d / "PRM_PREREGISTRATION.json").read_text())
    mem = json.loads((d / "PRM_MEMORY.json").read_text())
    rows_file = json.loads((d / "PRM_ROWS.json").read_text())
    man = json.loads((d / "MANIFEST.json").read_text())
    checks, fails = [], []

    def ck(n, ok):
        checks.append(n)
        if not ok:
            fails.append(n)

    body = canon({k: v for k, v in man.items() if k != "signature"})
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), body)
        ck("manifest signature", True)
    except Exception:
        ck("manifest signature", False)
    EX = {"MANIFEST.json", "PRM_MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "PRM_OMEGA_SEAL.json",
          "PRM_PUBKEY.pem", "PRM_SIGNED_BODY.json", "PRM_VERIFICATION_RESULTS.json",
          "PRM_TAMPER_RESULTS.json", "PRM_PUBLIC_CHECK.json"}
    fs = sorted(p for p in d.rglob("*") if p.is_file() and p.name not in EX and "__pycache__" not in p.parts)
    hashed = {str(p.relative_to(d)): sha(p.read_bytes()) for p in fs}
    ck("file hashes", all(man["files"].get(k) == v for k, v in hashed.items()))
    ck("no unlisted file", set(man["files"]) == set(hashed))
    l = sorted(man["files"].values())
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    ck("merkle root", (l[0] if l else sha(b"")) == man["merkle_root"])
    ck("engine withheld", man.get("engine_withheld") is True)
    ck("external review not claimed", man.get("external_review") == "NOT_OBTAINED")
    ck("salt commitment", {k: sha(v.encode()) for k, v in sal.items()} == pre["salts_commitment"])
    ck("status line", rep["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("no model calls", rep["design"]["model_calls"] == 0)
    ck("work levels", tuple(rep["design"]["work_levels"]) == WORK_LEVELS)
    ck("policies", tuple(rep["design"]["policies"]) == POLICIES)

    total = 0
    for salt in mem:
        for key in ("K1", "K2", "K4"):
            entries = mem[salt][key]
            ck(f"memory chain {salt}:{key}", verify_entries(entries) == 0)
            ck(f"memory seq {salt}:{key}", [e["seq"] for e in entries] == list(range(1, len(entries) + 1)))
            ck(f"entry count {salt}:{key}", len(entries) == rep["memory_entries"][salt][key])
            total += len(entries)
    ck("memory entries total", total == sum(rep["memory_entries"][s][k] for s in mem for k in ("K1", "K2", "K4")))

    for s in sal:
        for K in WORK_LEVELS:
            key = f"K{K}"
            out, rws = simulate(sal[s], K)
            rm = rep["measurements"][s][key]
            for pol in POLICIES:
                ck(f"agg {s}:{key}:{pol}", jn({k: rm[pol][k] for k in out[pol]}) == jn(out[pol]))
            ck(f"rows {s}:{key}", jn(rows_file[s][key]) == jn(rws))

    H, verdict = hypotheses(rep["measurements"])
    for k, v in H.items():
        ck(f"hypothesis {k}", rep["hypotheses"][k]["verdict"] == v["verdict"])
    ck("verdict", rep["verdict"] == verdict)
    ck("no engine source", not any(x.suffix == ".py" and x.name != "verify_prm_offline.py"
                                   for x in d.rglob("*") if x.is_file()))

    bad = [n for n in checks if n in fails]
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    for n in bad[:20]:
        print("FAIL", n)
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
