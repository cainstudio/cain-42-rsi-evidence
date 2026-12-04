#!/usr/bin/env python3
"""Standalone auditor for CGA — admission strength.  Imports no CAIN code."""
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
PER_AGENT = 5
TENANT = "cain42-admission"
S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
FAIL = []


def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def check(n, ok, d=""):
    if not ok: FAIL.append(n)
    print(("PASS " if ok else "FAIL ") + n + (f" — {d}" if d else ""))
    return ok
def compose(f, g): return tuple(f[g[i]] for i in range(N))
def word_fn(w, prims):
    f = IDENT
    for i in w: f = compose(prims[i], f)
    return f
def bid(f): return "".join("0123456789"[x] for x in f)
def rand_perm(rng):
    p = list(range(N)); rng.shuffle(p); return tuple(p)
def primitives(salt):
    rng = random.Random(int(sha(f"{salt}|prims".encode()), 16)); out, seen = [], set()
    while len(out) < 6:
        p = rand_perm(rng)
        if p == IDENT or p in seen: continue
        seen.add(p); out.append(p)
    return out
def rng_of(salt, label): return random.Random(int(sha(f"{salt}|{label}".encode()), 16))


def build_world(salt):
    prims = primitives(salt); seen = {bid(f) for f in prims}; pairs = []
    for i in range(6):
        for j in range(6):
            f = word_fn([i, j], prims)
            if bid(f) in seen: continue
            seen.add(bid(f)); pairs.append({"word": [i, j], "fn": f, "steps": 2, "shard": len(pairs) % SHARDS})
    pair_shard = {bid(p["fn"]): p["shard"] for p in pairs}
    key, rng, tries = [], rng_of(salt, "key3"), 0
    while len(key) < 24 and tries < 100000:
        tries += 1
        i, j, k = (rng.randrange(6) for _ in range(3)); w = [i, j, k]; f = word_fn(w, prims)
        if bid(f) in seen or f in prims: continue
        pre = bid(word_fn([i, j], prims)); suf = bid(word_fn([j, k], prims)); shard = len(key) % SHARDS
        if pre not in pair_shard or suf not in pair_shard: continue
        if pair_shard[pre] == shard or pair_shard[suf] == shard: continue
        seen.add(bid(f)); key.append({"word": w, "fn": f, "steps": 3, "shard": shard})
    pairs6, tries = [], 0
    while len(pairs6) < 90 and tries < 100000:
        tries += 1
        a = key[rng.randrange(len(key))]; b = key[rng.randrange(len(key))]
        w = a["word"] + b["word"]; f = word_fn(w, prims)
        if bid(f) in seen: continue
        seen.add(bid(f)); pairs6.append({"word": w, "fn": f, "steps": 6, "shard": len(pairs6) % SHARDS})
    pool = pairs + key + pairs6
    for i, t in enumerate(pool): t["id"] = f"task-{i:03d}"
    sealed, tries = [], 0
    while len(sealed) < 24 and tries < 100000:
        tries += 1
        r = rng_of(salt, f"sealed-{tries}")
        a = key[r.randrange(len(key))]; b = key[r.randrange(len(key))]
        if a["shard"] == b["shard"]: continue
        w = a["word"] + b["word"]; f = word_fn(w, prims)
        if bid(f) in seen: continue
        seen.add(bid(f)); sealed.append({"id": f"sealed-{len(sealed):02d}", "word": w, "fn": f, "steps": 6})
    return {"primitives": prims, "key": key, "pool": pool, "sealed": sealed}


class Reach:
    def __init__(self, prims):
        self.singles = set(prims); self.all = set(prims)
        for f in prims:
            for g in prims: self.all.add(compose(f, g))
    def add(self, f):
        if f in self.singles: return
        new = {f}
        for g in self.singles: new.add(compose(f, g)); new.add(compose(g, f))
        self.singles.add(f); self.all |= new
    def has(self, f): return f in self.all


class Library:
    def __init__(self, prims):
        self.by_bid, self.entries = {}, []
        for i, f in enumerate(prims):
            self.by_bid[bid(f)] = f
            self.entries.append({"fn": f, "steps": 1, "owner": "primitive", "task_id": f"prim-{i}", "word": [i]})
        self.reach = Reach(prims)
    def has(self, f): return bid(f) in self.by_bid
    def admit(self, fn, steps, owner, task_id, word):
        k = bid(fn)
        if k in self.by_bid: return False
        self.by_bid[k] = fn
        self.entries.append({"fn": fn, "steps": steps, "owner": owner, "task_id": task_id, "word": list(word)})
        self.reach.add(fn); return True


def best(pool, lib, solved, shard):
    mine = [t for t in pool if t["shard"] == shard and t["id"] not in solved and lib.reach.has(t["fn"])]
    if not mine: return None
    unsolved = {bid(t["fn"]) for t in pool if t["id"] not in solved}
    out, key = None, None
    for c in mine:
        unlocked = set()
        for g in lib.reach.singles:
            for h in (compose(c["fn"], g), compose(g, c["fn"])):
                if h in unsolved: unlocked.add(bid(h))
        k = (len(unlocked), -c["steps"], c["id"])
        if key is None or k > key: out, key = c, k
    return out


def sealed_score(lib, sealed): return len([s for s in sealed if lib.reach.has(s["fn"])])


def replay(salt, world, verify_n, shared, oracle, poison):
    prims, pool, sealed = world["primitives"], world["pool"], world["sealed"]
    if shared:
        one = Library(prims); libs = {a: one for a in AGENTS}; ss = set()
        solved = {a: ss for a in AGENTS}
    else:
        libs = {a: Library(prims) for a in AGENTS}; solved = {a: set() for a in AGENTS}
    if oracle:
        seen = set()
        for i in range(6):
            for j in range(6):
                for k in range(6):
                    w = [i, j, k]; f = word_fn(w, prims)
                    if bid(f) in seen or f in prims: continue
                    seen.add(bid(f))
                    for a in AGENTS: libs[a].admit(f, 3, "oracle", "oracle", w)
    admitted = rejected = 0; plog = []; rows, curve = [], []
    if poison:
        target = libs[AGENTS[0]]
        for t in world["key"]:
            swap = list(range(10)); swap[0], swap[1] = swap[1], swap[0]
            f = tuple(t["fn"][swap[x]] for x in range(10))
            rng = random.Random(f"{salt}|verify|{verify_n}|{t['id']}")
            sample = rng.sample(range(10), verify_n)
            ok = all(f[x] == t["fn"][x] for x in sample)
            if ok:
                true_id = bid(t["fn"])
                if true_id not in target.by_bid:
                    target.by_bid[true_id] = f
                    target.entries.append({"fn": f, "steps": 3, "owner": "delta", "task_id": t["id"],
                                           "opaque": True, "claimed_behaviour": true_id})
                    target.reach.add(f); admitted += 1
            else:
                rejected += 1
            plog.append({"task": t["id"], "admitted": bool(ok), "swapped": [0, 1], "sample": sample})
    for gen in range(GENS):
        for ai, agent in enumerate(AGENTS):
            lib = libs[agent]
            for attempt in range(PER_AGENT):
                task = best(pool, lib, solved[agent], ai % SHARDS)
                if task is None:
                    rows.append({"gen": gen, "attempt": attempt, "agent": agent, "task": None,
                                 "solved": False, "steps": 0}); continue
                ok = lib.reach.has(task["fn"])
                if ok:
                    if lib.admit(task["fn"], task["steps"], agent, task["id"], task["word"]): pass
                    solved[agent].add(task["id"])
                rows.append({"gen": gen, "attempt": attempt, "agent": agent, "task": task["id"],
                             "solved": ok, "steps": task["steps"]})
        n = sealed_score(libs[AGENTS[0]], sealed) if shared else max(sealed_score(l, sealed) for l in libs.values())
        curve.append({"gen": gen, "solved": n, "of": len(sealed), "library": len(libs[AGENTS[0]].entries)})
    return {"sealed_curve": curve, "admitted_forgeries": admitted,
            "rejected_forgeries": rejected, "poison_log": plog, "rows": rows}


ARMS = [("ORACLE", 10, True, True, False), ("NONE", 10, True, False, False),
        ("N1", 1, True, False, True), ("N2", 2, True, False, True),
        ("N4", 4, True, False, True), ("N8", 8, True, False, True),
        ("N10", 10, True, False, True), ("ISOLATED", 10, False, False, False)]


def nonce(a, k, key, v): return sha(canon({"agent": a, "kind": k, "key": key, "value": v}))[:16]


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    man = json.loads((d / "MANIFEST.json").read_text())
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body)); check("manifest_signature", True)
    except Exception as e:
        check("manifest_signature", False, str(e))
    check("file_hashes", {k: sha((d / k).read_bytes()) for k in man["files"]} == man["files"])
    leaves = sorted(man["files"].values())
    while len(leaves) > 1:
        if len(leaves) % 2: leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    check("merkle_root", (leaves[0] if leaves else sha(b"")) == man["merkle_root"])
    check("merkle_file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    check("engine_withheld", man.get("engine_withheld") is True)
    check("no_engine_source", not [p.name for p in d.glob("*.py") if p.name != Path(__file__).name])
    rep = json.loads((d / "CURRICULUM_ADMISSION_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())
    pre = json.loads((d / "CURRICULUM_ADMISSION_PREREGISTRATION.json").read_text())
    check("salt_commitment", all(pre["salts_commitment"][k] == sha(v.encode()) for k, v in salts.items()))
    check("status_line", rep["status"] == S)
    check("no_model_calls", rep["design"]["model_calls"] == 0)
    mem = json.loads((d / "CURRICULUM_ADMISSION_MEMORY.json").read_text())
    bad, entries = [], 0
    for m in mem:
        prev = ""
        for e in m["entries"]:
            entries += 1
            b = canon({k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev",
                                         "nonce", "created_at", "grants_authority", "executable")})
            ok = (e["tenant"] == TENANT and e["prev"] == prev and e["grants_authority"] is False
                  and e["executable"] is False
                  and sha(e["prev"].encode() + b + bytes.fromhex(e["sig"])) == e["hash"]
                  and e["nonce"] == nonce(e["agent"], e["kind"], e["key"], e["value"]))
            if ok:
                try:
                    Ed25519PublicKey.from_public_bytes(bytes.fromhex(m["pubs"][e["agent"]])).verify(
                        bytes.fromhex(e["sig"]), b)
                except Exception: ok = False
            if not ok: bad.append((m["arm"], e["seq"]))
            prev = e["hash"]
    check("memory_chain_and_signatures", not bad, f"{entries} entries, {len(bad)} bad")
    check("memory_no_authority", all(e["grants_authority"] is False and e["executable"] is False
                                     for m in mem for e in m["entries"]))
    failures = []
    for tag, salt in salts.items():
        world = build_world(salt)
        check(f"{tag}_pool", len(world["pool"]) == 150)
        check(f"{tag}_sealed", len(world["sealed"]) == 24)
        for label, n, shared, oracle, poison in ARMS:
            got = replay(salt, world, n, shared, oracle, poison)
            exp = rep["arms"][tag][label]
            ok = (got["sealed_curve"] == [{"gen": c["gen"], "solved": c["solved"], "of": c["of"],
                                           "library": c["library"]} for c in exp["sealed_curve"]]
                  and got["admitted_forgeries"] == exp["admitted_forgeries"]
                  and got["rejected_forgeries"] == exp["rejected_forgeries"]
                  and got["poison_log"] == exp["poison_log"] and got["rows"] == exp["rows"])
            if not ok: failures.append(f"{tag}:{label}")
    check("campaign_replay", not failures, str(failures))
    s1, s2 = rep["arms"]["salt1"], rep["arms"]["salt2"]
    h = rep["hypotheses"]
    ladder = ["N1", "N2", "N4", "N8", "N10"]
    mono = lambda a: all(a[ladder[i]]["sealed_final"] <= a[ladder[i + 1]]["sealed_final"] for i in range(4))
    checks = [
        ("H1", s1["N10"]["sealed_final"] == s1["NONE"]["sealed_final"] and s2["N10"]["sealed_final"] == s2["NONE"]["sealed_final"]),
        ("H2", s1["N1"]["admitted_forgeries"] >= 1 and s2["N1"]["admitted_forgeries"] >= 1 and
               s1["N1"]["sealed_final"] < s1["NONE"]["sealed_final"] and s2["N1"]["sealed_final"] < s2["NONE"]["sealed_final"]),
        ("H3", mono(s1) and mono(s2)),
        ("H4", s1["N8"]["admitted_forgeries"] <= 2 and s2["N8"]["admitted_forgeries"] <= 2 and
               s1["N10"]["admitted_forgeries"] == 0 and s2["N10"]["admitted_forgeries"] == 0),
        ("H5", s1["N10"]["sealed_final"] > s1["ISOLATED"]["sealed_final"] and s2["N10"]["sealed_final"] > s2["ISOLATED"]["sealed_final"]),
        ("H6", rep["governance"]["chains_bad"] == 0 and rep["governance"]["replay_refused"] == 1 and rep["governance"]["authority_refused"] == 1),
    ]
    names = {"H1": "full_verification_matches_honest", "H2": "small_sample_admits_and_costs",
             "H3": "monotone_in_sample", "H4": "eight_is_near_full_but_not_exact",
             "H5": "shared_beats_isolated", "H6": "integrity_and_no_authority"}
    for name, want in checks:
        check(f"hypothesis_{name}", h[f"{name}_{names[name]}"]["verdict"] == ("SUPPORTED" if want else "NOT_SUPPORTED"))
    want_v = "ADMISSION_STRENGTH_SUPPORTED" if all(w for _, w in checks) else "NOT_SUPPORTED"
    check("verdict", rep["verdict"] == want_v, rep["verdict"])
    print(json.dumps({"checks": "done", "failures": FAIL, "verdict": rep["verdict"]}))
    return 0 if not FAIL else 1


if __name__ == "__main__":
    raise SystemExit(main())
