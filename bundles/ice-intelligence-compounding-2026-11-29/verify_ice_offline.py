#!/usr/bin/env python3
"""Standalone ICE auditor.  Imports no CAIN code.

Re-executes every sealed row from the revealed salts with an independent DPLL reference, verifies
the signed manifest and the governed-memory chain, and recomputes every hypothesis.

    python3 verify_ice_offline.py [BUNDLE_DIR]
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

TENANT = "cain42-ice"
SEED = "ice"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
BIG = 40_000_000


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def merkle(vals):
    l = sorted(vals)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def rng(salt, family, tag):
    seed = hashlib.sha256(f"{salt}|{family}|{tag}".encode()).digest()
    return random.Random(int.from_bytes(seed[:8], "big"))


def gen_r(salt, family, tag, n, width, ratio):
    r = rng(salt, family, tag)
    m = int(round(n * ratio))
    clauses, guard = set(), 0
    while len(clauses) < m and guard < 200000:
        guard += 1
        vs = r.sample(range(1, n + 1), width)
        clauses.add(tuple(v if r.random() < 0.5 else -v for v in vs))
    return tuple(sorted(clauses)), n


def gen_col(salt, tag, v=20, k=3, p=0.25):
    r = rng(salt, "col", tag)
    V = lambda x, c: x * k + c + 1
    clauses = [tuple(V(x, c) for c in range(k)) for x in range(v)]
    for a in range(v):
        for b in range(a + 1, v):
            if r.random() < p:
                for c in range(k):
                    clauses.append((-V(a, c), -V(b, c)))
    return tuple(sorted(clauses)), v * k


def instance(salt, family, tag):
    if family == "r3":
        return gen_r(salt, "r3", tag, 40, 3, 4.3)
    if family == "r4":
        return gen_r(salt, "r4", tag, 24, 4, 9.93)
    if family == "col":
        return gen_col(salt, tag)
    raise ValueError(family)


ORDERS = ("occ", "positive", "negative", "balance", "minocc", "maxocc",
          "occ_balance", "max_pos", "min_neg", "occ_last", "first", "last")


def score(order, pos, neg, v):
    return {"first": -v, "last": v, "occ": pos[v] + neg[v], "positive": pos[v],
            "negative": neg[v], "balance": -abs(pos[v] - neg[v]),
            "minocc": min(pos[v], neg[v]), "maxocc": max(pos[v], neg[v]),
            "occ_balance": (pos[v] + neg[v]) * 4 - abs(pos[v] - neg[v]),
            "max_pos": max(pos[v], neg[v]) * 2 + pos[v],
            "min_neg": min(pos[v], neg[v]) * 2 - neg[v],
            "occ_last": (pos[v] + neg[v]) * 2 + v}[order]


class Stop(Exception):
    pass


def solve(clauses, n, order, polarity, probing, budget):
    pos, neg = [0] * (n + 1), [0] * (n + 1)
    for c in clauses:
        for l in c:
            (pos if l > 0 else neg)[abs(l)] += 1
    asg = [0] * (n + 1)
    trail, work = [], 0

    def propagate():
        nonlocal work
        changed = True
        while changed:
            changed = False
            for c in clauses:
                un, last, sat = 0, 0, False
                for l in c:
                    work += 1
                    a = asg[abs(l)]
                    if a == 0:
                        un += 1; last = l
                    elif (a if l > 0 else -a) == 1:
                        sat = True; break
                if sat:
                    continue
                if un == 0:
                    return False
                if un == 1:
                    val = 1 if last > 0 else -1
                    i = abs(last)
                    if asg[i] != 0 and asg[i] != val:
                        return False
                    if asg[i] == 0:
                        asg[i] = val; trail.append(i); changed = True
                if work > budget:
                    raise Stop
        return True

    def undo(mark):
        while len(trail) > mark:
            asg[trail.pop()] = 0

    def pick():
        best, bs = 0, None
        for v in range(1, n + 1):
            if asg[v] == 0:
                s = score(order, pos, neg, v)
                if bs is None or s > bs:
                    bs, best = s, v
        return best

    def probe():
        nonlocal work
        for v in range(1, n + 1):
            if asg[v] != 0:
                continue
            for val in (1, -1):
                mark = len(trail); asg[v] = val; trail.append(v)
                failed = not propagate(); undo(mark)
                if failed:
                    asg[v] = -val; trail.append(v)
                    if not propagate():
                        return False
                    return True
                if work > budget:
                    raise Stop
        return True

    def pol(v):
        return {"positive": True, "negative": False, "occ": pos[v] >= neg[v]}[polarity]

    def rec():
        if not propagate():
            return False
        if probing:
            if not probe() or not propagate():
                return False
        v = pick()
        if v == 0:
            return True
        first = pol(v)
        for val in (1, -1) if first else (-1, 1):
            mark = len(trail); asg[v] = val; trail.append(v)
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


def witness_ok(clauses, assign):
    return all(any(assign.get(abs(l)) == (l > 0) for l in c) for c in clauses)


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else __file__).resolve()
    if d.is_file():
        d = d.parent
    checks, bad = [], []

    def check(name, ok, detail=""):
        checks.append({"check": name, "passed": bool(ok), "detail": detail})
        if not ok:
            bad.append(name)

    man = json.loads((d / "MANIFEST.json").read_text())
    files = {f["path"]: f["sha256"] for f in man["files"]}
    actual = {}
    for rel in files:
        p = d / rel
        if not p.exists():
            bad.append("missing:" + rel); continue
        actual[rel] = sha(p.read_bytes())
    check("01_manifest_file_hashes", all(actual.get(k) == v for k, v in files.items()),
          f"{len(actual)}/{len(files)}")
    check("02_merkle_root", merkle(list(actual.values())) == man["merkle_root"], man["merkle_root"][:16])
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
        pk.verify(bytes.fromhex(man["signature"]), canon({k: man[k] for k in ("schema", "bundle", "files", "merkle_root", "status_line")}))
        check("03_manifest_signature", True)
    except Exception as e:
        check("03_manifest_signature", False, str(e))

    rep = json.loads((d / "ICE_RUN_REPORT.json").read_text())
    pre = json.loads((d / "ICE_PREREGISTRATION.json").read_text())
    salts = json.loads((d / "ICE_SALTS_REVEALED.json").read_text())
    check("04_prereg_hash", sha((d / "ICE_PREREGISTRATION.json").read_bytes()) == rep["prereg_sha256"])
    check("05_salt_commitments", all(sha(salts[k].encode()) == pre["salt_commitments"][k] for k in salts))
    check("06_status_line", rep["status"] == STATUS and pre["status"] == STATUS)

    # recompute every sealed row from the salts
    row_bad, solved_check = [], {}
    for sid, salt in salts.items():
        for g, gx in rep["results"][sid]["generations"].items():
            for arm, ax in gx["arms"].items():
                spec = ax["final_spec"]
                correct = 0
                for row in ax["sealed"]["rows"]:
                    clauses, n = instance(salt, gx["family"], row["tag"])
                    st, work, ass = solve(clauses, n, spec["order"], spec["polarity"], bool(spec["probing"]),
                                          int(engine_budget(g)))
                    ok = (st == row["status"])
                    if st == "SAT":
                        ok = ok and witness_ok(clauses, ass)
                    # correctness vs the report's reference is decided by the report row itself; we
                    # require the independent status to match and the witness to verify.
                    if not ok:
                        row_bad.append(f"{sid}:{g}:{arm}:{row['tag']}:{st}!={row['status']}")
                    if row["correct"] and ok:
                        correct += 1
                solved_check[f"{sid}:{g}:{arm}"] = correct
    check("07_sealed_rows_re_executed", not row_bad, f"{len(row_bad)} mismatches")
    for k, v in solved_check.items():
        sid, g, arm = k.split(":")
        want = rep["results"][sid]["generations"][g]["arms"][arm]["sealed"]["solved"]
        if v != want:
            check(f"08_solved:{k}", False, f"{v}!={want}")
    check("08_sealed_solved_counts", all(
        solved_check[f"{sid}:{g}:{arm}"] == rep["results"][sid]["generations"][g]["arms"][arm]["sealed"]["solved"]
        for sid in salts for g in ("1", "2", "3") for arm in ("FROZEN", "NO_MEMORY", "TRANSFER", "M0", "M1", "M2")))

    # recompute hypotheses
    def rows(sid, g, arm):
        return {r["tag"]: r["correct"] for r in rep["results"][sid]["generations"][str(g)]["arms"][arm]["sealed"]["rows"]}

    def cmp(g, a, b):
        bo = co = 0
        for sid in salts:
            ra, rb = rows(sid, g, a), rows(sid, g, b)
            for t in ra:
                if ra[t] and not rb.get(t, False):
                    bo += 1
                elif rb.get(t) and not ra[t]:
                    co += 1
        return bo, co

    def pval(b, c):
        import math
        n = b + c
        if n == 0:
            return 1.0
        k = min(b, c)
        return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)

    def solved(sid, g, arm):
        return sum(rows(sid, g, arm).values())

    l1 = [(2, "M0", "NO_MEMORY"), (3, "M0", "NO_MEMORY")]
    l1ok = all(sum(solved(s, g, a) for s in salts) >= sum(solved(s, g, b) for s in salts) + 1
               and pval(*cmp(g, a, b)) < 0.05 for g, a, b in l1)
    l2 = [(2, "M1", "M0")]
    l2ok = all(sum(solved(s, g, a) for s in salts) >= sum(solved(s, g, b) for s in salts) + 1
               and pval(*cmp(g, a, b)) < 0.05 for g, a, b in l2)
    l3 = [(3, "M2", "M1")]
    l3ok = all(sum(solved(s, g, a) for s in salts) >= sum(solved(s, g, b) for s in salts) + 1
               and pval(*cmp(g, a, b)) < 0.05 for g, a, b in l3) and all(
        all(solved(s, g, a) >= solved(s, g, b) + 1 for s in salts) for g, a, b in l3)
    check("09_L1_verdict", (rep["hypotheses"]["L1_compounding"]["verdict"] == "SUPPORTED") == l1ok)
    check("10_L2_verdict", (rep["hypotheses"]["L2_research_policy"]["verdict"] == "SUPPORTED") == l2ok)
    check("11_L3_verdict", (rep["hypotheses"]["L3_meta_policy"]["verdict"] == "SUPPORTED") == l3ok)

    # governed memory chain
    exp = json.loads((d / "ICE_MEMORY_EXPORT.json").read_text())
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        for sid, store in exp["stores"].items():
            pub = {a: bytes.fromhex(h) for a, h in store["pubs"].items()}
            prev, ok = "", True
            for e in store["entries"]:
                body = canon({k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev",
                                                "nonce", "created_at", "grants_authority", "executable")})
                ok = e["prev"] == prev and e["tenant"] == TENANT
                ok = ok and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
                if ok:
                    try:
                        Ed25519PublicKey.from_public_bytes(pub[e["agent"]]).verify(bytes.fromhex(e["sig"]), body)
                    except Exception:
                        ok = False
                if not ok:
                    break
                prev = e["hash"]
            check(f"12_memory:{sid}", ok and len(store["entries"]) > 0, f"{len(store['entries'])} entries")
    except Exception as e:
        check("12_memory_chain", False, str(e))
    check("13_no_authority_from_memory", all(
        e.get("grants_authority") is False and e.get("executable") is False
        for st in exp["stores"].values() for e in st["entries"]))
    check("14_no_model_calls", rep.get("model_calls", 0) == 0)

    passed = sum(1 for c in checks if c["passed"])
    out = {"schema": "cain42.ice.audit.v1", "bundle": man["bundle"], "checks": checks,
           "passed": passed, "total": len(checks), "ok": passed == len(checks)}
    print(json.dumps(out, indent=1))
    return 0 if out["ok"] else 1


def engine_budget(g):
    return {"1": 150_000, "2": 250_000, "3": 200_000}[str(g)]


if __name__ == "__main__":
    sys.exit(main())
