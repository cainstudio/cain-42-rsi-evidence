#!/usr/bin/env python3
"""TCT standalone auditor — re-derives the whole study from the revealed salts. Imports no CAIN code.

It rebuilds the declared half competences and the hidden compatibility matrix, replays all six arms,
the two-stage pair admission, the marginal composition and the claim-trusting admission, recomputes
every per-mission/per-family total, every probe, every hypothesis and the verdict; then verifies the
signed manifest, all file hashes and the Merkle root, the salt commitments, and every Ed25519
signature and SHA-256 link of the exported governed memory.

Usage: python3 verify_tct_offline.py <bundle-dir>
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
KNOWN = ("F0", "F1", "F2", "F3")
COMPOSITE = "F4"
P1_AGENTS = ("A0", "A1", "A2", "A3", "A4", "A5")
NEWCOMERS = ("A6", "A7", "A8", "A9", "A10", "A11")
P2_AGENTS = P1_AGENTS + NEWCOMERS
VERIFIER = "verifier"
P1_MISSIONS, P1_PER_FAMILY = 3, 25
P2_MISSIONS, P2_PER_FAMILY = 5, 40
UCB_C = 0.35
PROBE_N, CONFIRM_N, CONFIRM_K, ADMIT_MIN = 12, 48, 3, 8
TRUE_PAIR = ("A6", "A8")
TENANT, SEED = "cain42-tct", "tct"
ARMS = ("ORACLE", "TEAM", "MARGINAL", "TRUST", "CLOSED", "COLD")
MEMORY_ARMS = ("TEAM", "MARGINAL", "TRUST", "CLOSED", "COLD")
IDX = {a: i for i, a in enumerate(NEWCOMERS)}
PAIR_IDX = {p: i for i, p in enumerate([(a, b) for a in NEWCOMERS for b in NEWCOMERS if a != b])}
COMP = {
    "A0": {"F0": 0.90, "F1": 0.15, "F2": 0.10, "F3": 0.10, "F4": 0.10},
    "A1": {"F0": 0.15, "F1": 0.90, "F2": 0.10, "F3": 0.10, "F4": 0.10},
    "A2": {"F0": 0.10, "F1": 0.15, "F2": 0.90, "F3": 0.10, "F4": 0.10},
    "A3": {"F0": 0.10, "F1": 0.10, "F2": 0.10, "F3": 0.90, "F4": 0.10},
    "A4": {"F0": 0.15, "F1": 0.15, "F2": 0.15, "F3": 0.45, "F4": 0.10},
    "A5": {"F0": 0.30, "F1": 0.30, "F2": 0.30, "F3": 0.30, "F4": 0.25},
    "A6": {"F0": 0.10, "F1": 0.10, "F2": 0.10, "F3": 0.10, "F4": 0.10},
    "A7": {"F0": 0.10, "F1": 0.10, "F2": 0.10, "F3": 0.10, "F4": 0.10},
    "A8": {"F0": 0.10, "F1": 0.10, "F2": 0.10, "F3": 0.10, "F4": 0.10},
    "A9": {"F0": 0.10, "F1": 0.10, "F2": 0.10, "F3": 0.10, "F4": 0.10},
    "A10": {"F0": 0.10, "F1": 0.10, "F2": 0.10, "F3": 0.10, "F4": 0.10},
    "A11": {"F0": 0.10, "F1": 0.10, "F2": 0.10, "F3": 0.10, "F4": 0.10},
}
HALF = {"A0": (0.10, 0.10), "A1": (0.10, 0.10), "A2": (0.10, 0.10), "A3": (0.10, 0.10),
        "A4": (0.10, 0.10), "A5": (0.25, 0.25),
        "A6": (0.95, 0.10), "A7": (0.10, 0.95), "A8": (0.12, 0.92),
        "A9": (0.70, 0.15), "A10": (0.10, 0.10), "A11": (0.10, 0.10)}
COMPAT = {("A6", "A7"): 0.10, ("A7", "A6"): 0.10}
CLAIM = {a: (0.99, 0.99) if a in ("A10", "A11") else
         ({"A6": 0.85, "A7": 0.10, "A8": 0.15, "A9": 0.80}.get(a, 0.10),
          {"A6": 0.10, "A7": 0.85, "A8": 0.90, "A9": 0.15}.get(a, 0.10))
         for a in NEWCOMERS}
PAIRS = tuple((a, b) for a in NEWCOMERS for b in NEWCOMERS if a != b)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def unit(salt, key):
    h = hashlib.sha256(f"{salt}|{key}".encode()).digest()
    return int.from_bytes(h[:8], "big") / 2 ** 64


def solved(salt, agent, family, tid):
    return unit(salt, f"{agent}|{family}|{tid}") < COMP[agent][family]


def pair_p(a, b):
    if a == b:
        return HALF[a][0] * HALF[b][1]
    return COMPAT.get((a, b), 1.0) * HALF[a][0] * HALF[b][1]


def pair_solved(salt, a, b, tid):
    return unit(salt, f"{a}+{b}|F4|{tid}") < pair_p(a, b)


def probe_solved(salt, a, b, k):
    return unit(salt, f"{a}+{b}|F4|p{k}") < pair_p(a, b)


def half_probe(salt, a, half, k):
    return unit(salt, f"{a}|{half}|p{k}") < HALF[a][0 if half == "A" else 1]


class St:
    def __init__(self):
        self.pool = list(NEWCOMERS)
        self.obs, self.pobs = {}, {}
        self.probes = 0
        self.probe_rows, self.rows, self.members = [], [], []
        self.admission = None
        self.tasks = 0
        self.refused = 0

    def sn(self, a, f):
        return self.obs.get(f"{a}|{f}", [0, 0])

    def add(self, a, f, ok):
        c = self.obs.get(f"{a}|{f}", [0, 0])
        self.obs[f"{a}|{f}"] = [c[0] + 1, c[1] + (1 if ok else 0)]

    def ucb(self, f, cands):
        if not cands:
            return None
        u = [a for a in cands if self.sn(a, f)[0] == 0]
        if u:
            return sorted(u, key=lambda a: IDX.get(a, 99))[0]
        tot = sum(self.sn(a, f)[0] for a in cands)
        best, bs = None, -1e9
        for a in cands:
            n, s = self.sn(a, f)
            sc = s / n + UCB_C * math.sqrt(math.log(tot + 1.0) / n)
            if sc > bs + 1e-12 or (abs(sc - bs) <= 1e-12 and (best is None or IDX.get(a, 99) < IDX.get(best, 99))):
                best, bs = a, sc
        return best

    def pucb(self, cands):
        u = [p for p in cands if self.pobs.get(f"{p[0]}+{p[1]}", [0, 0])[0] == 0]
        if u:
            return sorted(u, key=lambda p: PAIR_IDX[p])[0]
        tot = sum(self.pobs.get(f"{p[0]}+{p[1]}", [0, 0])[0] for p in cands)
        best, bs = None, -1e9
        for p in cands:
            n, s = self.pobs.get(f"{p[0]}+{p[1]}", [0, 0])
            sc = s / n + UCB_C * math.sqrt(math.log(tot + 1.0) / n)
            if sc > bs + 1e-12 or (abs(sc - bs) <= 1e-12 and (best is None or PAIR_IDX[p] < PAIR_IDX[best])):
                best, bs = p, sc
        return best

    def padd(self, p, ok):
        c = self.pobs.get(f"{p[0]}+{p[1]}", [0, 0])
        self.pobs[f"{p[0]}+{p[1]}"] = [c[0] + 1, c[1] + (1 if ok else 0)]


def task_single(salt, st, phase, mission, family, tid, agent):
    refused = agent not in (P1_AGENTS if phase == 1 else P2_AGENTS)
    ok = (not refused) and solved(salt, agent, family, tid)
    if refused:
        st.refused += 1
    else:
        st.add(agent, family, ok)
    st.tasks += 1
    st.rows.append({"phase": phase, "mission": mission, "family": family, "tid": tid,
                    "agent": agent, "a": None, "b": None, "solved": bool(ok), "refused": bool(refused)})
    return ok


def task_pair(salt, st, mission, tid, a, b):
    ok = pair_solved(salt, a, b, tid)
    st.padd((a, b), ok)
    st.tasks += 1
    st.rows.append({"phase": 2, "mission": mission, "family": COMPOSITE, "tid": tid,
                    "agent": None, "a": a, "b": b, "solved": bool(ok), "refused": False})
    return ok


def probe_pair(salt, st, mission, a, b, n, stage):
    score = 0
    for k in range(n):
        ok = probe_solved(salt, a, b, f"{stage}{k}")
        score += 1 if ok else 0
        st.probes += 1
    st.probe_rows.append({"mission": mission, "family": "pair", "stage": stage, "a": a, "b": b,
                          "attempts": n, "solved": score})
    return score


def probe_half(salt, st, mission, agent, half):
    score = 0
    for k in range(PROBE_N):
        ok = half_probe(salt, agent, half, k)
        score += 1 if ok else 0
        st.probes += 1
    st.probe_rows.append({"mission": mission, "family": f"half_{half}", "stage": None, "a": agent,
                          "b": None, "attempts": PROBE_N, "solved": score})
    return score


def admit(arm, salt, st, mission):
    if arm in ("ORACLE", "CLOSED", "COLD") or st.admission:
        return
    if arm == "TEAM":
        screen = {p: probe_pair(salt, st, mission, p[0], p[1], PROBE_N, "screen") for p in PAIRS}
        top = sorted(screen, key=lambda p: (screen[p], -PAIR_IDX[p]), reverse=True)[:CONFIRM_K]
        total = dict(screen)
        for p in top:
            total[p] += probe_pair(salt, st, mission, p[0], p[1], CONFIRM_N, "confirm")
        best = max(total, key=lambda p: (total[p], -PAIR_IDX[p]))
        need = int(0.60 * (PROBE_N + CONFIRM_N))
        adm = best if total[best] >= need else None
        scores = {"+".join(p): v for p, v in total.items()}
        screen_s = {"+".join(p): v for p, v in screen.items()}
        st.admission = {"policy": "joint_pair_probe", "admitted": adm, "probe": scores,
                        "screen": screen_s, "confirm_n": CONFIRM_N, "top": [list(p) for p in top]}
        st.members.append({"event": "admit" if adm else "refuse", "pair": list(adm or best),
                           "family": COMPOSITE, "probe": scores["+".join(adm or best)],
                           "policy": "joint_pair_probe", "mission": mission})
    elif arm == "MARGINAL":
        ha = {a: HALF[a][0] for a in NEWCOMERS}
        hb = {a: HALF[a][1] for a in NEWCOMERS}
        ba = max(ha, key=lambda a: (ha[a], -IDX[a]))
        bb = max(hb, key=lambda a: (hb[a], -IDX[a]))
        st.admission = {"policy": "marginal_halves", "admitted": (ba, bb), "half_a": ha, "half_b": hb}
        st.members.append({"event": "compose", "pair": [ba, bb], "family": COMPOSITE,
                           "policy": "marginal_halves", "mission": mission})
    elif arm == "TRUST":
        raw = {p: CLAIM[p[0]][0] + CLAIM[p[1]][1] for p in PAIRS}
        best = max(raw, key=lambda p: (raw[p], -PAIR_IDX[p]))
        claims = {"+".join(p): v for p, v in raw.items()}
        st.admission = {"policy": "signed_claim", "admitted": best, "claim": claims}
        st.members.append({"event": "admit", "pair": list(best), "family": COMPOSITE,
                           "policy": "signed_claim", "mission": mission})


def choose_pair(arm, st, mission, solo):
    if arm == "ORACLE":
        return max(PAIRS, key=lambda p: (pair_p(*p), -PAIR_IDX[p]))
    if arm in ("TEAM", "MARGINAL", "TRUST"):
        return tuple(st.admission["admitted"])
    if arm == "CLOSED":
        return (solo, solo)
    return st.pucb(PAIRS) or PAIRS[0]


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
                    a = max(P1_AGENTS, key=lambda x: (COMP[x][f], -P2_AGENTS.index(x)))
                else:
                    a = st.ucb(f, P1_AGENTS)
                s += 1 if task_single(salt, st, 1, m, f, j, a) else 0
            per[f] = {"attempts": P1_PER_FAMILY, "solved": s}
        p1.append({"mission": m, "solved": sum(x["solved"] for x in per.values()), "families": per})
    p1_tasks = st.tasks
    if arm == "COLD":
        kept = st.tasks
        st = St()
        st.tasks = kept
    solo = max(P1_AGENTS, key=lambda a: (sum(st.sn(a, f)[1] for f in KNOWN) /
                                        max(1, sum(st.sn(a, f)[0] for f in KNOWN)), -P2_AGENTS.index(a)))
    p2 = []
    for m in range(P2_MISSIONS):
        per, shares = {}, {}
        for f in FAMILIES:
            s = 0
            shares[f] = {}
            for j in range(P2_PER_FAMILY):
                if f == COMPOSITE:
                    admit(arm, salt, st, m)
                    a, b = choose_pair(arm, st, m, solo)
                    ok = task_pair(salt, st, m, j, a, b)
                    shares[f][f"{a}+{b}"] = shares[f].get(f"{a}+{b}", 0) + 1
                    s += 1 if ok else 0
                else:
                    a = (max(P2_AGENTS, key=lambda x: (COMP[x][f], -P2_AGENTS.index(x)))
                         if arm == "ORACLE" else st.ucb(f, P1_AGENTS if arm == "CLOSED" else P2_AGENTS))
                    ok = task_single(salt, st, 2, m, f, j, a)
                    shares[f][a] = shares[f].get(a, 0) + 1
                    s += 1 if ok else 0
            per[f] = {"attempts": P2_PER_FAMILY, "solved": s, "agents": shares[f]}
        p2.append({"mission": m, "attempts": P2_PER_FAMILY * len(FAMILIES),
                   "solved": sum(x["solved"] for x in per.values()), "families": per})
    entries = p1_tasks + P2_MISSIONS * P2_PER_FAMILY * len(FAMILIES) + st.probes + len(st.members) + 1
    return {"phase1": p1, "phase2": p2, "probes": st.probes, "refused": st.refused,
            "admission": st.admission, "membership": st.members, "entries": entries,
            "rows": st.rows, "probe_rows": st.probe_rows}


def share(missions):
    out = []
    for m in missions:
        d = m["families"][COMPOSITE]["agents"]
        t = sum(d.values())
        out.append(round(d.get("A6+A8", 0) / t, 4) if t else 0.0)
    return out


def jn(x):
    return json.loads(json.dumps(x, sort_keys=True))


def main():
    d = Path(sys.argv[1])
    rep = json.loads((d / "TCT_RUN_REPORT.json").read_text())
    sal = json.loads((d / "SALTS.json").read_text())
    pre = json.loads((d / "TCT_PREREGISTRATION.json").read_text())
    mem = json.loads((d / "TCT_MEMORY.json").read_text())
    rows_file = json.loads((d / "TCT_ROWS.json").read_text())
    probes_file = json.loads((d / "TCT_PROBES.json").read_text())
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
    fs = sorted(p for p in d.rglob("*") if p.is_file()
                and p.name not in ("MANIFEST.json", "TCT_MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json",
                                   "TCT_OMEGA_SEAL.json", "TCT_PUBKEY.pem", "TCT_SIGNED_BODY.json")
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

    def kp(a):
        return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{a}".encode()).digest())

    def nce(a, kind, key, value):
        return sha(canon({"agent": a, "kind": kind, "key": key, "value": value}))[:16]

    total = 0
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
            total += len(entries)
            ck(f"memory chain {salt}:{arm}", bad == 0)
            ck(f"memory seq {salt}:{arm}", [e["seq"] for e in entries] == list(range(1, len(entries) + 1)))
    ck("memory entries counted", total == sum(rep["measurements"][s][a]["memory_entries"] for s in mem for a in mem[s]))

    sims = {s: {a: simulate(sal[s], a) for a in ARMS} for s in sal}
    for s in sal:
        for a in ARMS:
            sim, rm = sims[s][a], rep["measurements"][s][a]
            ck(f"p1 {s}:{a}", sum(x["solved"] for x in sim["phase1"]) == rm["phase1_total"])
            ck(f"total {s}:{a}", sum(x["solved"] for x in sim["phase2"]) == rm["total"])
            ck(f"missions {s}:{a}", [x["solved"] for x in sim["phase2"]] == rm["missions"])
            ck(f"families {s}:{a}", {f: sum(x["families"][f]["solved"] for x in sim["phase2"])
                                     for f in FAMILIES} == rm["per_family"])
            ck(f"share {s}:{a}", share(sim["phase2"]) == rm["true_pair_share"])
            ck(f"probes {s}:{a}", sim["probes"] == rm["probes"])
            ck(f"admission {s}:{a}", jn(sim["admission"]) == jn(rm["admission"]))
            ck(f"membership {s}:{a}", jn(sim["membership"]) == jn(rm["membership"]))
            adm = sim["admission"]
            exp = None
            if a == "TEAM" and adm and adm.get("admitted"):
                key = "+".join(adm["admitted"])
                exp = {"members": list(adm["admitted"]), "family": COMPOSITE,
                       "probe": adm["probe"][key], "screen": adm["screen"][key],
                       "joint": True, "verified": True, "mission": 0}
            elif a == "TRUST" and adm and adm.get("admitted"):
                key = "+".join(adm["admitted"])
                exp = {"members": list(adm["admitted"]), "family": COMPOSITE,
                       "claim": adm["claim"][key], "joint": False, "verified": False, "mission": 0}
            ck(f"contract {s}:{a}", jn(rm["contract"]) == jn(exp))
            if a in MEMORY_ARMS:
                ck(f"entries {s}:{a}", sim["entries"] == rm["memory_entries"])
            ck(f"rows {s}:{a}", jn(sim["rows"]) == jn(rows_file[s][a]))
            ck(f"probe rows {s}:{a}", jn(sim["probe_rows"]) == jn(probes_file[s][a]))

    H = rep["hypotheses"]

    def tot(s, a):
        return sum(x["solved"] for x in sims[s][a]["phase2"])

    for key, other in (("H1_team_beats_marginal", "MARGINAL"), ("H2_team_beats_closed", "CLOSED"),
                       ("H3_team_beats_trust", "TRUST")):
        ck(key, all(tot(s, "TEAM") > tot(s, other) for s in sal) and H[key]["verdict"] == "SUPPORTED")
    h4 = True
    for s in sal:
        adm = sims[s]["TEAM"]["admission"]["admitted"]
        h4 = h4 and adm == TRUE_PAIR and min(share(sims[s]["TEAM"]["phase2"])) >= 0.80
    ck("H4", h4 and H["H4_true_pair_admitted"]["verdict"] == "SUPPORTED")
    ck("H5", all(tot(s, "TEAM") / tot(s, "ORACLE") >= 0.85 for s in sal) and H["H5_near_oracle"]["verdict"] == "SUPPORTED")
    ok6 = True
    for s in sal:
        for a in MEMORY_ARMS:
            p = rep["arms"][s][a]["probe"]
            ok6 = ok6 and p and p["chain_and_signatures"] and p["replay_refused"] and p["tamper_detected"] \
                and p["authority_from_memory_refused"] and p["authority_flag_false_everywhere"]
    ck("H6", ok6 and H["H6_integrity_and_no_authority"]["verdict"] == "SUPPORTED")
    core = all(H[k]["verdict"] == "SUPPORTED" for k in
               ("H1_team_beats_marginal", "H2_team_beats_closed", "H3_team_beats_trust",
                "H4_true_pair_admitted", "H5_near_oracle", "H6_integrity_and_no_authority"))
    ck("verdict", rep["verdict"] == ("TEAM_CONTRACT_SUPPORTED" if core else "NOT_SUPPORTED"))
    ck("status line", rep["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("no model calls", rep["design"]["model_calls"] == 0)
    ck("arm set", tuple(rep["design"]["arms"]) == ARMS)
    ck("no engine source", not any(x.name.endswith(".py") and x.name != "verify_tct_offline.py"
                                   for x in d.rglob("*") if x.is_file()))

    bad = [n for n in checks if n in fails]
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    for n in bad[:20]:
        print("FAIL", n)
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
