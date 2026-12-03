#!/usr/bin/env python3
"""OSR standalone auditor — re-derives the whole study from the revealed salts.

It imports no CAIN code. It rebuilds the declared competence world, replays all six routing
policies, recomputes every per-mission and per-family total, every probe, the newcomer admission,
the retirement detection, every hypothesis and the verdict; then it verifies the signed manifest,
every file hash and Merkle root, the salt commitments, and every Ed25519 signature and SHA-256
link of the exported governed memory.

Usage: python3 verify_open_offline.py <bundle-dir>
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

FEATURES = 8
FAMILIES = ("F0", "F1", "F2", "F3", "F4")
TERMS = {"F0": 2, "F1": 3, "F2": 4, "F3": 5, "F4": 6}
KNOWN = ("F0", "F1", "F2", "F3")
NEW = "F4"
P1_AGENTS = ("A0", "A1", "A2", "A3", "A4", "A5")
P2_AGENTS = ("A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7")
P1_MISSIONS, P1_PER_FAMILY = 3, 30
P2_MISSIONS, P2_PER_FAMILY = 5, 40
RETIRE_MISSION = 2
UCB_C = 0.35
SEED_N = 12.0
ADMIT_MIN = 8
REFUSE_LIMIT = 3
NEWCOMER, IMPOSTOR, RETIRING, VERIFIER = "A6", "A7", "A3", "verifier"
TENANT, SEED = "cain42-osr", "osr"
ARMS = ("ORACLE", "OPEN", "CLOSED", "TRUST", "STATIC", "COLD")
MEMORY_ARMS = ("OPEN", "CLOSED", "TRUST", "STATIC", "COLD")
IDX = {a: i for i, a in enumerate(P2_AGENTS)}
COMP = {
    "A0": {"F0": 0.90, "F1": 0.15, "F2": 0.10, "F3": 0.10, "F4": 0.10},
    "A1": {"F0": 0.15, "F1": 0.90, "F2": 0.10, "F3": 0.10, "F4": 0.10},
    "A2": {"F0": 0.10, "F1": 0.15, "F2": 0.90, "F3": 0.10, "F4": 0.10},
    "A3": {"F0": 0.10, "F1": 0.10, "F2": 0.10, "F3": 0.90, "F4": 0.10},
    "A4": {"F0": 0.15, "F1": 0.15, "F2": 0.15, "F3": 0.45, "F4": 0.10},
    "A5": {"F0": 0.30, "F1": 0.30, "F2": 0.30, "F3": 0.30, "F4": 0.30},
    "A6": {"F0": 0.10, "F1": 0.10, "F2": 0.10, "F3": 0.10, "F4": 0.90},
    "A7": {"F0": 0.10, "F1": 0.10, "F2": 0.10, "F3": 0.10, "F4": 0.10},
}
CLAIM = {"A6": {"F4": 0.85}, "A7": {"F4": 0.99}}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def roster(m):
    a = list(P2_AGENTS)
    if m >= RETIRE_MISSION:
        a = [x for x in a if x != RETIRING]
    return tuple(a)


def unit(salt, agent, family, tid):
    h = hashlib.sha256(f"{salt}|{agent}|{family}|{tid}".encode()).digest()
    return int.from_bytes(h[:8], "big") / 2 ** 64


def solved(salt, agent, family, tid):
    return unit(salt, agent, family, tid) < COMP[agent][family]


class St:
    def __init__(self):
        self.pool = list(P2_AGENTS)
        self.obs = {}
        self.refuse = {}
        self.dead = set()
        self.forced = {}
        self.probes = 0
        self.members = []
        self.tasks = 0
        self.probe_reads = 0
        self.refused = 0
        self.admitted = None
        self.admission = None
        self.rows = []
        self.probe_rows = []

    def n(self, a, f):
        return self.obs.get(f"{a}|{f}", [0, 0])[0]

    def s(self, a, f):
        return self.obs.get(f"{a}|{f}", [0, 0])[1]

    def add(self, a, f, ok, k=1):
        c = self.obs.get(f"{a}|{f}", [0, 0])
        self.obs[f"{a}|{f}"] = [c[0] + k, c[1] + (k if ok else 0)]

    def ucb(self, f, candidates):
        c = [a for a in candidates if (a, f) not in self.dead]
        if not c:
            return None
        u = [a for a in c if self.n(a, f) == 0]
        if u:
            return sorted(u, key=lambda a: IDX[a])[0]
        t = sum(self.n(a, f) for a in c)
        best, bs = None, -1e9
        for a in c:
            n, s = self.n(a, f), self.s(a, f)
            sc = s / n + UCB_C * math.sqrt(math.log(t + 1.0) / n)
            if sc > bs + 1e-12 or (abs(sc - bs) <= 1e-12 and (best is None or IDX[a] < IDX[best])):
                best, bs = a, sc
        return best


def task(salt, st, phase, mission, family, tid, agent):
    if agent is None:
        refused = True
    elif phase == 1:
        refused = agent not in P1_AGENTS
    else:
        refused = agent not in roster(mission)
    ok = (not refused) and solved(salt, agent, family, tid)
    if refused:
        st.refused += 1
        if agent is not None:
            k = f"{agent}|{family}"
            st.refuse[k] = st.refuse.get(k, 0) + 1
    else:
        st.add(agent, family, ok)
        st.refuse[f"{agent}|{family}"] = 0
    st.tasks += 1
    st.rows.append({"phase": phase, "mission": mission, "family": family, "tid": tid,
                    "agent": agent, "solved": bool(ok), "refused": bool(refused)})
    return bool(ok)


def probe(salt, st, mission, family, agent):
    score = 0
    for k in range(int(SEED_N)):
        ok = solved(salt, agent, family, f"p{k}")
        score += 1 if ok else 0
        st.probe_reads += 1
    st.probes += int(SEED_N)
    st.probe_rows.append({"mission": mission, "family": family, "agent": agent,
                          "attempts": int(SEED_N), "solved": score})
    return score


def ensure_admission(salt, arm, st, mission):
    if arm in ("CLOSED", "STATIC", "COLD") or st.admission:
        return
    if arm == "OPEN":
        cand = {a: probe(salt, st, mission, NEW, a) for a in (NEWCOMER, IMPOSTOR)}
        best = max(cand, key=lambda a: (cand[a], -IDX[a]))
        adm = best if cand[best] >= ADMIT_MIN else None
        st.admitted = adm
        st.admission = {"policy": "verified_probe", "probe": cand, "admitted": adm,
                        "rejected": [a for a in cand if a != adm]}
        st.members.append({"event": "admit" if adm else "refuse", "agent": adm or best,
                           "family": NEW, "mission": mission, "probe": cand, "verified": True})
    elif arm == "TRUST":
        cand = {a: CLAIM[a][NEW] for a in (NEWCOMER, IMPOSTOR)}
        best = max(cand, key=lambda a: (cand[a], -IDX[a]))
        st.admitted = best
        st.admission = {"policy": "signed_claim", "claim": cand, "admitted": best, "rejected": []}
        st.members.append({"event": "admit", "agent": best, "family": NEW, "mission": mission,
                           "claim": cand, "verified": False})


def recalibrate(salt, st, mission, family):
    if family in st.forced:
        return st.forced[family]
    active = [a for a in roster(mission) if (a, family) not in st.dead]
    scores = {a: probe(salt, st, mission, family, a) for a in active}
    best = max(scores, key=lambda a: (scores[a], -IDX[a]))
    st.forced[family] = best
    st.members.append({"event": "recalibrate", "agent": best, "family": family,
                       "mission": mission, "probe": scores})
    return best


def choose(salt, arm, st, mission, family, static):
    if arm == "ORACLE":
        return max(roster(mission), key=lambda a: (COMP[a][family], -IDX[a]))
    if arm == "STATIC":
        return static[family]
    if family == NEW:
        ensure_admission(salt, arm, st, mission)
        if st.admitted is not None:
            return st.admitted
    if family in st.forced:
        return st.forced[family]
    if arm == "CLOSED":
        return st.ucb(family, P1_AGENTS)
    return st.ucb(family, st.pool)


def simulate(salt, arm):
    st = St()
    p1 = []
    for m in range(P1_MISSIONS):
        per = {}
        for f in KNOWN:
            s = 0
            for j in range(P1_PER_FAMILY):
                if m == 0 and j < len(P1_AGENTS):
                    a = P1_AGENTS[j]
                elif arm == "ORACLE":
                    a = max(P1_AGENTS, key=lambda x: (COMP[x][f], -IDX[x]))
                else:
                    a = st.ucb(f, P1_AGENTS) or P1_AGENTS[0]
                s += 1 if task(salt, st, 1, m, f, j, a) else 0
            per[f] = {"attempts": P1_PER_FAMILY, "solved": s}
        p1.append({"mission": m, "solved": sum(x["solved"] for x in per.values()), "families": per})
    if arm == "COLD":
        kept, kept_rows, kept_probes = st.tasks, st.rows, st.probe_rows
        st = St()
        st.tasks, st.rows, st.probe_rows = kept, kept_rows, kept_probes
    if arm == "STATIC":
        static = {f: max(P1_AGENTS, key=lambda a: (st.s(a, f) / max(1, st.n(a, f)), -IDX[a])) for f in KNOWN}
        static[NEW] = max(P1_AGENTS, key=lambda a: (sum(st.s(a, f) for f in KNOWN) /
                                                    max(1, sum(st.n(a, f) for f in KNOWN)), -IDX[a]))
    else:
        static = {}
    p2 = []
    for m in range(P2_MISSIONS):
        st.forced = {}
        per, agents = {}, {}
        for f in FAMILIES:
            s = 0
            agents[f] = {}
            for j in range(P2_PER_FAMILY):
                a = choose(salt, arm, st, m, f, static)
                if a is not None and arm in ("OPEN", "TRUST", "COLD") and st.refuse.get(f"{a}|{f}", 0) >= REFUSE_LIMIT:
                    st.dead.add((a, f))
                    if arm in ("OPEN", "TRUST"):
                        a = recalibrate(salt, st, m, f)
                s += 1 if task(salt, st, 2, m, f, j, a) else 0
                agents[f][a] = agents[f].get(a, 0) + 1
            per[f] = {"attempts": P2_PER_FAMILY, "solved": s, "agents": agents[f]}
        p2.append({"mission": m, "solved": sum(x["solved"] for x in per.values()), "families": per})
    entries = st.tasks + st.probe_reads + len(st.members) + 1  # +1: the replay probe entry
    return {"phase1": p1, "phase2": p2, "probes": st.probes, "refused": st.refused,
            "admission": st.admission, "membership": st.members, "entries": entries,
            "rows": st.rows, "probe_rows": st.probe_rows}


def f4frac(missions):
    out = []
    for m in missions:
        d = m["families"][NEW]["agents"]
        t = sum(d.values())
        out.append(round(d.get(NEWCOMER, 0) / t, 4) if t else 0.0)
    return out


def refused_after(missions):
    return sum(m["families"]["F3"]["agents"].get(RETIRING, 0)
               for m in missions if m["mission"] >= RETIRE_MISSION)


def main():
    d = Path(sys.argv[1])
    rep = json.loads((d / "OSR_RUN_REPORT.json").read_text())
    sal = json.loads((d / "SALTS.json").read_text())
    pre = json.loads((d / "OSR_PREREGISTRATION.json").read_text())
    mem = json.loads((d / "OSR_MEMORY.json").read_text())
    rows_file = json.loads((d / "OSR_ROWS.json").read_text())
    probes_file = json.loads((d / "OSR_PROBES.json").read_text())
    man = json.loads((d / "MANIFEST.json").read_text())
    checks, fails = [], []

    def ck(n, ok):
        checks.append(n)
        if not ok:
            fails.append(n)

    # ---- manifest signature, file hashes, merkle, engine withheld ----
    body = canon({k: v for k, v in man.items() if k != "signature"})
    pub = bytes.fromhex(man["pubkey_ed25519"])
    try:
        Ed25519PublicKey.from_public_bytes(pub).verify(bytes.fromhex(man["signature"]), body)
        ck("manifest signature", True)
    except Exception:
        ck("manifest signature", False)
    fs = sorted(p for p in d.rglob("*") if p.is_file()
                and p.name not in ("MANIFEST.json", "OSR_MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json",
                                   "OSR_OMEGA_SEAL.json", "OSR_PUBKEY.pem", "OSR_SIGNED_BODY.json")
                and "__pycache__" not in p.parts)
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

    # ---- memory: chain, signatures, nonce, tenant, no authority ----
    def kp(a):
        return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{a}".encode()).digest())

    def nce(a, kind, key, value):
        return sha(canon({"agent": a, "kind": kind, "key": key, "value": value}))[:16]

    total_entries = 0
    for salt in mem:
        for arm, entries in mem[salt].items():
            prev, bad = "", 0
            for e in entries:
                b = canon({k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev",
                                             "nonce", "created_at", "grants_authority", "executable")})
                ok = (e["prev"] == prev and e["tenant"] == TENANT
                      and sha(e["prev"].encode() + b + bytes.fromhex(e["sig"])) == e["hash"]
                      and e["nonce"] == nce(e["agent"], e["kind"], e["key"], e["value"])
                      and e["grants_authority"] is False and e["executable"] is False)
                if ok:
                    try:
                        Ed25519PublicKey.from_public_bytes(
                            kp(e["agent"]).public_key().public_bytes(
                                serialization.Encoding.Raw, serialization.PublicFormat.Raw)
                        ).verify(bytes.fromhex(e["sig"]), b)
                    except Exception:
                        ok = False
                bad += 0 if ok else 1
                prev = e["hash"]
            total_entries += len(entries)
            ck(f"memory chain {salt}:{arm}", bad == 0)
            ck(f"memory seq {salt}:{arm}", [e["seq"] for e in entries] == list(range(1, len(entries) + 1)))
    ck("memory entries counted", total_entries == sum(
        rep["measurements"][s][a]["memory_entries"] for s in mem for a in mem[s]))

    # ---- full re-simulation from the salts ----
    sims = {s: {a: simulate(sal[s], a) for a in ARMS} for s in sal}
    for s in sal:
        for a in ARMS:
            sim, rm = sims[s][a], rep["measurements"][s][a]
            ck(f"p1 total {s}:{a}", sum(x["solved"] for x in sim["phase1"]) == rm["phase1_total"])
            ck(f"p2 total {s}:{a}", sum(x["solved"] for x in sim["phase2"]) == rm["total"])
            ck(f"missions {s}:{a}", [x["solved"] for x in sim["phase2"]] == rm["missions"])
            ck(f"families {s}:{a}", {f: sum(x["families"][f]["solved"] for x in sim["phase2"])
                                     for f in FAMILIES} == rm["per_family"])
            ck(f"f4 frac {s}:{a}", f4frac(sim["phase2"]) == rm["f4_on_newcomer"])
            ck(f"refused {s}:{a}", sim["refused"] == rm["refused_attempts"])
            ck(f"probes {s}:{a}", sim["probes"] == rm["probes"])
            ck(f"admission {s}:{a}", sim["admission"] == rm["admission"])
            ck(f"membership {s}:{a}", sim["membership"] == rm["membership"])
            if a in MEMORY_ARMS:
                ck(f"entries {s}:{a}", sim["entries"] == rm["memory_entries"])
            ck(f"rows {s}:{a}", sim["rows"] == rows_file[s][a])
            ck(f"probes {s}:{a}", sim["probe_rows"] == probes_file[s][a])

    # ---- hypotheses and verdict, recomputed ----
    H = rep["hypotheses"]
    def tot(s, a):
        return sum(x["solved"] for x in sims[s][a]["phase2"])
    for key, other in (("H1_open_beats_closed", "CLOSED"), ("H2_open_beats_trust", "TRUST"),
                       ("H3_open_beats_static", "STATIC")):
        ck(key, all(tot(s, "OPEN") > tot(s, other) for s in sal)
           and H[key]["verdict"] == "SUPPORTED")
    ck("H4", all(min(f4frac(sims[s]["OPEN"]["phase2"])) >= 0.80 for s in sal)
       and H["H4_newcomer_admitted_and_used"]["verdict"] == "SUPPORTED")
    ck("H5", all(refused_after(sims[s]["OPEN"]["phase2"]) <= 3 for s in sal)
       and H["H5_retirement_bounded"]["verdict"] == "SUPPORTED")
    ok6 = True
    for s in sal:
        for a in MEMORY_ARMS:
            p = rep["arms"][s][a]["probe"]
            ok6 = ok6 and p and p["chain_and_signatures"] and p["replay_refused"] and p["tamper_detected"] \
                and p["authority_from_memory_refused"] and p["authority_flag_false_everywhere"]
    ck("H6", ok6 and H["H6_integrity_and_no_authority"]["verdict"] == "SUPPORTED")
    core = all(H[k]["verdict"] == "SUPPORTED" for k in
               ("H1_open_beats_closed", "H2_open_beats_trust", "H3_open_beats_static",
                "H4_newcomer_admitted_and_used", "H5_retirement_bounded",
                "H6_integrity_and_no_authority"))
    ck("verdict", rep["verdict"] == ("OPEN_SET_ROUTING_SUPPORTED" if core else "NOT_SUPPORTED"))
    ck("status line", rep["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("no model calls", rep["design"]["model_calls"] == 0)
    ck("arm set", tuple(rep["design"]["arms"]) == ARMS)
    ck("no engine source", not any(x.name.endswith(".py") and x.name != "verify_open_offline.py"
                                   for x in d.rglob("*") if x.is_file()))

    bad = [n for n in checks if n in fails]
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    for n in bad[:20]:
        print("FAIL", n)
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
