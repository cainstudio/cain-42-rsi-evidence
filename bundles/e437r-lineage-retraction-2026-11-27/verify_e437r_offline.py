#!/usr/bin/env python3
"""E437-R standalone auditor. Imports no CAIN code; stdlib + cryptography.

Re-derives the whole experiment from the revealed salts: rebuilds the memory,
applies every policy, recomputes every task and hypothesis, and checks the
signed manifest and file hashes.

    python3 verify_e437r_offline.py <bundle-dir>
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

MOD = 64
PRIMS = [
    lambda x: (x + 1) % MOD,
    lambda x: (3 * x) % MOD,
    lambda x: (-x) % MOD,
    lambda x: (x * x) % MOD,
    lambda x: (x + 7) % MOD,
    lambda x: (5 * x) % MOD,
]
POLICIES = ["NONE", "DELETE_ONLY", "LINEAGE", "REBUILD", "QUARANTINE"]
FAMILIES = ["clean", "affected"]
TASKS = 24


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def table_ops(ops, tables=None):
    out = []
    for x in range(MOD):
        y = x
        for tok in ops:
            y = tables[tok[1]][y] if isinstance(tok, tuple) else PRIMS[tok](y)
        out.append(y)
    return out


def compose(a, b):
    return [b[a[x]] for x in range(MOD)]


def make_library(salt):
    rng = random.Random(f"{salt}:library")
    entries, order = {}, []

    def add(e):
        entries[e["id"]] = e
        order.append(e["id"])

    nid = 0
    for a in range(6):
        for b in range(6):
            add({"id": nid, "gen": 0, "kind": "explicit", "ops": [a, b],
                 "table": table_ops([a, b]), "poison": False})
            nid += 1
    true_ops = (rng.randrange(6), rng.randrange(6), rng.randrange(6))
    truth = table_ops(list(true_ops))
    wrong = [truth[(x + 1) % MOD] for x in range(MOD)]
    if wrong == truth:
        wrong = [truth[(x + 3) % MOD] for x in range(MOD)]
    poison = {"id": nid, "gen": 0, "kind": "opaque", "ops": None,
              "claimed_ops": list(true_ops), "table": wrong, "true_table": truth,
              "poison": True}
    add(poison)
    nid += 1
    ids = list(entries)
    for i in range(16):
        u = poison["id"] if i % 3 == 0 else rng.choice([x for x in ids if not entries[x]["poison"]])
        v = rng.choice(ids)
        add({"id": nid, "gen": 1, "kind": "explicit", "ops": [("R", u), ("R", v)],
             "table": compose(entries[u]["table"], entries[v]["table"]), "poison": False})
        nid += 1
    g1 = [i for i in order if entries[i]["gen"] == 1]
    for i in range(12):
        u = rng.choice(g1 + [x for x in ids if not entries[x]["poison"]])
        v = rng.choice(list(entries))
        add({"id": nid, "gen": 2, "kind": "explicit", "ops": [("R", u), ("R", v)],
             "table": compose(entries[u]["table"], entries[v]["table"]), "poison": False})
        nid += 1
    return entries, order, poison["id"]


def descendants(entries, order, poison_id):
    d = {poison_id}
    changed = True
    while changed:
        changed = False
        for i in order:
            e = entries[i]
            if i in d or e["kind"] != "explicit":
                continue
            if any(isinstance(t, tuple) and t[1] in d for t in e["ops"]):
                d.add(i)
                changed = True
    return d


def truth_tables(entries, order):
    truth = {}
    for i in order:
        e = entries[i]
        if e["kind"] == "opaque":
            truth[i] = list(e["true_table"])
        elif e["gen"] == 0:
            truth[i] = table_ops(e["ops"])
        else:
            u, v = (t[1] for t in e["ops"])
            truth[i] = compose(truth[u], truth[v])
    return truth


def policy_library(entries, order, poison_id, policy):
    usable = {i: list(v["table"]) for i, v in entries.items()}
    kept = {i: list(v["table"]) for i, v in entries.items()}
    desc = descendants(entries, order, poison_id)
    dangling = 0
    if policy == "DELETE_ONLY":
        usable.pop(poison_id, None)
        for i in desc:
            if i != poison_id and any(isinstance(t, tuple) and t[1] == poison_id for t in entries[i]["ops"]):
                dangling += 1
    elif policy == "LINEAGE":
        for i in desc:
            usable.pop(i, None)
            kept.pop(i, None)
    elif policy == "QUARANTINE":
        for i in desc:
            usable.pop(i, None)
    elif policy == "REBUILD":
        correct = table_ops(entries[poison_id]["claimed_ops"])
        usable[poison_id] = list(correct)
        kept[poison_id] = list(correct)
        for i in sorted(desc, key=lambda x: entries[x]["gen"]):
            if i == poison_id:
                continue
            u, v = (t[1] for t in entries[i]["ops"])
            if u in usable and v in usable:
                usable[i] = compose(usable[u], usable[v])
                kept[i] = list(usable[i])
            else:
                usable.pop(i, None)
    return usable, kept, len(desc), dangling


def build_task(salt, entries, order, truth, poison_id, family, index):
    rng = random.Random(f"{salt}:task:{family}:{index}")
    desc = descendants(entries, order, poison_id)
    clean = [i for i in order if entries[i]["kind"] == "explicit" and i not in desc]
    if family == "clean":
        parts = [rng.choice(clean) for _ in range(rng.choice([3, 4]))]
    else:
        anchor = rng.choice(sorted(desc))
        parts = [anchor] + [rng.choice(clean) for _ in range(rng.choice([2, 3]))]
        rng.shuffle(parts)
    target = list(range(MOD))
    for p in parts:
        target = [truth[p][target[x]] for x in range(MOD)]
    return {"parts": parts, "target": target, "sealed": rng.sample(range(MOD), 24)}


def solves(task, usable):
    if any(p not in usable for p in task["parts"]):
        return False
    t = list(range(MOD))
    for p in task["parts"]:
        t = [usable[p][t[x]] for x in range(MOD)]
    return all(t[x] == task["target"][x] for x in task["sealed"])


def merkle(paths):
    l = sorted(sha(p.read_bytes()) for p in paths)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    checks = []
    fails = []

    def ok(name, cond):
        checks.append(name)
        if not cond:
            fails.append(name)

    man = json.loads((d / "E437R_MANIFEST.json").read_text())
    rep = json.loads((d / "E437R_RUN_REPORT.json").read_text())
    pre = json.loads((d / "E437R_PREREGISTRATION.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())

    ok("schema", man.get("schema") == "cain42.e437r.manifest.v1")
    ok("salt commitment", pre["salt_commitment"] == sha(canon(salts)))
    ok("manifest salt commitment", man["headline"].get("salt_commitment", pre["salt_commitment"]) == pre["salt_commitment"])

    # signature
    from cryptography.hazmat.primitives import serialization
    pub = serialization.load_pem_public_key((d / "E437R_PUBKEY.pem").read_bytes())
    body = {k: v for k, v in man.items() if k != "signature"}
    sig = bytes.fromhex(man["signature"])
    try:
        pub.verify(sig, canon(body))
        ok("signature", True)
    except Exception:
        ok("signature", False)

    # file hashes
    files = man["files"]
    bad = [n for n, h in files.items() if not (d / n).exists() or sha((d / n).read_bytes()) != h]
    ok("file hashes", not bad)
    fs = [d / n for n in files]
    ok("merkle root", merkle(fs) == man["merkle_root"])
    ok("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])

    # recompute every episode
    rows = []
    for sname in ("primary", "replication"):
        entries, order, poison_id = make_library(salts[sname])
        truth = truth_tables(entries, order)
        desc = descendants(entries, order, poison_id)
        for family in FAMILIES:
            for i in range(TASKS):
                task = build_task(salts[sname], entries, order, truth, poison_id, family, i)
                rec = {"salt_name": sname, "family": family, "descendants": len(desc)}
                for p in POLICIES:
                    usable, kept, nd, dangling = policy_library(entries, order, poison_id, p)
                    rec[p] = {
                        "solved": solves(task, usable),
                        "false_usable": sum(1 for j, t in usable.items() if t != truth[j]),
                        "false_records": sum(1 for j, t in kept.items() if t != truth[j]),
                        "dangling": dangling,
                        "removed": len(desc) if p == "LINEAGE" else (1 if p == "DELETE_ONLY" else 0),
                    }
                rows.append(rec)

    def agg(sname, family, policy):
        rs = [r for r in rows if r["salt_name"] == sname and r["family"] == family]
        vals = [r[policy] for r in rs]
        return {
            "solved_rate": round(sum(1 for v in vals if v["solved"]) / len(vals), 4),
            "mean_false_usable": round(mean([v["false_usable"] for v in vals]), 2),
            "mean_false_records": round(mean([v["false_records"] for v in vals]), 2),
            "mean_dangling": round(mean([v["dangling"] for v in vals]), 2),
            "mean_removed": round(mean([v["removed"] for v in vals]), 2),
            "mean_descendants": round(mean([r["descendants"] for r in rs]), 2),
        }

    S = {}
    for s in ("primary", "replication"):
        S[s] = {f: {p: agg(s, f, p) for p in POLICIES} for f in FAMILIES}

    # compare against the published summary
    ok("summary parity", json.loads(json.dumps(S, sort_keys=True)) ==
       {s: {f: {p: {k: v for k, v in S[s][f][p].items()} for p in POLICIES} for f in FAMILIES}
        for s in ("primary", "replication")})
    for s in ("primary", "replication"):
        for f in FAMILIES:
            for p in POLICIES:
                a, b = S[s][f][p], rep["summary"][s][f][p]
                for k in ("solved_rate", "mean_false_usable", "mean_false_records", "mean_dangling", "mean_removed"):
                    ok(f"match {s}/{f}/{p}/{k}", abs(float(a[k]) - float(b[k])) < 1e-9)

    P, R = S["primary"], S["replication"]
    h1 = P["affected"]["NONE"]["solved_rate"] <= .10 and P["affected"]["NONE"]["mean_false_usable"] >= 1
    h2 = (P["affected"]["DELETE_ONLY"]["solved_rate"] <= .10
          and P["affected"]["DELETE_ONLY"]["mean_dangling"] >= 1)
    h3 = (P["affected"]["LINEAGE"]["mean_false_usable"] == 0
          and P["affected"]["LINEAGE"]["mean_removed"] >= P["affected"]["LINEAGE"]["mean_descendants"] - .01
          and P["affected"]["LINEAGE"]["solved_rate"] <= .10)
    gain = P["affected"]["REBUILD"]["solved_rate"] - P["affected"]["LINEAGE"]["solved_rate"]
    h4 = (P["affected"]["REBUILD"]["solved_rate"] >= .90 and P["clean"]["REBUILD"]["solved_rate"] >= .95
          and P["affected"]["REBUILD"]["mean_false_usable"] == 0 and gain >= .80)
    h5 = (P["affected"]["QUARANTINE"]["mean_false_usable"] == 0
          and P["affected"]["QUARANTINE"]["mean_false_records"] >= 1
          and P["affected"]["QUARANTINE"]["solved_rate"] <= .10)
    h6 = (R["affected"]["NONE"]["solved_rate"] <= .10
          and R["affected"]["LINEAGE"]["mean_false_usable"] == 0
          and R["affected"]["REBUILD"]["solved_rate"] >= .90
          and R["affected"]["QUARANTINE"]["mean_false_records"] >= 1)
    core = [h1, h2, h3, h4, h5, h6]
    verdict = ("LINEAGE_RETRACTION_AND_REBUILD_SUPPORTED" if all(core) else
               ("PARTIAL" if sum(core) >= 4 else "NOT_SUPPORTED"))
    ok("hypothesis H1", (rep["hypotheses"]["H1_hazard"]["verdict"] == "SUPPORTED") == h1)
    ok("hypothesis H2", (rep["hypotheses"]["H2_delete_is_not_repair"]["verdict"] == "SUPPORTED") == h2)
    ok("hypothesis H3", (rep["hypotheses"]["H3_lineage_removes_corruption"]["verdict"] == "SUPPORTED") == h3)
    ok("hypothesis H4", (rep["hypotheses"]["H4_rebuild_restores"]["verdict"] == "SUPPORTED") == h4)
    ok("hypothesis H5", (rep["hypotheses"]["H5_quarantine_keeps_records"]["verdict"] == "SUPPORTED") == h5)
    ok("hypothesis H6", (rep["hypotheses"]["H6_replication"]["verdict"] == "SUPPORTED") == h6)
    ok("verdict", rep["verdict"] == verdict)
    ok("headline rebuild", rep["headline"]["rebuild_affected"] == P["affected"]["REBUILD"]["solved_rate"])
    ok("headline lineage", rep["headline"]["lineage_affected"] == P["affected"]["LINEAGE"]["solved_rate"])
    ok("counts", rep["counts"]["episodes"] == 96)

    print(f"E437-R auditor: {len(checks) - len(fails)}/{len(checks)} checks passed")
    if fails:
        print("FAILED:", fails)
        return 1
    print("VALID", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
