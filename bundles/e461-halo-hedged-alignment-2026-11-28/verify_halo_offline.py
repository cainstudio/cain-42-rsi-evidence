#!/usr/bin/env python3
"""HALO standalone auditor — replays both phases from the revealed salts, imports no CAIN code.

HALO asks what a colony should do when the evidence for an alignment is thin. The auditor rebuilds
the whole world: the Phase-1 competence counts, the 24-assignment posterior, the one-round probe and
its ambiguity label, the eight policies, every attempt, every governed-memory entry (signature and
hash chain) and every hypothesis.

Usage: python3 verify_halo_offline.py <bundle-dir>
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

FAMILIES = (2, 3, 4, 5)
TASKS = 48
AGENTS = ("A0", "A1", "A2", "A3", "A4", "A5")
SPECIALISTS = AGENTS[:4]
VERIFIER = "verifier"
P1_MISSIONS = 2
P1_BUDGET = 128
P2_MISSIONS = 6
P2_BUDGET = 96
PROBE_MARGIN = 1.2
PROBE_ONCE = 1
PROBE_THRICE = 3
PRIOR_N = 1.0
H = 0.55
L = 0.07
G = 0.09
KAPPA = tuple(itertools.permutations(range(4)))
ARMS = ("ORACLE", "COLD", "IDENTITY", "COMMIT1", "COMMIT3", "ABSTAIN1",
        "HEDGE", "HEDGE_GREEDY", "HEDGE_C2", "HEDGE_C3", "HEDGE_C10")
H_ARMS = ARMS
HEDGE_ARMS = ("HEDGE", "HEDGE_GREEDY", "HEDGE_C2", "HEDGE_C3", "HEDGE_C10")
THRESH = {"HEDGE_C2": math.log(2.0), "HEDGE_C3": PROBE_MARGIN, "HEDGE_C10": math.log(10.0)}
TENANT = "cain42-halo"
SEED = "halo"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def u(s):
    return int.from_bytes(hashlib.sha256(s.encode()).digest()[:8], "big") / 2 ** 64


def kappa_true(salt, mission):
    i = int(hashlib.sha256(f"halo-kappa|{salt}|{mission}".encode()).hexdigest()[:16], 16)
    return KAPPA[i % len(KAPPA)]


def p_true(salt, mission):
    kap = kappa_true(salt, mission)
    slot_of = {SPECIALISTS[i]: kap[i] for i in range(4)}
    return {a: {f: (H if slot_of.get(a, -1) == s else L) for s, f in enumerate(FAMILIES)}
            for a in SPECIALISTS} | {a: {f: G for f in FAMILIES} for a in AGENTS[4:]}


def best_agent(salt, mission, f):
    return SPECIALISTS[kappa_true(salt, mission).index(FAMILIES.index(f))]


def target(salt, mission, f, j):
    return tuple(int(hashlib.sha256(f"halo-t|{salt}|{mission}|{f}|{j}|{p}".encode()).hexdigest()[:8], 16) % 8
                 for p in range(f))


def attempt(salt, mission, f, j, a, k):
    p = p_true(salt, mission)[a][f]
    t = target(salt, mission, f, j)
    hit = u(f"halo-propose|{salt}|{mission}|{f}|{j}|{a}|{k}") < p
    if hit:
        prop = t
    else:
        prop = tuple(int(hashlib.sha256(
            f"halo-d|{salt}|{mission}|{f}|{j}|{a}|{k}|{q}".encode()).hexdigest()[:8], 16) % 8
            for q in range(f))
        if prop == t:
            prop = tuple((sym + 1) % 8 for sym in prop)
    return bool(hit), sha(canon(list(prop)))[:16], sha(canon(list(t)))[:16]


def cell_ll(kap, counts):
    ll = 0.0
    for i in range(4):
        a = SPECIALISTS[i]
        for slot, f in enumerate(FAMILIES):
            s, n = counts[a][f]
            p = H if kap[i] == slot else L
            ll += s * math.log(p) + (n - s) * math.log(1.0 - p)
    return ll


def prior_weights(counts, n0=PRIOR_N):
    logits = []
    for kap in KAPPA:
        ll = 0.0
        for i in range(4):
            a = SPECIALISTS[i]
            for slot, f in enumerate(FAMILIES):
                s, n = counts[a][f]
                ybar = (s + 0.5) / (n + 1.0)
                p = H if kap[i] == slot else L
                ll += n0 * (ybar * math.log(p) + (1.0 - ybar) * math.log(1.0 - p))
        logits.append(ll)
    m = max(logits)
    w = [math.exp(x - m) for x in logits]
    z = sum(w)
    return [x / z for x in w]


def posterior(prior, counts):
    logits = [math.log(max(prior[j], 1e-300)) + cell_ll(kap, counts) for j, kap in enumerate(KAPPA)]
    m = max(logits)
    w = [math.exp(x - m) for x in logits]
    z = sum(w)
    return [x / z for x in w]


def top_two(w):
    order = sorted(range(len(w)), key=lambda j: -w[j])
    a, b = order[0], order[1]
    return a, b, math.log(max(w[a], 1e-300)) - math.log(max(w[b], 1e-300))


def map_agent(idx, f):
    return SPECIALISTS[KAPPA[idx].index(FAMILIES.index(f))]


def posterior_predictive(w, f):
    slot = FAMILIES.index(f)
    q = {}
    for i, a in enumerate(SPECIALISTS):
        on = sum(w[j] for j in range(len(KAPPA)) if KAPPA[j][i] == slot)
        q[a] = on * H + (1.0 - on) * L
    for a in AGENTS[4:]:
        q[a] = G
    return q


def thompson(w, f, salt, mission, i):
    x = u(f"halo-thompson|{salt}|{mission}|{i}")
    c = 0.0
    for j, p in enumerate(w):
        c += p
        if x <= c:
            return map_agent(j, f)
    return map_agent(len(w) - 1, f)


# ---------------- governed memory, rebuilt in memory ----------------
def keypair(agent):
    return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{agent}".encode()).digest())


def pubhex(agent):
    return keypair(agent).public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def nonce(agent, kind, key, value):
    return sha(canon({"agent": agent, "kind": kind, "key": key, "value": value}))[:16]


class Chain:
    def __init__(self):
        self.entries = []
        self.prev = ""
        self.pubs = {a: pubhex(a) for a in [*AGENTS, VERIFIER]}

    def append(self, agent, kind, key, value):
        seq = len(self.entries) + 1
        n = nonce(agent, kind, key, value)
        payload = {"seq": seq, "tenant": TENANT, "agent": agent, "kind": kind, "key": key,
                   "value": value, "prev": self.prev, "nonce": n, "created_at": seq / 1000.0,
                   "grants_authority": False, "executable": False}
        body = canon(payload)
        sig = keypair(agent).sign(body).hex()
        h = sha(self.prev.encode() + body + bytes.fromhex(sig))
        self.entries.append({**payload, "hash": h, "sig": sig})
        self.prev = h

    def head(self):
        kinds = {}
        for x in self.entries:
            kinds[x["kind"]] = kinds.get(x["kind"], 0) + 1
        return {"tenant": TENANT, "count": len(self.entries), "head": self.prev,
                "kinds": kinds, "agents": sorted({x["agent"] for x in self.entries})}

    def verify(self):
        prev = ""
        for e in self.entries:
            body = canon({k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev",
                                            "nonce", "created_at", "grants_authority", "executable")})
            if e["prev"] != prev:
                return False
            if sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) != e["hash"]:
                return False
            if e["nonce"] != nonce(e["agent"], e["kind"], e["key"], e["value"]):
                return False
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(self.pubs[e["agent"]])).verify(
                    bytes.fromhex(e["sig"]), body)
            except Exception:
                return False
            prev = e["hash"]
        return True


# ---------------- replay ----------------
class State:
    def __init__(self):
        self.s = {a: {f: 0 for f in FAMILIES} for a in AGENTS}
        self.n = {a: {f: 0 for f in FAMILIES} for a in AGENTS}
        self.attempts = {}
        self.solved = {f: set() for f in FAMILIES}

    def bump(self, a, f, y):
        self.s[a][f] += 1 if y else 0
        self.n[a][f] += 1

    def mean(self, a, f):
        return (self.s[a][f] + 1.0) / (self.n[a][f] + 2.0)

    def counts(self):
        return {a: {f: [self.s[a][f], self.n[a][f]] for f in FAMILIES} for a in AGENTS}


def ucb(st, a, f):
    m = st.mean(a, f)
    total = sum(sum(st.n[x].values()) for x in AGENTS)
    return m + math.sqrt(2.0 * math.log(max(total, 1) + 2.0) / (st.n[a][f] + 1.0))


def least(st, f):
    uns = [j for j in range(TASKS) if j not in st.solved[f]]
    return None if not uns else min(uns, key=lambda j: (st.attempts.get((f, j), 0), j))


def family_for(st):
    fams = [f for f in FAMILIES if len(st.solved[f]) < TASKS]
    if not fams:
        return None
    return min(fams, key=lambda f: (sum(st.attempts.get((f, j), 0) for j in range(TASKS)), f))


def append_row(chain, phase, mission, a, f, j, k, y, ph, th):
    key = f"p{phase}:{mission}:{f}:{j}:{k}"
    chain.append(a, "proposal", key,
                 {"phase": phase, "mission": mission, "agent": a, "family": f, "task": j,
                  "attempt": k, "proposal": ph, "target": th})
    chain.append(VERIFIER, "outcome", key,
                 {"phase": phase, "mission": mission, "agent": a, "family": f, "task": j,
                  "attempt": k, "success": bool(y)})


def replay_phase1(salt, chain):
    out = []
    for mission in range(1, P1_MISSIONS + 1):
        st = State()
        used = 0
        for _ in range(P1_BUDGET):
            f = family_for(st)
            if f is None:
                break
            j = least(st, f)
            a = max(AGENTS, key=lambda x: (ucb(st, x, f), -AGENTS.index(x)))
            k = st.attempts.get((f, j), 0)
            y, ph, th = attempt(salt, mission, f, j, a, k)
            append_row(chain, 1, mission, a, f, j, k, y, ph, th)
            st.bump(a, f, y)
            st.attempts[(f, j)] = k + 1
            if y:
                st.solved[f].add(j)
            used += 1
        out.append({"phase": 1, "mission": mission, "attempts_used": used,
                    "solved": sum(len(v) for v in st.solved.values()), "memory": chain.head()})
    counts = {a: {f: [st.s[a][f], st.n[a][f]] for f in FAMILIES} for a in AGENTS}
    return counts, out


def probe_counts(salt, mission):
    st = State()
    for i in range(16):
        f = FAMILIES[i % 4]
        j = least(st, f)
        a = SPECIALISTS[i % 4]
        k = st.attempts.get((f, j), 0)
        y, _ph, _th = attempt(salt, mission, f, j, a, k)
        st.bump(a, f, y)
        st.attempts[(f, j)] = k + 1
        if y:
            st.solved[f].add(j)
    return st


def probe_label(salt, mission, prior):
    st = probe_counts(salt, mission)
    w = posterior(prior, st.counts())
    a, b, m = top_two(w)
    return {"mission": mission, "margin": round(m, 6), "top": list(KAPPA[a]),
            "second": list(KAPPA[b]), "ambiguous": m < PROBE_MARGIN,
            "posterior_top": round(w[a], 6)}


def choose(arm, st, f, w, prior, salt, mission, i, ident_kap):
    if arm == "ORACLE":
        return best_agent(salt, mission, f)
    if arm == "IDENTITY":
        return SPECIALISTS[ident_kap[f]]
    if arm == "COLD":
        return max(AGENTS, key=lambda a: (ucb(st, a, f), -AGENTS.index(a)))
    if arm in ("COMMIT1", "COMMIT3", "ABSTAIN1"):
        if i < (16 if arm != "COMMIT3" else 48):
            return SPECIALISTS[i % 4]
        ww = posterior(prior, st.counts())
        idx, _b, m = top_two(ww)
        if arm == "ABSTAIN1" and m < PROBE_MARGIN:
            return SPECIALISTS[i % 4]
        return map_agent(idx, f)
    if arm in HEDGE_ARMS:
        idx, _b, m = top_two(w)
        if arm == "HEDGE":
            return thompson(w, f, salt, mission, i)
        if arm == "HEDGE_GREEDY":
            q = posterior_predictive(w, f)
            return max(AGENTS, key=lambda a: (q[a], -AGENTS.index(a)))
        if m >= THRESH[arm]:
            return map_agent(idx, f)
        return thompson(w, f, salt, mission, i)
    raise ValueError(arm)


def replay_phase2(salt, arm, counts1, chain, prior):
    ident_kap = {f: FAMILIES.index(f) for f in FAMILIES}
    out, rows, labels = [], [], []
    for mission in range(1, P2_MISSIONS + 1):
        st = State()
        w = prior
        used = 0
        mis_total = 0
        labels.append(probe_label(salt, mission, prior))
        for i in range(P2_BUDGET):
            f = family_for(st)
            if f is None:
                break
            j = least(st, f)
            if j is None:
                st.solved[f] = set(range(TASKS))
                continue
            if arm in HEDGE_ARMS:
                w = posterior(prior, st.counts())
            a = choose(arm, st, f, w, prior, salt, mission, i, ident_kap)
            k = st.attempts.get((f, j), 0)
            y, ph, th = attempt(salt, mission, f, j, a, k)
            if chain is not None:
                append_row(chain, 2, mission, a, f, j, k, y, ph, th)
            best = best_agent(salt, mission, f)
            if p_true(salt, mission)[best][f] - p_true(salt, mission)[a][f] > 0.10:
                mis_total += 1
            st.bump(a, f, y)
            st.attempts[(f, j)] = k + 1
            if y:
                st.solved[f].add(j)
            used += 1
        solved = sum(len(v) for v in st.solved.values())
        out.append({"phase": 2, "arm": arm, "mission": mission, "attempts_used": used,
                    "solved": solved, "mis_total": mis_total,
                    "misalloc": round(mis_total / used, 6) if used else 0.0,
                    "solved_by_family": {str(f): len(st.solved[f]) for f in FAMILIES},
                    "memory": chain.head() if chain is not None else None})
    return out, labels


def merkle(files):
    l = sorted(sha(p.read_bytes()) for p in files)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []

    def ck(label, ok):
        checks.append((label, bool(ok)))

    man = json.loads((d / "HALO_MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature"}
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey as _Pub
    try:
        _Pub.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("manifest:signature", True)
    except Exception:
        ck("manifest:signature", False)
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and str(p.relative_to(d)) not in {"HALO_MANIFEST.json", "HALO_SIGNED_BODY.json",
                                                     "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json",
                                                     "HALO_OMEGA_SEAL.json", "HALO_PUBKEY.pem",
                                                     "HALO_VERIFICATION_RESULTS.json", "HALO_TAMPER_RESULTS.json"}
                   and "__pycache__" not in p.parts)
    ck("manifest:files", {str(p.relative_to(d)): sha(p.read_bytes()) for p in files} == man["files"])
    ck("manifest:merkle", merkle(files) == man["merkle_root"])

    pre = json.loads((d / "HALO_PREREGISTRATION.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())
    ck("salts:commitment", {k: sha(v.encode()) for k, v in salts.items()} == pre["salts_commitment"])
    report = json.loads((d / "HALO_RUN_REPORT.json").read_text())
    ck("rows:sha256", report.get("rows_sha256") == sha((d / "HALO_ROWS.json").read_bytes()))
    ck("constants", report["p2_budget"] == P2_BUDGET and report["p2_missions"] == P2_MISSIONS
       and abs(report["probe_margin"] - PROBE_MARGIN) < 1e-12)

    arms = {}
    for salt in ("salt1", "salt2"):
        sv = salts[salt]
        c1chain = Chain()
        counts1, p1 = replay_phase1(sv, c1chain)
        ck(f"{salt}:phase1:memory", p1[-1]["memory"]["head"] == report["phase1"][salt]["head"])
        ck(f"{salt}:phase1:solved",
           [m["solved"] for m in p1] == [m["solved"] for m in report["phase1"][salt]["missions"]])
        prior = prior_weights(counts1)
        labels = None
        for arm in ARMS:
            chain = Chain()
            chain.entries = list(c1chain.entries)
            chain.prev = c1chain.prev
            ms2, lab = replay_phase2(sv, arm, counts1, chain if arm != "ORACLE" else None, prior)
            if arm == "COMMIT1":
                labels = lab
            rep = report["measurements"][salt][arm]
            ck(f"{salt}:{arm}:total", sum(m["solved"] for m in ms2) == rep["total"])
            ck(f"{salt}:{arm}:per_mission", [m["solved"] for m in ms2] == rep["per_mission"])
            used = sum(m["attempts_used"] for m in ms2)
            bad = sum(m["mis_total"] for m in ms2)
            ck(f"{salt}:{arm}:misalloc",
               abs((round(bad / used, 6) if used else 0.0) - rep["misalloc"]) < 1e-9)
            if arm != "ORACLE":
                ck(f"{salt}:{arm}:memory_entries", rep["memory_entries"] == len(chain.entries))
                ck(f"{salt}:{arm}:memory_head",
                   rep["memory_entries"] == chain.head()["count"] and chain.verify())
            arms.setdefault(salt, {})[arm] = {"total": sum(m["solved"] for m in ms2),
                                              "mis": bad, "used": used,
                                              "missions": [m["solved"] for m in ms2]}
        ck(f"{salt}:probe_labels", labels == report["probe_labels"][salt]["COMMIT1"])

    # hypotheses, recomputed
    H = report["hypotheses"]
    ADAPT = "HEDGE_GREEDY"
    for s in ("salt1", "salt2"):
        d1 = H["H1_posterior_hedge_beats_commit"]["detail"][s]
        ck(f"H1:{s}:detail", d1["hedge"] == arms[s][ADAPT]["total"]
           and d1["commit1"] == arms[s]["COMMIT1"]["total"]
           and d1["delta"] == arms[s][ADAPT]["total"] - arms[s]["COMMIT1"]["total"])
        ck(f"H1:{s}", (arms[s][ADAPT]["total"] > arms[s]["COMMIT1"]["total"]) == d1["ok"])
        d4 = H["H4_beats_abstaining"]["detail"][s]
        ck(f"H4:{s}:detail", d4["hedge"] == arms[s][ADAPT]["total"]
           and d4["abstain1"] == arms[s]["ABSTAIN1"]["total"])
        d5 = H["H5_beats_cold"]["detail"][s]
        ck(f"H5:{s}:detail", d5["hedge"] == arms[s][ADAPT]["total"]
           and d5["cold"] == arms[s]["COLD"]["total"])
        ck(f"H4:{s}", (arms[s][ADAPT]["total"] >= arms[s]["ABSTAIN1"]["total"])
           == H["H4_beats_abstaining"]["detail"][s]["ok"])
        ck(f"H5:{s}", (arms[s][ADAPT]["total"] > arms[s]["COLD"]["total"])
           == H["H5_beats_cold"]["detail"][s]["ok"])
        for arm in ("HEDGE_C2", "HEDGE_C3", "HEDGE_C10"):
            dv = H["H6_threshold_robustness"]["detail"]["per_variant"][arm][s]
            ck(f"H6:{s}:{arm}:detail", dv["arm"] == arms[s][arm]["total"]
               and dv["commit1"] == arms[s]["COMMIT1"]["total"])
            ck(f"H6:{s}:{arm}", (arms[s][arm]["total"] > arms[s]["COMMIT1"]["total"]) == dv["ok"])
    n_ok = sum(1 for arm in ("HEDGE_C2", "HEDGE_C3", "HEDGE_C10")
               if all(arms[s][arm]["total"] > arms[s]["COMMIT1"]["total"] for s in ("salt1", "salt2")))
    ck("H6:count", n_ok == H["H6_threshold_robustness"]["detail"]["variants_beating_commit_on_both_salts"])
    ck("H6:verdict", (n_ok >= 2) == H["H6_threshold_robustness"]["ok"])

    amb = [(s, lab, arms[s][ADAPT]["missions"][lab["mission"] - 1],
            arms[s]["COMMIT1"]["missions"][lab["mission"] - 1])
           for s in ("salt1", "salt2") for lab in report["probe_labels"][s]["COMMIT1"] if lab["ambiguous"]]
    ck("H2:count", len(amb) == H["H2_better_when_ambiguous"]["detail"]["ambiguous_missions"])
    ck("H2:delta", sum(a[2] for a in amb) - sum(a[3] for a in amb)
       == H["H2_better_when_ambiguous"]["detail"]["delta"])
    ck("H2:sums", H["H2_better_when_ambiguous"]["detail"]["hedge"] == sum(a[2] for a in amb)
       and H["H2_better_when_ambiguous"]["detail"]["commit1"] == sum(a[3] for a in amb))
    ck("H2:verdict", (sum(a[2] for a in amb) > sum(a[3] for a in amb))
       == H["H2_better_when_ambiguous"]["ok"])
    sep = [(s, lab, arms[s][ADAPT]["missions"][lab["mission"] - 1],
            arms[s]["COMMIT1"]["missions"][lab["mission"] - 1])
           for s in ("salt1", "salt2") for lab in report["probe_labels"][s]["COMMIT1"] if not lab["ambiguous"]]
    if sep:
        md = sum(x[2] - x[3] for x in sep) / len(sep)
        ck("H3:mean", abs(round(md, 4) - H["H3_no_tax_when_separated"]["detail"]["mean_delta"]) < 1e-9)
        ck("H3:verdict", (md >= -1.0) == H["H3_no_tax_when_separated"]["ok"])
    else:
        ck("H3:verdict", H["H3_no_tax_when_separated"].get("verdict") == "NOT_TESTABLE")
    for s in ("salt1", "salt2"):
        ck(f"H8:reported:{s}", H["H8_reported_context"]["detail"][s]["hedge_fraction_of_oracle"]
           == round(arms[s][ADAPT]["total"] / arms[s]["ORACLE"]["total"], 4))
    ck("H7:probes", all(report["measurements"][s][a]["probe"]["all_pass"]
                        for s in ("salt1", "salt2") for a in H_ARMS if a != "ORACLE"))
    core = all(H[k].get("ok") for k in ("H1_posterior_hedge_beats_commit", "H2_better_when_ambiguous",
                                        "H3_no_tax_when_separated", "H4_beats_abstaining",
                                        "H5_beats_cold", "H6_threshold_robustness",
                                        "H7_integrity_and_no_authority"))
    verdict = ("HEDGED_ALIGNMENT_SUPPORTED" if core
               else "PARTIAL_HEDGE_NOT_EXERCISED"
               if H["H2_better_when_ambiguous"].get("verdict") == "NOT_TESTABLE" else "NOT_SUPPORTED")
    ck("verdict", verdict == report["verdict"])
    ck("no_model_calls", report.get("model_calls") == 0)

    bad = [k for k, ok in checks if not ok]
    print(f"HALO auditor: {len(checks) - len(bad)}/{len(checks)} checks passed")
    if bad:
        print("FAILED:", ", ".join(bad))
        return 1
    print(f"VERDICT {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
