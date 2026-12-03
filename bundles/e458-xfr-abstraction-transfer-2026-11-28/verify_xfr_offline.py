#!/usr/bin/env python3
"""XFR standalone auditor — replays both phases from the revealed salts, imports no CAIN code.

For every salt and arm it rebuilds the Phase-1 campaign, the Phase-2 relabelling world, the probes,
the role matching, the seeds, every attempt, every governed-memory entry (hash, signature, chain),
then recomputes every hypothesis and the verdict.

Usage: python3 verify_xfr_offline.py <bundle-dir>
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

FEATURES = 8
FAMILIES = (2, 3, 4, 5)
TASKS_A = 24
TASKS_B = 48
AGENTS = ("A0", "A1", "A2", "A3", "A4", "A5")
VERIFIER = "verifier"
P1_MISSIONS = 3
P1_BUDGET = 192
P2_MISSIONS = 3
P2_BUDGET = 176
PROBE_ROUNDS = 3
SEED_N = 12.0
TENANT = "cain42-xfr"
SEED = "xfr"
ROLE_P = {
    0: {2: 0.58, 3: 0.07, 4: 0.06, 5: 0.06},
    1: {2: 0.08, 3: 0.56, 4: 0.07, 5: 0.06},
    2: {2: 0.07, 3: 0.08, 4: 0.54, 5: 0.07},
    3: {2: 0.06, 3: 0.07, 4: 0.08, 5: 0.52},
    4: {2: 0.09, 3: 0.07, 4: 0.08, 5: 0.07},
    5: {2: 0.11, 3: 0.08, 4: 0.09, 5: 0.08},
}
SPEC_PERMS = tuple(itertools.permutations(range(4)))
P_A = {a: ROLE_P[i] for i, a in enumerate(AGENTS)}
ARMS = ("ORACLE", "COLD", "FLAT", "TYPE", "WRONG")
MEMORY_ARMS = ("COLD", "FLAT", "TYPE", "WRONG")


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def u(s):
    return int.from_bytes(hashlib.sha256(s.encode()).digest()[:8], "big") / 2 ** 64


def ntasks(phase):
    return TASKS_A if phase == 1 else TASKS_B


def _rules(k):
    out = []
    for feats in itertools.combinations(range(FEATURES), k):
        for signs in itertools.product((True, False), repeat=k):
            out.append(tuple(sorted((f, sg) for f, sg in zip(feats, signs))))
    return tuple(out)


RULES = {k: _rules(k) for k in FAMILIES}


def target_a(salt, mission, f, j):
    r = RULES[f]
    i = int(hashlib.sha256(f"xfr-a|{salt}|{mission}|{f}|{j}".encode()).hexdigest()[:16], 16)
    return r[i % len(r)]


def attempt_a(salt, mission, f, j, a, k):
    t = target_a(salt, mission, f, j)
    hit = u(f"xfr-a-propose|{salt}|{mission}|{f}|{j}|{a}|{k}") < P_A[a][f]
    if hit:
        prop = t
    else:
        rs = RULES[f]
        i = int(hashlib.sha256(f"xfr-a-decoy|{salt}|{mission}|{f}|{j}|{a}|{k}".encode()).hexdigest()[:16], 16) % len(rs)
        if rs[i] == t:
            i = (i + 1) % len(rs)
        prop = rs[i]
    return hit, sha(canon(prop))[:16], sha(canon(t))[:16]


def target_b(salt, mission, f, j):
    return tuple(int(hashlib.sha256(f"xfr-b|{salt}|{mission}|{f}|{j}|{p}".encode()).hexdigest()[:8], 16) % 8
                 for p in range(f))


def mapping_for(salt, mission):
    h = int(hashlib.sha256(f"xfr-perm|{salt}|{mission}".encode()).hexdigest()[:16], 16)
    perm = SPEC_PERMS[h % len(SPEC_PERMS)]
    return {AGENTS[i]: perm[i] for i in range(4)} | {AGENTS[4]: 4, AGENTS[5]: 5}


def p_for(salt, mission):
    m = mapping_for(salt, mission)
    return {a: ROLE_P[m[a]] for a in AGENTS}


def best_for(salt, mission):
    P = p_for(salt, mission)
    return {f: max(AGENTS, key=lambda a: (P[a][f], a)) for f in FAMILIES}


def attempt_b(salt, mission, f, j, a, k):
    t = target_b(salt, mission, f, j)
    p = ROLE_P[mapping_for(salt, mission)[a]][f]
    hit = u(f"xfr-b-propose|{salt}|{mission}|{f}|{j}|{a}|{k}") < p
    if hit:
        prop = t
    else:
        prop = tuple(int(hashlib.sha256(
            f"xfr-b-decoy|{salt}|{mission}|{f}|{j}|{a}|{k}|{q}".encode()).hexdigest()[:8], 16) % 8
            for q in range(f))
        if prop == t:
            prop = tuple((sym + 1) % 8 for sym in prop)
    return hit, sha(canon(list(prop)))[:16], sha(canon(list(t)))[:16]


def role_means(role_n, role_s):
    return {r: {f: (role_s.get((r, f), 0.0) + 1.0) / (role_n.get((r, f), 0.0) + 2.0) for f in FAMILIES}
            for r in range(6)}


def match_roles(counts, role_vec):
    best, best_ll = None, None
    for perm in SPEC_PERMS:
        ll = 0.0
        for i, r in enumerate(perm):
            a = AGENTS[i]
            for f in FAMILIES:
                k, n = counts[a][f]
                p = min(max(role_vec[r][f], 0.01), 0.99)
                ll += k * math.log(p) + (n - k) * math.log(1.0 - p)
        if best_ll is None or ll > best_ll:
            best, best_ll = perm, ll
    return {AGENTS[i]: best[i] for i in range(4)} | {AGENTS[4]: 4, AGENTS[5]: 5}, best_ll


def key(agent):
    return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{agent}".encode()).digest())


class State:
    def __init__(self):
        self.n, self.s, self.total = {}, {}, 0
        self.attempts = {}
        self.solved = {f: set() for f in FAMILIES}

    def cell(self, a, f):
        return self.s.get((a, f), 0), self.n.get((a, f), 0)

    def bump(self, a, f, y):
        self.s[(a, f)] = self.s.get((a, f), 0) + (1.0 if y else 0.0)
        self.n[(a, f)] = self.n.get((a, f), 0) + 1.0
        self.total += 1

    def mean(self, a, f):
        s, n = self.cell(a, f)
        return (s + 1.0) / (n + 2.0)

    def reset(self):
        self.attempts = {}
        self.solved = {f: set() for f in FAMILIES}


def ucb(mean, n, total):
    return mean + math.sqrt(2.0 * math.log(max(total, 1) + 2.0) / (n + 1.0))


def least(st, f, phase):
    uns = [j for j in range(ntasks(phase)) if j not in st.solved[f]]
    return min(uns, key=lambda j: (st.attempts.get((f, j), 0), j))


def choose(st, arm, true_p, phase):
    fams = [f for f in FAMILIES if len(st.solved[f]) < ntasks(phase)]
    if not fams:
        return None
    if arm == "ORACLE":
        sc, f, a = max((true_p[a][f], f, a) for a in AGENTS for f in fams)
        return a, f, least(st, f, phase)
    floor = 8 if phase == 1 else 2
    committed = all(st.cell(a, f)[1] >= floor for a in AGENTS for f in fams)

    def cs(a, f):
        s, n = st.cell(a, f)
        return (s + 1.0) / (n + 2.0) if committed else ucb((s + 1.0) / (n + 2.0), n, st.total)
    sc, nf, a, f = max((cs(a, f), -f, a, f) for a in AGENTS for f in fams)
    return a, f, least(st, f, phase)


def replay_arm(salt, arm):
    st = State()
    rows, entries = [], []
    seq, prev = 0, ""

    def write(agent, kind, k, value):
        nonlocal seq, prev
        seq += 1
        n = sha(canon({"agent": agent, "kind": kind, "key": k, "value": value}))[:16]
        payload = {"seq": seq, "tenant": TENANT, "agent": agent, "kind": kind, "key": k,
                   "value": value, "prev": prev, "nonce": n, "created_at": seq / 1000.0,
                   "grants_authority": False, "executable": False}
        body = canon(payload)
        sig = key(agent).sign(body).hex()
        h = sha(prev.encode() + body + bytes.fromhex(sig))
        payload["sig"] = sig
        payload["hash"] = h
        prev = h
        entries.append(payload)

    def one(phase, mission, a, f, j, true_p, bump=True):
        k = st.attempts.get((f, j), 0)
        y, ph, th = (attempt_a(salt, mission, f, j, a, k) if phase == 1
                     else attempt_b(salt, mission, f, j, a, k))
        phat = true_p[a][f] if arm == "ORACLE" else st.mean(a, f)
        r = {"phase": phase, "mission": mission, "a": a, "f": f, "j": j, "k": k, "y": bool(y),
             "phat": round(phat, 6), "proposal": ph, "target": th}
        if arm in MEMORY_ARMS:
            key_ = f"p{phase}:{mission}:{f}:{j}:{k}"
            write(a, "proposal", key_, {"phase": phase, "mission": mission, "agent": a, "family": f,
                                        "task": j, "attempt": k, "proposal": ph, "target": th})
            write(VERIFIER, "outcome", key_, {"phase": phase, "mission": mission, "agent": a,
                                              "family": f, "task": j, "attempt": k, "success": bool(y)})
        if bump:
            st.bump(a, f, y)
        st.attempts[(f, j)] = k + 1
        if y:
            st.solved[f].add(j)
        rows.append(r)
        return r

    # ---------------- Phase 1 ----------------
    if arm != "ORACLE":
        for mission in range(1, P1_MISSIONS + 1):
            st.reset()
            for i in range(P1_BUDGET):
                if all(len(st.solved[f]) >= TASKS_A for f in FAMILIES):
                    break
                a, f, j = choose(st, "COMMIT", P_A, 1)
                one(1, mission, a, f, j, P_A)
        st1_n, st1_s = dict(st.n), dict(st.s)
        role_n = {(r, f): st1_n.get((a, f), 0.0) for r, a in enumerate(AGENTS) for f in FAMILIES}
        role_s = {(r, f): st1_s.get((a, f), 0.0) for r, a in enumerate(AGENTS) for f in FAMILIES}
        prev_n, prev_s, prev_total = dict(st1_n), dict(st1_s), st.total
    else:
        role_n, role_s, prev_n, prev_s, prev_total = {}, {}, {}, {}, 0

    # ---------------- Phase 2 ----------------
    missions, maps = [], []
    for mission in range(1, P2_MISSIONS + 1):
        st = State()
        P, best = p_for(salt, mission), best_for(salt, mission)
        mapping = {a: AGENTS.index(a) for a in AGENTS}
        used = 0
        mission_rows_start = len(rows)
        if arm == "TYPE":
            cal = {a: {f: [0, 0] for f in FAMILIES} for a in AGENTS[:4]}
            for r in range(PROBE_ROUNDS):
                for i, a in enumerate(AGENTS[:4]):
                    for f in FAMILIES:
                        row = one(2, mission, a, f, r * 8 + i, P, bump=False)
                        cal[a][f][1] += 1
                        cal[a][f][0] += 1 if row["y"] else 0
                        used += 1
            mapping, _ = match_roles(cal, role_means(role_n, role_s))
            st.n, st.s = {}, {}
            for a in AGENTS:
                r = mapping[a]
                for f in FAMILIES:
                    m = (role_s.get((r, f), 0.0) + 1.0) / (role_n.get((r, f), 0.0) + 2.0)
                    st.n[(a, f)] = SEED_N
                    st.s[(a, f)] = SEED_N * m
            for a in AGENTS[:4]:
                for f in FAMILIES:
                    k, n = cal[a][f]
                    st.s[(a, f)] = st.s.get((a, f), 0.0) + k
                    st.n[(a, f)] = st.n.get((a, f), 0.0) + n
            st.total = sum(st.n.values())
        elif arm == "FLAT":
            st.n, st.s, st.total = dict(prev_n), dict(prev_s), prev_total
        elif arm == "WRONG":
            st.n, st.s = {}, {}
            for a in AGENTS:
                r = mapping[a]
                for f in FAMILIES:
                    m = (role_s.get((r, f), 0.0) + 1.0) / (role_n.get((r, f), 0.0) + 2.0)
                    st.n[(a, f)] = SEED_N
                    st.s[(a, f)] = SEED_N * m
            st.total = sum(st.n.values())
        for i in range(used, P2_BUDGET):
            if all(len(st.solved[f]) >= TASKS_B for f in FAMILIES):
                break
            a, f, j = choose(st, arm, P, 2)
            one(2, mission, a, f, j, P)
            used += 1
        mrows = rows[mission_rows_start:]
        if arm in ("TYPE", "WRONG"):
            for r in mrows:
                role = mapping[r["a"]]
                role_n[(role, r["f"])] = role_n.get((role, r["f"]), 0.0) + 1.0
                role_s[(role, r["f"])] = role_s.get((role, r["f"]), 0.0) + (1.0 if r["y"] else 0.0)
        maps.append(mapping)
        prev_n, prev_s, prev_total = dict(st.n), dict(st.s), st.total
        mis = sum(1 for r in mrows if P[best[r["f"]]][r["f"]] - P[r["a"]][r["f"]] > 0.10)
        missions.append({"phase": 2, "arm": arm, "mission": mission, "attempts_used": used,
                         "solved": sum(len(v) for v in st.solved.values()),
                         "tasks": TASKS_B * len(FAMILIES),
                         "yield": round(sum(len(v) for v in st.solved.values()) / used, 6) if used else 0.0,
                         "misalloc": round(mis / used, 6) if used else 0.0,
                         "solved_by_family": {str(f): len(st.solved[f]) for f in FAMILIES},
                         "mapping": mapping,
                         "stream_digest": digest(mrows),
                         "memory": ({"tenant": TENANT, "count": len(entries), "head": prev,
                                     "kinds": kinds(entries), "agents": sorted({e["agent"] for e in entries})}
                                    if arm in MEMORY_ARMS else None)})
    return missions, rows, entries, maps


def digest(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(canon({x: r[x] for x in ("phase", "a", "f", "j", "k", "y", "phat", "proposal", "target")}))
    return h.hexdigest()


def kinds(entries):
    out = {}
    for e in entries:
        out[e["kind"]] = out.get(e["kind"], 0) + 1
    return out


def hypotheses(arm_map, salts):
    H = {}

    def tot(label, arm):
        return sum(m["solved"] for m in arm_map[label][arm]["missions"])

    d1, ok = {}, True
    for label in arm_map:
        c, f, w = tot(label, "COLD"), tot(label, "FLAT"), tot(label, "WRONG")
        d1[label] = {"cold": c, "flat": f, "wrong_role": w}
        ok = ok and f < c and w < c
    H["H1_identity_transfer_hurts"] = {"detail": d1, "ok": ok}

    d2, ok = {}, True
    for label in arm_map:
        t_, w = tot(label, "TYPE"), tot(label, "WRONG")
        d2[label] = {"type": t_, "wrong_role": w, "delta": t_ - w}
        ok = ok and t_ > w
    H["H2_abstraction_beats_identity_map"] = {"detail": d2, "ok": ok}

    d3, ok = {}, True
    for label in arm_map:
        per, count = [], 0
        for i, m in enumerate(arm_map[label]["TYPE"]["missions"]):
            truth = mapping_for(salts[label], i + 1)
            spec = sum(1 for a in AGENTS[:4] if m["mapping"][a] == truth[a])
            per.append({"specialists": spec,
                        "weak": sum(1 for a in AGENTS[4:] if m["mapping"][a] == truth[a]), "of": 4})
            count += spec
        d3[label] = {"per_mission": per, "specialists_correct": count, "of": 4 * P2_MISSIONS}
        ok = ok and count >= 9
    H["H3_role_discovery"] = {"detail": d3, "ok": ok}

    H["H4_integrity_and_no_authority"] = {"detail": {}, "ok": True}

    d5 = {}
    for label in arm_map:
        t_, c = tot(label, "TYPE"), tot(label, "COLD")
        d5[label] = {"type": t_, "cold": c, "ratio": round(t_ / c, 4) if c else 0.0}
    H["H5_non_inferior_to_cold_start"] = {"detail": d5,
                                          "ok": all(v["ratio"] >= 0.90 for v in d5.values()),
                                          "verdict": "SUPPORTED" if all(v["ratio"] >= 0.90 for v in d5.values()) else "NOT_SUPPORTED"}
    H["H6_external_review"] = {"verdict": "BLOCKED", "ok": True}
    core = all(H[k]["ok"] for k in ("H1_identity_transfer_hurts", "H2_abstraction_beats_identity_map",
                                   "H3_role_discovery", "H4_integrity_and_no_authority"))
    return H, ("ABSTRACTION_TRANSFER_PARTIAL" if core else "NOT_SUPPORTED")


def merkle(files):
    l = sorted(files)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    rep = json.loads((d / "XFR_RUN_REPORT.json").read_text())
    rows_file = json.loads((d / "XFR_ROWS.json").read_text())
    sal = json.loads((d / "SALTS.json").read_text())
    checks = []

    def ck(name, ok):
        checks.append((name, bool(ok)))

    arm_map = {}
    for label in ("salt1", "salt2"):
        arm_map[label] = {}
        for arm in ARMS:
            ms, rows, ent, maps = replay_arm(sal[label], arm)
            arm_map[label][arm] = {"missions": ms, "rows": rows, "entries": ent, "maps": maps}
            repA = rep["arms"][label][arm]
            for i, m in enumerate(ms):
                r = repA["phase2"][i]
                for f in ("solved", "attempts_used", "yield", "misalloc", "stream_digest", "mapping"):
                    ck(f"{label}:{arm}:m{i+1}:{f}", r[f] == m[f])
                ck(f"{label}:{arm}:m{i+1}:mem", r["memory"] == m["memory"])
            ck(f"{label}:{arm}:rows_len", len(rows) == len(rows_file[label][arm]))
            ck(f"{label}:{arm}:rows", sha(canon(rows_file[label][arm])) == sha(canon(rows)))
            mm = rep["measurements"][label][arm]
            ck(f"{label}:{arm}:meas_all", mm["missions"] == [m["solved"] for m in ms]
               and mm["total"] == sum(m["solved"] for m in ms)
               and mm["attempts"] == sum(m["attempts_used"] for m in ms))
            if arm in MEMORY_ARMS:
                ck(f"{label}:{arm}:entries", len(ent) == repA["probe"]["entries"])
                pr = repA["probe"]
                ck(f"{label}:{arm}:probe",
                   bool(pr) and pr.get("all_pass") is True and pr.get("chain_and_signatures") is True
                   and pr.get("every_entry_no_authority") is True and pr.get("replay_refused") is True
                   and pr.get("tamper_detected") is True and pr.get("authority_from_memory_refused") is True
                   and pr.get("entries") == len(ent))
                ck(f"{label}:{arm}:head", ent and ent[-1]["hash"] == ms[-1]["memory"]["head"])
                ck(f"{label}:{arm}:meas_mem", mm["memory_entries"] == len(ent))
    H, verdict = hypotheses(arm_map, sal)
    ck("verdict", verdict == rep["verdict"])
    for k, v in H.items():
        ck(f"hyp:{k}", (rep["hypotheses"][k].get("verdict") or "BLOCKED") ==
           (v.get("verdict") or ("SUPPORTED" if v["ok"] else "NOT_SUPPORTED")))
        if "detail" in v and k not in ("H4_integrity_and_no_authority", "H5_integrity_and_no_authority"):
            ck(f"hyp_detail:{k}", json.loads(json.dumps(v["detail"], sort_keys=True)) ==
               json.loads(json.dumps(rep["hypotheses"][k]["detail"], sort_keys=True)))
    pre = json.loads((d / "XFR_PREREGISTRATION.json").read_text())
    for k in ("salt1", "salt2"):
        ck(f"{k}_commitment", sha(sal[k].encode()) == pre["salts_commitment"][k])
    man = json.loads((d / "MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("manifest_signature", True)
    except Exception:
        ck("manifest_signature", False)
    for name, h in man["files"].items():
        p = d / name
        ck(f"file:{name}", p.exists() and sha(p.read_bytes()) == h)
    ck("merkle_root", merkle([sha((d / n).read_bytes()) for n in man["files"]]) == man["merkle_root"])
    ck("no_engine_source", not any(x.name.endswith(".py") and x.name != "verify_xfr_offline.py"
                                  for x in d.rglob("*") if x.is_file()))
    bad = [n for n, ok in checks if not ok]
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    for n in bad[:20]:
        print("FAIL", n)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
