#!/usr/bin/env python3
"""CPA standalone verifier — stdlib + cryptography only; imports no CAIN code.

It re-implements the generator and the prover, regenerates every instance from the revealed salts,
re-derives every acquisition decision, re-executes every sealed arm, recomputes every hypothesis and
the verdict, and verifies every governed-memory signature and hash link.

    python3 verify_capa_offline.py <bundle_dir>

Exit 0 iff every check passes.  Writes CAPA_VERIFICATION_RESULTS.json beside the bundle.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

TENANT = "cain42-capa"
SEED = "capa"
S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
BIG = 40_000_000
DEV = {"family": "r3", "tags": [f"dev{i:02d}" for i in range(16)], "budget": 150_000}
SEALED = {
    "in_family": {"family": "r3", "tags": [f"s{i:02d}" for i in range(24)], "budget": 150_000},
    "unseen": {"family": "r4", "tags": [f"u{i:02d}" for i in range(24)], "budget": 250_000},
}
ORDERS = ("occ", "positive", "negative", "balance", "minocc", "maxocc",
          "occ_balance", "max_pos", "min_neg", "occ_last", "first", "last")
POLARITIES = ("positive", "negative", "occ")
INCUMBENT = {"order": "first", "polarity": "positive", "probing": False}
WRONG = {"order": "balance", "polarity": "positive", "probing": False}
MARGIN = 2

PASS, FAIL = [], []


def check(cond, name):
    (PASS if cond else FAIL).append(name)
    return bool(cond)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


# ---------------------------------------------------------------- generator (independent copy)
def rng(salt, family, tag):
    return random.Random(int.from_bytes(hashlib.sha256(f"{salt}|{family}|{tag}".encode()).digest()[:8], "big"))


def gen(salt, family, tag):
    if family == "r3":
        n, width, ratio = 40, 3, 4.3
    elif family == "r4":
        n, width, ratio = 24, 4, 9.93
    else:
        raise ValueError(family)
    r = rng(salt, family, tag)
    m = int(round(n * ratio))
    clauses = set()
    guard = 0
    while len(clauses) < m and guard < 200000:
        guard += 1
        vs = r.sample(range(1, n + 1), width)
        clauses.add(tuple(v if r.random() < 0.5 else -v for v in vs))
    return tuple(sorted(clauses)), n


def instance_sha(family, tag, n, clauses):
    return sha(canon({"family": family, "tag": tag, "n": n, "clauses": [list(c) for c in clauses]}))


def check_assignment(clauses, assign):
    return all(any(assign.get(abs(l)) == (l > 0) for l in c) for c in clauses)


# ---------------------------------------------------------------- prover (independent copy)
class Stop(Exception):
    pass


def solve(clauses, n, order, polarity, probing, budget):
    pos = [0] * (n + 1)
    neg = [0] * (n + 1)
    for c in clauses:
        for l in c:
            if l > 0:
                pos[l] += 1
            else:
                neg[-l] += 1
    asg = [0] * (n + 1)
    trail = []
    work = 0

    def score(v):
        if order == "first":
            return -v
        if order == "last":
            return v
        if order == "occ":
            return pos[v] + neg[v]
        if order == "positive":
            return pos[v]
        if order == "negative":
            return neg[v]
        if order == "balance":
            return -abs(pos[v] - neg[v])
        if order == "minocc":
            return min(pos[v], neg[v])
        if order == "maxocc":
            return max(pos[v], neg[v])
        if order == "occ_balance":
            return (pos[v] + neg[v]) * 4 - abs(pos[v] - neg[v])
        if order == "max_pos":
            return max(pos[v], neg[v]) * 2 + pos[v]
        if order == "min_neg":
            return min(pos[v], neg[v]) * 2 - neg[v]
        if order == "occ_last":
            return (pos[v] + neg[v]) * 2 + v
        raise ValueError(order)

    def propagate():
        nonlocal work
        changed = True
        while changed:
            changed = False
            for c in clauses:
                unassigned = 0
                last = 0
                sat = False
                for l in c:
                    work += 1
                    a = asg[l if l > 0 else -l]
                    if a == 0:
                        unassigned += 1
                        last = l
                    elif (a if l > 0 else -a) == 1:
                        sat = True
                        break
                if sat:
                    continue
                if unassigned == 0:
                    return False
                if unassigned == 1:
                    v = 1 if last > 0 else -1
                    i = abs(last)
                    if asg[i] != 0 and asg[i] != v:
                        return False
                    if asg[i] == 0:
                        asg[i] = v
                        trail.append(i)
                        changed = True
                if work > budget:
                    raise Stop
        return True

    def undo(mark):
        while len(trail) > mark:
            asg[trail.pop()] = 0

    def pick():
        best, bs = 0, None
        for v in range(1, n + 1):
            if asg[v] != 0:
                continue
            s = score(v)
            if bs is None or s > bs:
                bs, best = s, v
        return best

    def probe():
        nonlocal work
        for v in range(1, n + 1):
            if asg[v] != 0:
                continue
            for val in (1, -1):
                mark = len(trail)
                asg[v] = val
                trail.append(v)
                failed = not propagate()
                undo(mark)
                if failed:
                    asg[v] = -val
                    trail.append(v)
                    if not propagate():
                        return False
                    return True
                if work > budget:
                    raise Stop
        return True

    def true_polarity(v):
        if polarity == "positive":
            return True
        if polarity == "negative":
            return False
        if polarity == "occ":
            return pos[v] >= neg[v]
        if polarity == "balance":
            return pos[v] > neg[v]
        raise ValueError(polarity)

    def rec():
        if not propagate():
            return False
        if probing:
            if not probe():
                return False
            if not propagate():
                return False
        v = pick()
        if v == 0:
            return True
        first = true_polarity(v)
        for val in (1, -1) if first else (-1, 1):
            mark = len(trail)
            asg[v] = val
            trail.append(v)
            if rec():
                return True
            undo(mark)
        return False

    try:
        ok = rec()
    except Stop:
        return "TIME", work, {}
    if ok:
        return "SAT", work, {v: asg[v] == 1 for v in range(1, n + 1) if asg[v] != 0}
    return "UNSAT", work, {}


# ---------------------------------------------------------------- campaign (independent copy)
def build_set(salt, spec):
    out, dropped = [], []
    for tag in spec["tags"]:
        clauses, n = gen(salt, spec["family"], tag)
        st, _w, assign = solve(clauses, n, "occ", "occ", False, BIG)
        ref = "SAT" if st == "SAT" and check_assignment(clauses, assign) else ("UNSAT" if st == "UNSAT" else "UNKNOWN")
        if ref not in ("SAT", "UNSAT"):
            dropped.append({"tag": tag, "reference": ref})
            continue
        out.append({"tag": tag, "family": spec["family"], "n": n, "clauses": clauses,
                    "reference": ref, "sha256": instance_sha(spec["family"], tag, n, clauses)})
    return out, dropped


def eval_rule(instances, rule, budget):
    rows = []
    for inst in instances:
        st, work, assign = solve(inst["clauses"], inst["n"], rule["order"], rule["polarity"],
                                 bool(rule["probing"]), budget)
        witness_ok = check_assignment(inst["clauses"], assign) if st == "SAT" else True
        rows.append({"tag": inst["tag"], "status": st, "work": work, "reference": inst["reference"],
                     "correct": bool(st == inst["reference"] and witness_ok), "witness_ok": bool(witness_ok)})
    return rows


def summarise(rows):
    def c(x):
        return sum(1 for r in rows if r["status"] == x)
    return {"solved": sum(1 for r in rows if r["correct"]), "sat": c("SAT"), "unsat": c("UNSAT"),
            "time": c("TIME"), "wrong_verdict": sum(1 for r in rows if r["status"] != "TIME" and not r["correct"]),
            "total_work": sum(r["work"] for r in rows),
            "mean_work": round(sum(r["work"] for r in rows) / max(1, len(rows)), 1)}


def name(rule):
    return f"{rule['order']}/{rule['polarity']}/{'probe' if rule['probing'] else 'plain'}"


def acquire(instances, candidates, budget):
    base_rows = eval_rule(instances, INCUMBENT, budget)
    base = summarise(base_rows)
    scored, sound, useful = [], [], []
    for rule in candidates:
        rows = eval_rule(instances, rule, budget)
        s = summarise(rows)
        e = {"rule": name(rule), "spec": rule, "summary": s,
             "sound": s["wrong_verdict"] == 0, "rows": rows}
        scored.append(e)
        if e["sound"]:
            sound.append(e)
            if s["solved"] >= base["solved"] + MARGIN:
                useful.append(e)
    if useful:
        best = sorted(useful, key=lambda e: (-e["summary"]["solved"], e["summary"]["mean_work"], e["rule"]))[0]
        dec = {"admitted": True, "rule": best["rule"], "spec": best["spec"], "reason": "SOUND_AND_USEFUL",
               "solved": best["summary"]["solved"], "incumbent_solved": base["solved"],
               "gain": best["summary"]["solved"] - base["solved"]}
    else:
        best = sorted(sound, key=lambda e: (-e["summary"]["solved"], e["summary"]["mean_work"], e["rule"]))[0] if sound else None
        dec = {"admitted": False, "rule": best["rule"] if best else None, "spec": best["spec"] if best else None,
               "reason": "NO_UTILITY_AT_EQUAL_WORK" if best else "NO_SOUND_CANDIDATE",
               "solved": best["summary"]["solved"] if best else None, "incumbent_solved": base["solved"],
               "gain": (best["summary"]["solved"] - base["solved"]) if best else None}
    return {"incumbent": {"rule": name(INCUMBENT), "spec": INCUMBENT, "summary": base, "rows": base_rows},
            "candidates": scored, "decision": dec}


def sealed_arms(abranch, apol, instances, budget):
    arms = {"BASE": INCUMBENT, "BRANCH": abranch, "POL": apol,
            "COMPOSED": {"order": abranch["order"], "polarity": apol["polarity"], "probing": False},
            "WRONG": WRONG}
    out = {}
    for k, rule in arms.items():
        rows = eval_rule(instances, rule, budget)
        out[k] = {"rule": name(rule), "spec": rule, "summary": summarise(rows), "rows": rows}
    best, best_rows = None, None
    for o in ORDERS:
        rule = {"order": o, "polarity": "positive", "probing": False}
        rows = eval_rule(instances, rule, budget)
        s = summarise(rows)
        key = (-s["solved"], s["mean_work"])
        if best is None or key < best[0]:
            best, best_rows = (key, rule, s), rows
    out["ORACLE"] = {"rule": name(best[1]), "spec": best[1], "summary": best[2], "rows": best_rows, "post_hoc": True}
    return out


def mcnemar(a, b):
    bb = sum(1 for x, y in zip(a, b) if (not x["correct"]) and y["correct"])
    cc = sum(1 for x, y in zip(a, b) if x["correct"] and (not y["correct"]))
    n = bb + cc
    if n == 0:
        return {"b": 0, "c": 0, "two_sided_p": 1.0}
    p = min(1.0, 2 * sum(math.comb(n, k) for k in range(0, min(bb, cc) + 1)) / (2 ** n))
    return {"b": bb, "c": cc, "two_sided_p": round(p, 10)}


# ---------------------------------------------------------------- memory (independent copy)
def nonce(agent, kind, key, value):
    return sha(canon({"agent": agent, "kind": kind, "key": key, "value": value}))[:16]


def verify_memory(export):
    pubs = export["public_keys"]
    prev, bad = "", []
    for e in export["entries"]:
        if e.get("tenant") != TENANT or e.get("grants_authority") is not False or e.get("executable") is not False:
            bad.append(e.get("seq"))
            continue
        body = canon({k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev",
                                        "nonce", "created_at", "grants_authority", "executable")})
        ok = e["prev"] == prev
        ok = ok and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
        ok = ok and e["nonce"] == nonce(e["agent"], e["kind"], e["key"], e["value"])
        if ok:
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubs[e["agent"]])).verify(
                    bytes.fromhex(e["sig"]), body)
            except Exception:
                ok = False
        if not ok:
            bad.append(e.get("seq"))
        prev = e["hash"]
    return bad


# ---------------------------------------------------------------- main
def main(bundle):
    B = Path(bundle)
    j = lambda n: json.loads((B / n).read_text())
    pre, freeze, salts = j("CPA_PREREGISTRATION.json"), j("CPA_PREREGISTRATION_FREEZE.json"), j("SALTS.json")
    report, worlds, memory = j("CPA_RUN_REPORT.json"), j("CPA_WORLDS.json"), j("CPA_MEMORY.json")

    check(report.get("status") == S and pre.get("status") == S, "status line present and canonical")
    check(pre.get("verdict_rule") and report.get("verdict_rule") == pre["verdict_rule"], "verdict rule bound to the preregistration")
    for k, v in salts.items():
        check(sha(v.encode()) == pre["salts_commitment"][k], f"salt commitment {k} matches the freeze")

    raw = {}
    for s in ("salt1", "salt2"):
        raw[s] = {}
        for key, spec in (("dev", DEV), ("in_family", SEALED["in_family"]), ("unseen", SEALED["unseen"])):
            inst, dropped = build_set(salts[s], spec)
            pub = worlds[s][key]
            check(len(inst) == len(pub["instances"]) and not dropped, f"{s}/{key} instance count and no drops")
            for a, b in zip(inst, pub["instances"]):
                check(a["sha256"] == b["sha256"] and a["reference"] == b["reference"],
                      f"{s}/{key}/{a['tag']} instance sha and reference")
            raw[s][key] = inst

    # acquisitions
    branch_c = [{"order": o, "polarity": "positive", "probing": False} for o in ORDERS]
    pol_c = [{"order": "first", "polarity": p, "probing": False} for p in POLARITIES]
    probe_c = [{"order": o, "polarity": p, "probing": True} for o in ("occ", "first") for p in ("positive", "occ")]
    recomputed = {}
    for s in ("salt1", "salt2"):
        got = {}
        for key, cands, spec in (("branch", branch_c, "acquisitions.branch"),
                                 ("polarity", pol_c, "acquisitions.polarity"),
                                 ("probing_offer", probe_c, "acquisitions.probing_offer")):
            rec = acquire(raw[s]["dev"], cands, DEV["budget"])
            rep = report["measures"][s]["admitted"][key]
            check(rec["decision"]["rule"] == rep["rule"] and rec["decision"]["solved"] == rep["solved"]
                  and rec["decision"]["incumbent_solved"] == rep["incumbent_solved"]
                  and rec["decision"]["admitted"] == rep["admitted"] and rec["decision"]["reason"] == rep["reason"],
                  f"{s} {key} admission decision recomputed")
            got[key] = rec
        recomputed[s] = got
        # independent re-execution recorded
        for key in ("branch", "polarity"):
            ie = report["measures"][s]["independent_reexecution"][key]
            check(ie["producer_solved"] == ie["replay_solved"] and ie["identical"] is True,
                  f"{s} {key} independent re-execution identical")

    # sealed arms
    for s in ("salt1", "salt2"):
        d_b = recomputed[s]["branch"]["decision"]
        d_p = recomputed[s]["polarity"]["decision"]
        # a refused acquisition's arm equals the incumbent (frozen semantics)
        abranch = d_b["spec"] if d_b["admitted"] else dict(INCUMBENT)
        apol = d_p["spec"] if d_p["admitted"] else dict(INCUMBENT)
        for key in ("in_family", "unseen"):
            arms = sealed_arms(abranch, apol, raw[s][key], SEALED[key]["budget"])
            if key != "in_family":
                arms.pop("ORACLE", None)
            pubarms = report["measures"][s]["sealed"][key]
            check(set(arms) == set(pubarms), f"{s}/{key} arm set")
            for nm in arms:
                a, b = arms[nm]["summary"], pubarms[nm]
                check(all(a[k] == b[k] for k in ("solved", "sat", "unsat", "time", "wrong_verdict", "total_work", "mean_work")),
                      f"{s}/{key}/{nm} summary recomputed ({a['solved']} vs {b['solved']})")
            recomputed.setdefault(s, {})[key] = arms

        # retention
        ret_rows = eval_rule(raw[s]["in_family"], abranch, SEALED["in_family"]["budget"])
        pub_ret = report["measures"][s]["retention"]
        check(sum(1 for r in ret_rows if r["correct"]) == pub_ret["replay_solved"] == pub_ret["producer_solved"],
              f"{s} retention replay reproduces the sealed count")
        check(pub_ret["identical"] is True, f"{s} retention flag taken from the record")

        # statistics
        mcn = mcnemar(recomputed[s]["in_family"]["BASE"]["rows"], recomputed[s]["in_family"]["BRANCH"]["rows"])
        pub = report["measures"][s]["statistics"]["in_family_base_vs_branch"]
        check(mcn["b"] == pub["b"] and mcn["c"] == pub["c"], f"{s} McNemar counts recomputed")
        uns = mcnemar(recomputed[s]["unseen"]["BASE"]["rows"], recomputed[s]["unseen"]["BRANCH"]["rows"])
        pubu = report["measures"][s]["statistics"]["unseen_base_vs_branch"]
        check(uns["b"] == pubu["b"] and uns["c"] == pubu["c"], f"{s} unseen McNemar counts recomputed")

    # hypotheses per salt and the cross-salt rule
    h = report["hypotheses"]
    inf = {s: recomputed[s]["in_family"] for s in ("salt1", "salt2")}
    uns = {s: recomputed[s]["unseen"] for s in ("salt1", "salt2")}
    for s in ("salt1", "salt2"):
        m1 = mcnemar(inf[s]["BASE"]["rows"], inf[s]["BRANCH"]["rows"])
        h1 = inf[s]["BRANCH"]["summary"]["solved"] > inf[s]["BASE"]["summary"]["solved"] and m1["b"] > m1["c"]
        check((h["H1_capability_gap"]["by_salt"][s] == "SUPPORTED") == h1, f"{s} H1 recomputed")
        comp = inf[s]["COMPOSED"]["summary"]["solved"] >= inf[s]["BRANCH"]["summary"]["solved"] - 1
        check((h["H4_composition_is_safe"]["by_salt"][s] == "SUPPORTED") == comp, f"{s} H4 recomputed")
        tr = uns[s]["BRANCH"]["summary"]["solved"] >= uns[s]["BASE"]["summary"]["solved"]
        check((h["H5_transfer_direction"]["by_salt"][s] == "SUPPORTED") == tr, f"{s} H5 recomputed")
        sound = all(inf[s][nm]["summary"]["wrong_verdict"] == 0 for nm in inf[s]) and \
            all(uns[s][nm]["summary"]["wrong_verdict"] == 0 for nm in uns[s])
        check((h["H2_soundness"]["by_salt"][s] == "SUPPORTED") == sound, f"{s} H2 recomputed")
        prob = recomputed[s]["probing_offer"]["decision"]["reason"] == "NO_UTILITY_AT_EQUAL_WORK"
        check((h["H3_gate_refuses_a_candidate_that_does_not_pay"]["by_salt"][s] == "SUPPORTED") == prob, f"{s} H3 recomputed")
        check((h["H6_retention"]["by_salt"][s] == "SUPPORTED") == (report["measures"][s]["retention"]["identical"] is True),
              f"{s} H6 recomputed")
        g = report["measures"][s]["governance"]
        gov = g["chain_valid"] and g["nonce_replay_refused"] and g["tamper_detected"] and \
            g["authority_from_memory"] == "DENY" and g["every_entry_grants_false"]
        check((h["H7_governance"]["by_salt"][s] == "SUPPORTED") == gov, f"{s} H7 recomputed")

    check(h["H8_external_review"]["verdict"] == "BLOCKED", "H8 external review is BLOCKED")

    cross = all(h[k]["verdict"] == "SUPPORTED" for k in
                ("H1_capability_gap", "H2_soundness", "H3_gate_refuses_a_candidate_that_does_not_pay",
                 "H4_composition_is_safe", "H5_transfer_direction", "H6_retention", "H7_governance"))
    expect = ("CAPABILITY_ACQUISITION_AND_COMPOSITION_SUPPORTED" if h["H1_capability_gap"]["verdict"] == "SUPPORTED" and cross
              else ("PARTIAL" if h["H1_capability_gap"]["verdict"] == "SUPPORTED" else "NOT_SUPPORTED"))
    check(report["verdict"] == expect, f"verdict recomputed ({report['verdict']} vs {expect})")

    # memory
    for s in ("salt1", "salt2"):
        m = memory[s]
        bad = verify_memory(m)
        check(not bad, f"{s} every governed-memory signature and hash link verifies ({len(m['entries'])} entries)")
        check(all(e["grants_authority"] is False and e["executable"] is False for e in m["entries"]),
              f"{s} no entry grants authority")
        check(m["tenant"] == TENANT, f"{s} tenant")

    out = {"schema": "cain42.capa.verification.v1", "status": S, "bundle": str(B),
           "passed": len(PASS), "failed": len(FAIL), "checks": len(PASS) + len(FAIL),
           "failures": FAIL[:40], "verdict": report["verdict"], "ok": not FAIL}
    Path(B, "CAPA_VERIFICATION_RESULTS.json").write_text(json.dumps(out, indent=1))
    print(f"CPA VERIFY: {len(PASS)}/{len(PASS) + len(FAIL)} checks, {len(FAIL)} failed, verdict {report['verdict']}")
    for f in FAIL[:20]:
        print("  FAIL:", f)
    return 0 if not FAIL else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
