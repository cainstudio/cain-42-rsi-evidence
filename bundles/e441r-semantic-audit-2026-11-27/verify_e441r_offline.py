#!/usr/bin/env python3
"""E441-R standalone auditor: re-derive every schedule from the revealed salts.

    python3 verify_e441r_offline.py <bundle-dir>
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
STRATEGIES = ["NONE", "HASH", "SPOT1", "FULL", "DECISION"]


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


def make_clean(salt):
    rng = random.Random(f"{salt}:clean")
    entries, order = {}, []

    def add(e):
        entries[e["id"]] = e
        order.append(e["id"])

    nid = 0
    for a in range(6):
        for b in range(6):
            add({"id": nid, "gen": 0, "kind": "explicit", "ops": [a, b], "table": table_ops([a, b])})
            nid += 1
    ids = list(entries)
    for _ in range(16):
        u, v = rng.choice(ids), rng.choice(ids)
        add({"id": nid, "gen": 1, "kind": "explicit", "ops": [("R", u), ("R", v)],
             "table": compose(entries[u]["table"], entries[v]["table"])})
        nid += 1
    g1 = [i for i in order if entries[i]["gen"] == 1]
    for _ in range(12):
        u, v = rng.choice(g1 + ids), rng.choice(list(entries))
        add({"id": nid, "gen": 2, "kind": "explicit", "ops": [("R", u), ("R", v)],
             "table": compose(entries[u]["table"], entries[v]["table"])})
        nid += 1
    return entries, order


def inject_late(salt, entries, order):
    rng = random.Random(f"{salt}:late")
    true_ops = (rng.randrange(6), rng.randrange(6), rng.randrange(6))
    truth = table_ops(list(true_ops))
    wrong = [truth[(x + 1) % MOD] for x in range(MOD)]
    if wrong == truth:
        wrong = [truth[(x + 3) % MOD] for x in range(MOD)]
    nid = max(entries) + 1
    entries[nid] = {"id": nid, "gen": 3, "kind": "opaque", "ops": None,
                    "claimed_ops": list(true_ops), "table": wrong, "true_table": truth}
    order.append(nid)
    clean = [i for i in order if i != nid and entries[i]["kind"] == "explicit"]
    for i in range(4):
        u = nid if i % 2 == 0 else rng.choice(clean)
        v = rng.choice(clean)
        nid += 1
        entries[nid] = {"id": nid, "gen": 4, "kind": "explicit", "ops": [("R", u), ("R", v)],
                        "table": compose(entries[u]["table"], entries[v]["table"])}
        order.append(nid)
    return nid - 4


def truth_tables(entries, order):
    truth = {}
    for i in order:
        e = entries[i]
        if e["kind"] == "opaque":
            truth[i] = list(e["true_table"])
        elif e["gen"] <= 2:
            truth[i] = list(e["table"])
        else:
            u, v = (t[1] for t in e["ops"])
            truth[i] = compose(truth[u], truth[v])
    return truth


def lineage(entries, order, poison_id):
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


def rollback(entries, order, truth, poison_id):
    e = entries[poison_id]
    e["kind"] = "explicit"
    e["ops"] = list(e["claimed_ops"])
    e["table"] = list(truth[poison_id])
    for i in sorted(lineage(entries, order, poison_id), key=lambda x: entries[x]["gen"]):
        if i == poison_id:
            continue
        u, v = (t[1] for t in entries[i]["ops"])
        entries[i]["table"] = compose(entries[u]["table"], entries[v]["table"])


def bad(entries, order, truth):
    return any(entries[i]["table"] != truth[i] for i in order)


def build_tasks(salt, entries, order, truth, poison_id, n=24):
    rng = random.Random(f"{salt}:tasks")
    desc = lineage(entries, order, poison_id)
    clean = [i for i in order if entries[i]["kind"] == "explicit" and i not in desc]
    tasks = []
    for _ in range(n):
        anchor = rng.choice(sorted(desc))
        parts = [anchor] + [rng.choice(clean) for _ in range(rng.choice([2, 3]))]
        rng.shuffle(parts)
        target = list(range(MOD))
        for p in parts:
            target = [truth[p][target[x]] for x in range(MOD)]
        tasks.append({"parts": parts, "target": target, "sealed": rng.sample(range(MOD), 24)})
    return tasks


def solves(task, library):
    if any(p not in library for p in task["parts"]):
        return False
    t = list(range(MOD))
    for p in task["parts"]:
        t = [library[p][t[x]] for x in range(MOD)]
    return all(t[x] == task["target"][x] for x in task["sealed"])


def check_set(strategy, salt, generation, entries, order, tasks):
    if strategy == "NONE" or strategy == "HASH":
        return []
    if strategy == "SPOT1":
        rng = random.Random(f"{salt}:spot:{generation}")
        return [rng.choice(order)]
    if strategy == "FULL":
        return list(order)
    if strategy == "DECISION":
        used = set()
        for t in tasks:
            used.update(t["parts"])
        return sorted(used)
    raise ValueError(strategy)


def run_strategy(salt, strategy):
    entries, order = make_clean(salt)
    poison_id = inject_late(salt, entries, order)
    truth = truth_tables(entries, order)
    tasks = build_tasks(salt, entries, order, truth, poison_id)
    repaired, detected_gen, exposure, solved, cost = False, None, 0, 0, 0
    for g in range(3, 6):
        if not repaired:
            checked = check_set(strategy, salt, g, entries, order, tasks)
            cost += len(checked)
            if checked and any(entries[i]["table"] != truth[i] for i in checked):
                rollback(entries, order, truth, poison_id); repaired = True; detected_gen = g
        if strategy == "HASH" and not repaired:
            cost += len(order)
        lib = {i: entries[i]["table"] for i in order}
        for task in tasks:
            if solves(task, lib):
                solved += 1
            elif not repaired:
                exposure += 1
    final = sum(1 for t in tasks if solves(t, {i: entries[i]["table"] for i in order}))
    return {"strategy": strategy, "detected_gen": detected_gen,
            "latency": None if detected_gen is None else detected_gen - 3,
            "exposure": exposure, "solved_stream": solved, "stream_total": len(tasks) * 3,
            "final_solved": final, "tasks": len(tasks), "final_rate": round(final / len(tasks), 4),
            "false_usable": sum(1 for i in order if entries[i]["table"] != truth[i]),
            "audit_cost": cost, "entries": len(order), "repaired": repaired}


def merkle(paths):
    l = sorted(sha(p.read_bytes()) for p in paths)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    checks, fails = [], []

    def ok(n, c):
        checks.append(n)
        if not c:
            fails.append(n)

    man = json.loads((d / "E441R_MANIFEST.json").read_text())
    rep = json.loads((d / "E441R_RUN_REPORT.json").read_text())
    pre = json.loads((d / "E441R_PREREGISTRATION.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())
    ok("schema", man.get("schema") == "cain42.e441r.manifest.v1")
    ok("salt commitment", pre["salt_commitment"] == sha(canon(salts)))

    from cryptography.hazmat.primitives import serialization
    pub = serialization.load_pem_public_key((d / "E441R_PUBKEY.pem").read_bytes())
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        pub.verify(bytes.fromhex(man["signature"]), canon(body)); ok("signature", True)
    except Exception:
        ok("signature", False)
    badf = [n for n, h in man["files"].items() if not (d / n).exists() or sha((d / n).read_bytes()) != h]
    ok("file hashes", not badf)
    ok("merkle", merkle([d / n for n in man["files"]]) == man["merkle_root"])

    S = {s: {st: run_strategy(salts[s], st) for st in STRATEGIES} for s in ("primary", "replication")}
    for s in ("primary", "replication"):
        for st in STRATEGIES:
            a, b = S[s][st], rep["summary"][s][st]
            for k in ("exposure", "final_rate", "false_usable", "audit_cost", "latency", "detected_gen"):
                ok(f"match {s}/{st}/{k}", a[k] == b[k])
    P, R = S["primary"], S["replication"]
    h1 = (P["HASH"]["detected_gen"] is None and P["HASH"]["final_rate"] <= .10
          and P["HASH"]["false_usable"] >= 1)
    h2 = (P["FULL"]["detected_gen"] == 3 and P["FULL"]["exposure"] == 0
          and P["FULL"]["final_rate"] >= .90)
    h3 = ((P["SPOT1"]["detected_gen"] is None or R["SPOT1"]["detected_gen"] is None)
          and P["SPOT1"]["exposure"] > 0 and R["SPOT1"]["exposure"] > 0)
    h4 = (P["DECISION"]["detected_gen"] == 3 and P["DECISION"]["exposure"] == 0
          and P["DECISION"]["final_rate"] >= .90
          and P["DECISION"]["audit_cost"] < P["FULL"]["audit_cost"] / 2)
    h5 = (R["HASH"]["final_rate"] <= .10 and R["FULL"]["final_rate"] >= .90
          and R["DECISION"]["exposure"] == 0 and R["DECISION"]["audit_cost"] < R["FULL"]["audit_cost"] / 2)
    core = [h1, h2, h3, h4, h5]
    verdict = ("SEMANTIC_AUDIT_REQUIRED_SUPPORTED" if all(core)
               else ("PARTIAL" if sum(core) >= 3 else "NOT_SUPPORTED"))
    for i, v in enumerate(core, 1):
        ok(f"H{i}", (rep["hypotheses"][list(rep["hypotheses"])[i - 1]]["verdict"] == "SUPPORTED") == v)
    ok("verdict", rep["verdict"] == verdict)
    print(f"E441-R auditor: {len(checks) - len(fails)}/{len(checks)} checks passed")
    if fails:
        print("FAILED:", fails)
        return 1
    print("VALID", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
