#!/usr/bin/env python3
"""ALN standalone auditor — replays both phases from the revealed salts, imports no CAIN code.

Phase 1 learns the role map on exact-DNF targets. Phase 2 changes the representation and relabels
both the agents (pi) and the meaning of the displayed families (sigma). The auditor rebuilds the
adaptive probe, the 576-pair alignment search, the composition, the seeds, every attempt, every
governed-memory entry and every hypothesis.

Usage: python3 verify_aln_offline.py <bundle-dir>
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
PROBE_ROUNDS_MAX = 3
PROBE_MARGIN = 1.2
SEED_N = 12.0
TENANT = "cain42-aln"
SEED = "aln"
ROLE_P = {
    0: {2: 0.58, 3: 0.07, 4: 0.06, 5: 0.06},
    1: {2: 0.08, 3: 0.56, 4: 0.07, 5: 0.06},
    2: {2: 0.07, 3: 0.08, 4: 0.54, 5: 0.07},
    3: {2: 0.06, 3: 0.07, 4: 0.08, 5: 0.52},
    4: {2: 0.09, 3: 0.07, 4: 0.08, 5: 0.07},
    5: {2: 0.11, 3: 0.08, 4: 0.09, 5: 0.08},
}
SPEC_PERMS = tuple(itertools.permutations(range(4)))
PAIRS = tuple((p, q) for p in SPEC_PERMS for q in SPEC_PERMS)
P_A = {a: ROLE_P[i] for i, a in enumerate(AGENTS)}
ARMS = ("ORACLE", "COLD", "IDENTITY", "FIXED_AGENT", "ADAPT")
MEMORY_ARMS = ("COLD", "IDENTITY", "FIXED_AGENT", "ADAPT")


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
    i = int(hashlib.sha256(f"aln-a|{salt}|{mission}|{f}|{j}".encode()).hexdigest()[:16], 16)
    return r[i % len(r)]


def attempt_a(salt, mission, f, j, a, k):
    t = target_a(salt, mission, f, j)
    hit = u(f"aln-a-propose|{salt}|{mission}|{f}|{j}|{a}|{k}") < P_A[a][f]
    if hit:
        prop = t
    else:
        rs = RULES[f]
        i = int(hashlib.sha256(f"aln-a-decoy|{salt}|{mission}|{f}|{j}|{a}|{k}".encode()).hexdigest()[:16], 16) % len(rs)
        if rs[i] == t:
            i = (i + 1) % len(rs)
        prop = rs[i]
    return hit, sha(canon(prop))[:16], sha(canon(t))[:16]


def target_b(salt, mission, f, j):
    return tuple(int(hashlib.sha256(f"aln-b|{salt}|{mission}|{f}|{j}|{p}".encode()).hexdigest()[:8], 16) % 8
                 for p in range(f))


def structure(salt, mission):
    h1 = int(hashlib.sha256(f"aln-pi|{salt}|{mission}".encode()).hexdigest()[:16], 16)
    h2 = int(hashlib.sha256(f"aln-sigma|{salt}|{mission}".encode()).hexdigest()[:16], 16)
    pi = SPEC_PERMS[h1 % len(SPEC_PERMS)]
    sigma = SPEC_PERMS[h2 % len(SPEC_PERMS)]
    pi_map = {AGENTS[i]: pi[i] for i in range(4)} | {AGENTS[4]: 4, AGENTS[5]: 5}
    sg_map = {i: sigma[i] for i in range(4)}
    inv = {sigma[i]: i for i in range(4)}
    return pi_map, sg_map, inv


def p_for(salt, mission):
    pi_map, _sg, inv = structure(salt, mission)
    return {a: {f: ROLE_P[pi_map[a]][FAMILIES[inv[f - 2]]] for f in FAMILIES} for a in AGENTS}


def best_for(salt, mission):
    P = p_for(salt, mission)
    return {f: max(AGENTS, key=lambda a: (P[a][f], a)) for f in FAMILIES}


def attempt_b(salt, mission, f, j, a, k):
    t = target_b(salt, mission, f, j)
    pi_map, _sg, inv = structure(salt, mission)
    p = ROLE_P[pi_map[a]][FAMILIES[inv[f - 2]]]
    hit = u(f"aln-b-propose|{salt}|{mission}|{f}|{j}|{a}|{k}") < p
    if hit:
        prop = t
    else:
        prop = tuple(int(hashlib.sha256(
            f"aln-b-decoy|{salt}|{mission}|{f}|{j}|{a}|{k}|{q}".encode()).hexdigest()[:8], 16) % 8
            for q in range(f))
        if prop == t:
            prop = tuple((sym + 1) % 8 for sym in prop)
    return hit, sha(canon(list(prop)))[:16], sha(canon(list(t)))[:16]


def composition(pi, sigma):
    return tuple(sigma[pi[i]] for i in range(4))


def role_means(role_n, role_s):
    return {r: {f: (role_s.get((r, f), 0.0) + 1.0) / (role_n.get((r, f), 0.0) + 2.0) for f in FAMILIES}
            for r in range(6)}


def ll_of(counts, role_vec, pi, sigma):
    ll = 0.0
    for i, role in enumerate(pi):
        a = AGENTS[i]
        for f in FAMILIES:
            k, n = counts[a][f]
            p = min(max(role_vec[role][FAMILIES[sigma.index(f - 2)]], 0.01), 0.99)
            ll += k * math.log(p) + (n - k) * math.log(1.0 - p)
    return ll


def best_pair(counts, role_vec):
    comp = {}
    for pi, sg in PAIRS:
        key = composition(pi, sg)
        ll = ll_of(counts, role_vec, pi, sg)
        if key not in comp or ll > comp[key][0]:
            comp[key] = (ll, pi, sg)
    ranked = sorted(comp.values(), key=lambda x: -x[0])
    return ranked[0], ranked[0][0] - ranked[1][0]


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

    # Phase 1
    if arm != "ORACLE":
        for mission in range(1, P1_MISSIONS + 1):
            st.reset()
            for i in range(P1_BUDGET):
                if all(len(st.solved[f]) >= TASKS_A for f in FAMILIES):
                    break
                a, f, j = choose(st, "COMMIT", P_A, 1)
                one(1, mission, a, f, j, P_A)
        role_n = {(r, f): st.n.get((a, f), 0.0) for r, a in enumerate(AGENTS) for f in FAMILIES}
        role_s = {(r, f): st.s.get((a, f), 0.0) for r, a in enumerate(AGENTS) for f in FAMILIES}
    else:
        role_n, role_s = {}, {}

    missions, found = [], []
    for mission in range(1, P2_MISSIONS + 1):
        st = State()
        P, best = p_for(salt, mission), best_for(salt, mission)
        used = 0
        ident = None
        mstart = len(rows)
        if arm in ("ADAPT", "FIXED_AGENT"):
            counts = {a: {f: [0, 0] for f in FAMILIES} for a in AGENTS[:4]}
            rounds = 0
            while rounds < (3 if arm == "FIXED_AGENT" else PROBE_ROUNDS_MAX):
                rounds += 1
                for i, a in enumerate(AGENTS[:4]):
                    for f in FAMILIES:
                        row = one(2, mission, a, f, (rounds - 1) * 8 + i, P, bump=False)
                        counts[a][f][1] += 1
                        counts[a][f][0] += 1 if row["y"] else 0
                        used += 1
                if arm == "FIXED_AGENT":
                    continue
                (ll, pi_t, sg_t), margin = best_pair(counts, role_means(role_n, role_s))
                if margin >= PROBE_MARGIN:
                    break
            if arm == "FIXED_AGENT":
                ranked = sorted(((ll_of(counts, role_means(role_n, role_s), pi, (0, 1, 2, 3)), pi, (0, 1, 2, 3))
                                 for pi in SPEC_PERMS), key=lambda x: -x[0])
                (ll, pi_t, sg_t) = ranked[0]
                margin = ranked[0][0] - ranked[1][0]
            pi_map = {AGENTS[i]: pi_t[i] for i in range(4)} | {AGENTS[4]: 4, AGENTS[5]: 5}
            sg_map = {i: sg_t[i] for i in range(4)}
            ident = {"pi": pi_map, "sigma": [sg_map[i] for i in range(4)], "margin": round(margin, 4), "probes": used}
            inv = {sg_map[r]: r for r in range(4)}
            st.n, st.s = {}, {}
            for a in AGENTS:
                r = pi_map[a]
                for f in FAMILIES:
                    m = (role_s.get((r, FAMILIES[inv[f - 2]]), 0.0) + 1.0) / (
                        role_n.get((r, FAMILIES[inv[f - 2]]), 0.0) + 2.0)
                    st.n[(a, f)] = SEED_N
                    st.s[(a, f)] = SEED_N * m
            for a in AGENTS[:4]:
                for f in FAMILIES:
                    k, n = counts[a][f]
                    st.s[(a, f)] = st.s.get((a, f), 0.0) + k
                    st.n[(a, f)] = st.n.get((a, f), 0.0) + n
            st.total = sum(st.n.values())
        elif arm == "IDENTITY":
            pi_map = {a: AGENTS.index(a) for a in AGENTS}
            sg_map = {i: i for i in range(4)}
            ident = {"pi": pi_map, "sigma": [i for i in range(4)], "margin": None, "probes": 0}
            st.n, st.s = {}, {}
            for a in AGENTS:
                r = pi_map[a]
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
        mrows = rows[mstart:]
        if arm in ("ADAPT", "FIXED_AGENT", "IDENTITY"):
            inv = {ident["sigma"][r]: r for r in range(4)}
            for r in mrows:
                role = ident["pi"][r["a"]]
                rf = FAMILIES[inv[r["f"] - 2]]
                role_n[(role, rf)] = role_n.get((role, rf), 0.0) + 1.0
                role_s[(role, rf)] = role_s.get((role, rf), 0.0) + (1.0 if r["y"] else 0.0)
        found.append(ident)
        mis = sum(1 for r in mrows if P[best[r["f"]]][r["f"]] - P[r["a"]][r["f"]] > 0.10)
        missions.append({"phase": 2, "arm": arm, "mission": mission, "attempts_used": used,
                         "solved": sum(len(v) for v in st.solved.values()),
                         "tasks": TASKS_B * len(FAMILIES),
                         "yield": round(sum(len(v) for v in st.solved.values()) / used, 6) if used else 0.0,
                         "misalloc": round(mis / used, 6) if used else 0.0,
                         "solved_by_family": {str(f): len(st.solved[f]) for f in FAMILIES},
                         "alignment": ident, "stream_digest": digest(mrows),
                         "memory": ({"tenant": TENANT, "count": len(entries), "head": prev,
                                     "kinds": kinds(entries), "agents": sorted({e["agent"] for e in entries})}
                                    if arm in MEMORY_ARMS else None)})
    return missions, rows, entries, found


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


def exact(salt, mission, ident):
    if not ident:
        return False
    pi_t, sg_t, _inv = structure(salt, mission)
    return [ident["sigma"][ident["pi"][a]] for a in AGENTS[:4]] == [sg_t[pi_t[a]] for a in AGENTS[:4]]


def hypotheses(arm_map, salts):
    H = {}

    def tot(label, arm):
        return sum(m["solved"] for m in arm_map[label][arm]["missions"])

    d1, ok = {}, True
    for label in arm_map:
        t, c = tot(label, "ADAPT"), tot(label, "COLD")
        d1[label] = {"adapt": t, "cold": c, "delta": t - c}
        ok = ok and t > c
    H["H1_adaptive_beats_cold"] = {"detail": d1, "ok": ok}

    d2, ok = {}, True
    for label in arm_map:
        t, f = tot(label, "ADAPT"), tot(label, "FIXED_AGENT")
        d2[label] = {"adapt": t, "fixed_agent": f, "delta": t - f}
        ok = ok and t > f
    H["H2_two_sided_beats_agent_only"] = {"detail": d2, "ok": ok}

    d3, ok = {}, True
    for label in arm_map:
        i_, c = tot(label, "IDENTITY"), tot(label, "COLD")
        d3[label] = {"identity": i_, "cold": c}
        ok = ok and i_ < c
    H["H3_identity_transfer_hurts"] = {"detail": d3, "ok": ok}

    d4, ok = {}, True
    for label in arm_map:
        per = [exact(salts[label], i + 1, arm_map[label]["ADAPT"]["missions"][i]["alignment"])
               for i in range(P2_MISSIONS)]
        d4[label] = {"exact_per_mission": per, "exact": sum(per), "of": P2_MISSIONS}
        ok = ok and sum(per) >= 2
    H["H4_alignment_recovery"] = {"detail": d4, "ok": ok}

    d5, ok = {}, True
    for label in arm_map:
        t, o = tot(label, "ADAPT"), tot(label, "ORACLE")
        d5[label] = {"adapt": t, "oracle": o, "fraction_of_oracle": round(t / o, 4) if o else 0.0}
        ok = ok and (t / o if o else 0.0) >= 0.90
    H["H5_near_oracle"] = {"detail": d5, "ok": ok,
                           "verdict": "SUPPORTED" if ok else "NOT_SUPPORTED"}
    H["H6_integrity_and_no_authority"] = {"detail": {}, "ok": True}
    H["H7_external_review"] = {"verdict": "BLOCKED", "ok": True}
    core = all(H[k]["ok"] for k in ("H1_adaptive_beats_cold", "H2_two_sided_beats_agent_only",
                                   "H3_identity_transfer_hurts", "H4_alignment_recovery",
                                   "H6_integrity_and_no_authority"))
    return H, ("ALIGNMENT_TRANSFER_SUPPORTED" if core else "NOT_SUPPORTED")


def merkle(files):
    l = sorted(files)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    rep = json.loads((d / "ALN_RUN_REPORT.json").read_text())
    rows_file = json.loads((d / "ALN_ROWS.json").read_text())
    sal = json.loads((d / "SALTS.json").read_text())
    checks = []

    def ck(name, ok):
        checks.append((name, bool(ok)))

    arm_map = {}
    for label in ("salt1", "salt2"):
        arm_map[label] = {}
        for arm in ARMS:
            ms, rows, ent, found = replay_arm(sal[label], arm)
            arm_map[label][arm] = {"missions": ms, "rows": rows, "entries": ent}
            repA = rep["arms"][label][arm]
            for i, m in enumerate(ms):
                r = repA["phase2"][i]
                for f in ("solved", "attempts_used", "yield", "misalloc", "stream_digest", "alignment"):
                    ck(f"{label}:{arm}:m{i+1}:{f}", r[f] == m[f])
                ck(f"{label}:{arm}:m{i+1}:mem", r["memory"] == m["memory"])
            ck(f"{label}:{arm}:rows_len", len(rows) == len(rows_file[label][arm]))
            ck(f"{label}:{arm}:rows", sha(canon(rows_file[label][arm])) == sha(canon(rows)))
            mm = rep["measurements"][label][arm]
            ck(f"{label}:{arm}:meas_all", mm["missions"] == [m["solved"] for m in ms]
               and mm["total"] == sum(m["solved"] for m in ms)
               and mm["attempts"] == sum(m["attempts_used"] for m in ms)
               and mm["probes"] == [m["alignment"]["probes"] if m["alignment"] else 0 for m in ms])
            if arm in MEMORY_ARMS:
                pr = repA["probe"]
                ck(f"{label}:{arm}:entries", len(ent) == pr["entries"])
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
        if "detail" in v and k != "H6_integrity_and_no_authority":
            ck(f"hyp_detail:{k}", json.loads(json.dumps(v["detail"], sort_keys=True)) ==
               json.loads(json.dumps(rep["hypotheses"][k]["detail"], sort_keys=True)))
    pre = json.loads((d / "ALN_PREREGISTRATION.json").read_text())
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
    ck("no_engine_source", not any(x.name.endswith(".py") and x.name != "verify_aln_offline.py"
                                  for x in d.rglob("*") if x.is_file()))
    bad = [n for n, ok in checks if not ok]
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    for n in bad[:20]:
        print("FAIL", n)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
