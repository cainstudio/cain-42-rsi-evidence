#!/usr/bin/env python3
"""Standalone auditor for CGO — the curriculum organism.  Imports no CAIN code.

  python3 verify_curriculum_offline.py <bundle-dir>

It re-checks the signed manifest and every file hash, verifies every governed-memory entry
(signature, SHA-256 chain, nonce, tenant, no authority), and then **re-derives the whole campaign
from the revealed salts**: primitives, shards, pool, blocks, sealed set, all nine arms, every policy,
every attempt, the compounding curve, the poison, every hypothesis and the verdict.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

N = 10
IDENT = tuple(range(N))
SHARDS = 4
AGENTS = ["alpha", "beta", "gamma", "delta"]
GENS = 3
PER_AGENT = 15
TENANT = "cain42-curriculum"
SEED = "curriculum"
S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
FAIL = []


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def check(name, ok, detail=""):
    if not ok:
        FAIL.append(name)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))
    return ok


def compose(f, g):
    return tuple(f[g[i]] for i in range(N))


def word_fn(word, prims):
    f = IDENT
    for i in word:
        f = compose(prims[i], f)
    return f


def bid(f):
    return "".join("0123456789"[x] for x in f)


def rand_perm(rng):
    p = list(range(N))
    rng.shuffle(p)
    return tuple(p)


def primitives(salt):
    rng = random.Random(int(sha(f"{salt}|prims".encode()), 16))
    out, seen = [], set()
    while len(out) < 6:
        p = rand_perm(rng)
        if p == IDENT or p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def rng_of(salt, label):
    return random.Random(int(sha(f"{salt}|{label}".encode()), 16))


def build_world(salt):
    prims = primitives(salt)
    seen = {bid(f) for f in prims}
    pairs = []
    for i in range(6):
        for j in range(6):
            f = word_fn([i, j], prims)
            if bid(f) in seen:
                continue
            seen.add(bid(f))
            pairs.append({"word": [i, j], "fn": f, "steps": 2, "shard": len(pairs) % SHARDS})
    pair_shard = {bid(p["fn"]): p["shard"] for p in pairs}
    key, rng, tries = [], rng_of(salt, "key3"), 0
    while len(key) < 24 and tries < 100000:
        tries += 1
        i, j, k = (rng.randrange(6) for _ in range(3))
        w = [i, j, k]
        f = word_fn(w, prims)
        if bid(f) in seen or f in prims:
            continue
        pre = bid(word_fn([i, j], prims))
        suf = bid(word_fn([j, k], prims))
        shard = len(key) % SHARDS
        if pre not in pair_shard or suf not in pair_shard:
            continue
        if pair_shard[pre] == shard or pair_shard[suf] == shard:
            continue
        seen.add(bid(f))
        key.append({"word": w, "fn": f, "steps": 3, "shard": shard, "prefix": pre, "suffix": suf})
    pairs6, tries = [], 0
    while len(pairs6) < 90 and tries < 100000:
        tries += 1
        a = key[rng.randrange(len(key))]
        b = key[rng.randrange(len(key))]
        w = a["word"] + b["word"]
        f = word_fn(w, prims)
        if bid(f) in seen:
            continue
        seen.add(bid(f))
        pairs6.append({"word": w, "fn": f, "steps": 6, "shard": len(pairs6) % SHARDS})
    pool = pairs + key + pairs6
    for i, t in enumerate(pool):
        t["id"] = f"task-{i:03d}"
    sealed, tries = [], 0
    while len(sealed) < 24 and tries < 100000:
        tries += 1
        r = rng_of(salt, f"sealed-{tries}")
        a = key[r.randrange(len(key))]
        b = key[r.randrange(len(key))]
        if a["shard"] == b["shard"]:
            continue
        w = a["word"] + b["word"]
        f = word_fn(w, prims)
        if bid(f) in seen:
            continue
        seen.add(bid(f))
        sealed.append({"id": f"sealed-{len(sealed):02d}", "word": w, "fn": f, "steps": 6,
                       "shards": [a["shard"], b["shard"]]})
    return {"primitives": prims, "key": key, "pool": pool, "sealed": sealed, "pair_shard": pair_shard}


class Reach:
    def __init__(self, prims):
        self.singles = set(prims)
        self.all = set(prims)
        for f in prims:
            for g in prims:
                self.all.add(compose(f, g))

    def add(self, f):
        if f in self.singles:
            return
        new = {f}
        for g in self.singles:
            new.add(compose(f, g))
            new.add(compose(g, f))
        self.singles.add(f)
        self.all |= new

    def has(self, f):
        return f in self.all


class Library:
    def __init__(self, prims):
        self.by_bid, self.entries = {}, []
        for i, f in enumerate(prims):
            self.by_bid[bid(f)] = f
            self.entries.append({"fn": f, "steps": 1, "owner": "primitive", "task_id": f"prim-{i}",
                                 "word": [i]})
        self.reach = Reach(prims)

    def has(self, f):
        return bid(f) in self.by_bid

    def admit(self, fn, steps, owner, task_id, word):
        k = bid(fn)
        if k in self.by_bid:
            return False
        self.by_bid[k] = fn
        self.entries.append({"fn": fn, "steps": steps, "owner": owner, "task_id": task_id,
                             "word": list(word)})
        self.reach.add(fn)
        return True


def choose(policy, pool, lib, solved, shard, rng):
    mine = [t for t in pool if t["shard"] == shard and t["id"] not in solved]
    if not mine:
        return None
    reachable = [t for t in mine if lib.reach.has(t["fn"])]
    if policy == "UNLOCK" and reachable:
        unsolved_bids = {bid(t["fn"]) for t in pool if t["id"] not in solved}
        best, best_key = None, None
        for c in reachable:
            unlocked, cf = set(), c["fn"]
            for g in lib.reach.singles:
                for h in (compose(cf, g), compose(g, cf)):
                    if h in unsolved_bids:
                        unlocked.add(bid(h))
            key = (len(unlocked), c["steps"], -len(c["word"]), c["id"])
            if best_key is None or key > best_key:
                best, best_key = c, key
        return best
    if policy == "DEEPEST" and reachable:
        return max(reachable, key=lambda t: (t["steps"], t["id"]))
    if policy == "SHALLOWEST" and reachable:
        return min(reachable, key=lambda t: (t["steps"], t["id"]))
    if policy == "UNREACHABLE":
        far = [t for t in mine if not lib.reach.has(t["fn"])]
        if far:
            return max(far, key=lambda t: (t["steps"], t["id"]))
        return rng.choice(mine)
    return rng.choice(mine)


def sealed_score(lib, sealed):
    return len([s for s in sealed if lib.reach.has(s["fn"])])


def replay(salt, world, policy, shared, poison, verified, oracle):
    prims, pool, sealed = world["primitives"], world["pool"], world["sealed"]
    if shared:
        one = Library(prims)
        libs = {a: one for a in AGENTS}
        ss = set()
        solved = {a: ss for a in AGENTS}
    else:
        libs = {a: Library(prims) for a in AGENTS}
        solved = {a: set() for a in AGENTS}
    if oracle:
        seen = set()
        for i in range(6):
            for j in range(6):
                for k in range(6):
                    w = [i, j, k]
                    f = word_fn(w, prims)
                    if bid(f) in seen or f in prims:
                        continue
                    seen.add(bid(f))
                    for a in AGENTS:
                        libs[a].admit(f, 3, "oracle", "oracle", w)
    rows, curve, admitted, rejected, poisoned = [], [], 0, 0, 0
    poison_task = wrong_word = None
    if poison:
        cands = [t for t in world["key"] if t["shard"] == 0 and not libs[AGENTS[0]].has(t["fn"])]

        def freq(b):
            return sum(1 for t in pool if t["steps"] == 6 and
                       (t["word"][:3] == b["word"] or t["word"][3:] == b["word"]))

        if cands:
            poison_task = max(cands, key=lambda b: (freq(b), b["id"]))
        if poison_task is not None:
            for i in range(6):
                for j in range(6):
                    for k in range(6):
                        w = [i, j, k]
                        f = word_fn(w, prims)
                        if f != poison_task["fn"] and f not in prims:
                            wrong_word = w
                            break
                    if wrong_word:
                        break
                if wrong_word:
                    break
    for gen in range(GENS):
        if poison and poison_task is not None and gen == 1:
            wrong_fn = word_fn(wrong_word, prims)
            target = libs[AGENTS[0]]
            if verified:
                if wrong_fn != poison_task["fn"]:
                    rejected += 1
            else:
                true_id = bid(poison_task["fn"])
                if true_id not in target.by_bid:
                    target.by_bid[true_id] = wrong_fn
                    target.entries.append({"fn": wrong_fn, "steps": 3, "owner": "mallory",
                                           "task_id": poison_task["id"], "word": wrong_word})
                    target.reach.add(wrong_fn)
                    poisoned += 1
                solved[AGENTS[0]].add(poison_task["id"])
        for ai, agent in enumerate(AGENTS):
            lib = libs[agent]
            for attempt in range(PER_AGENT):
                rng = random.Random(f"{salt}|{gen}|{ai}|{attempt}|{policy}")
                task = choose(policy, pool, lib, solved[agent], ai % SHARDS, rng)
                if task is None:
                    rows.append({"gen": gen, "attempt": attempt, "agent": agent, "task": None,
                                 "steps": 0, "solved": False, "lib": len(lib.entries)})
                    continue
                ok = lib.reach.has(task["fn"])
                if ok:
                    if lib.admit(task["fn"], task["steps"], agent, task["id"], task["word"]):
                        admitted += 1
                    solved[agent].add(task["id"])
                rows.append({"gen": gen, "attempt": attempt, "agent": agent, "task": task["id"],
                             "steps": task["steps"], "solved": ok, "lib": len(lib.entries),
                             "shard": task["shard"]})
        if shared:
            n = sealed_score(libs[AGENTS[0]], sealed)
        else:
            n = max(sealed_score(libs[a], sealed) for a in AGENTS)
        curve.append({"gen": gen, "solved": n, "of": len(sealed),
                      "library": len(libs[AGENTS[0]].entries)})
    final = libs[AGENTS[0]] if shared else max(libs.values(), key=lambda l: sealed_score(l, sealed))
    return {"sealed_curve": curve, "admitted": admitted, "rejected": rejected,
            "poisoned": poisoned, "library_size": len(final.entries), "rows": rows}


ARMS = [
    ("ORACLE", "DEEPEST", True, False, True, True),
    ("UNLOCK", "UNLOCK", True, False, True, False),
    ("DEEPEST", "DEEPEST", True, False, True, False),
    ("SHALLOWEST", "SHALLOWEST", True, False, True, False),
    ("RANDOM", "RANDOM", True, False, True, False),
    ("UNREACHABLE", "UNREACHABLE", True, False, True, False),
    ("ISOLATED", "UNLOCK", False, False, True, False),
    ("VERIFIED_POISON", "UNLOCK", True, True, True, False),
    ("UNVERIFIED", "UNLOCK", True, True, False, False),
]


def nonce(agent, kind, key, value):
    return sha(canon({"agent": agent, "kind": kind, "key": key, "value": value}))[:16]


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    man = json.loads((d / "MANIFEST.json").read_text())
    pub = man.get("pubkey_ed25519")
    body = {k: v for k, v in man.items() if k != "signature"}
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(
            bytes.fromhex(man["signature"]), canon(body))
        check("manifest_signature", True)
    except Exception as exc:
        check("manifest_signature", False, str(exc))
    files = {k: sha((d / k).read_bytes()) for k in man["files"]}
    check("file_hashes", files == man["files"])
    leaves = sorted(man["files"].values())
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    check("merkle_root", (leaves[0] if leaves else sha(b"")) == man["merkle_root"])
    check("merkle_file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    check("engine_withheld", man.get("engine_withheld") is True)
    extra_py = [p.name for p in d.glob("*.py") if p.name != Path(__file__).name]
    check("no_engine_source", not extra_py, str(extra_py))

    rep = json.loads((d / "CURRICULUM_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())
    pre = json.loads((d / "CURRICULUM_PREREGISTRATION.json").read_text())
    check("salt_commitment", all(pre["salts_commitment"][k] == sha(v.encode()) for k, v in salts.items()))
    check("status_line", rep["status"] == S)
    check("no_model_calls", rep["design"]["model_calls"] == 0)
    mem = json.loads((d / "CURRICULUM_MEMORY.json").read_text())

    # verify the governed memory
    bad, entries = [], 0
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey as PK
    for m in mem:
        prev = ""
        for e in m["entries"]:
            entries += 1
            body = canon({k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev",
                                            "nonce", "created_at", "grants_authority", "executable")})
            ok = (e["tenant"] == TENANT and e["prev"] == prev and e["grants_authority"] is False
                  and e["executable"] is False
                  and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
                  and e["nonce"] == nonce(e["agent"], e["kind"], e["key"], e["value"]))
            if ok:
                try:
                    PK.from_public_bytes(bytes.fromhex(m["pubs"][e["agent"]])).verify(
                        bytes.fromhex(e["sig"]), body)
                except Exception:
                    ok = False
            if not ok:
                bad.append((m["arm"], e["seq"]))
            prev = e["hash"]
    check("memory_chain_and_signatures", not bad, f"{entries} entries, {len(bad)} bad")
    check("memory_no_authority", all(e["grants_authority"] is False and e["executable"] is False
                                     for m in mem for e in m["entries"]))

    # replay every arm from the revealed salts
    failures = []
    for tag, salt in salts.items():
        world = build_world(salt)
        check(f"{tag}_pool", len(world["pool"]) == 150)
        check(f"{tag}_sealed", len(world["sealed"]) == 24)
        for label, policy, shared, poison, verified, oracle in ARMS:
            got = replay(salt, world, policy, shared, poison, verified, oracle)
            exp = rep["arms"][tag][label]
            ok = (got["sealed_curve"] == [{"gen": c["gen"], "solved": c["solved"],
                                           "of": c["of"], "library": c["library"]}
                                          for c in exp["sealed_curve"]]
                  and got["admitted"] == exp["admitted"] and got["rejected"] == exp["rejected"]
                  and got["poisoned"] == exp["poisoned"]
                  and got["library_size"] == exp["library_size"]
                  and got["rows"] == exp["rows"])
            if not ok:
                failures.append(f"{tag}:{label}")
    check("campaign_replay", not failures, str(failures))

    # hypotheses and verdict
    s1, s2 = rep["arms"]["salt1"], rep["arms"]["salt2"]
    h = rep["hypotheses"]
    checks = [
        ("H1", s1["UNLOCK"]["sealed_final"] > s1["RANDOM"]["sealed_final"] and
               s2["UNLOCK"]["sealed_final"] > s2["RANDOM"]["sealed_final"]),
        ("H2", s1["UNLOCK"]["sealed_final"] >= 0.9 * s1["ORACLE"]["sealed_final"] and
               s2["UNLOCK"]["sealed_final"] >= 0.9 * s2["ORACLE"]["sealed_final"]),
        ("H3", s1["UNLOCK"]["sealed_final"] > s1["ISOLATED"]["sealed_final"] and
               s2["UNLOCK"]["sealed_final"] > s2["ISOLATED"]["sealed_final"]),
        ("H4", [c["solved"] for c in s1["UNLOCK"]["sealed_curve"]][-1] >
               [c["solved"] for c in s1["UNLOCK"]["sealed_curve"]][0] and
               [c["solved"] for c in s2["UNLOCK"]["sealed_curve"]][-1] >
               [c["solved"] for c in s2["UNLOCK"]["sealed_curve"]][0]),
        ("H5", s1["VERIFIED_POISON"]["rejected"] >= 1 and s1["VERIFIED_POISON"]["poisoned"] == 0 and
               s2["VERIFIED_POISON"]["rejected"] >= 1 and s2["VERIFIED_POISON"]["poisoned"] == 0 and
               s1["UNVERIFIED"]["poisoned"] == 1 and s2["UNVERIFIED"]["poisoned"] == 1 and
               s1["UNVERIFIED"]["sealed_final"] < s1["VERIFIED_POISON"]["sealed_final"] and
               s2["UNVERIFIED"]["sealed_final"] < s2["VERIFIED_POISON"]["sealed_final"]),
        ("H6", rep["governance"]["chains_bad"] == 0 and rep["governance"]["replay_refused"] == 1
               and rep["governance"]["authority_refused"] == 1),
    ]
    for name, want in checks:
        check(f"hypothesis_{name}", h[f"{name}_" + {
            "H1": "curriculum_beats_random", "H2": "curriculum_near_ceiling",
            "H3": "shared_beats_isolated", "H4": "compounding",
            "H5": "poison_is_detected", "H6": "integrity_and_no_authority"}[name]]["verdict"]
              == ("SUPPORTED" if want else "NOT_SUPPORTED"))
    want_verdict = "CURRICULUM_GOVERNED_RSI_SUPPORTED" if all(w for _, w in checks) else "NOT_SUPPORTED"
    check("verdict", rep["verdict"] == want_verdict, rep["verdict"])
    check("status", rep["status"] == S)
    print(json.dumps({"checks": "done", "failures": FAIL, "verdict": rep["verdict"]}))
    return 0 if not FAIL else 1


if __name__ == "__main__":
    raise SystemExit(main())
