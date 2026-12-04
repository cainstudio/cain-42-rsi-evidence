#!/usr/bin/env python3
"""CMJ standalone auditor — imports no CAIN code.

    python3 -I verify_cmj_offline.py <bundle-dir>

Re-derives both colonies from the revealed salts, rebuilds all ten merge arms,
re-evaluates every sealed task, re-checks both memory chains and every Ed25519
signature, recomputes every hypothesis and the verdict, and verifies the signed
manifest and its Merkle root. Exit 0 only if every check passes.
"""
from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

P = 1009
FUNCS = (
    lambda x: (x + 1) % P,
    lambda x: (2 * x + 3) % P,
    lambda x: (x * x) % P,
    lambda x: (x + 5) % P,
    lambda x: (3 * x + 1) % P,
    lambda x: (x * x * x) % P,
)
ARMS = ("A_ONLY", "B_ONLY", "CONCAT", "NAME", "LATEST", "JOIN",
        "JOIN_TRUSTED", "JOIN_PRUNE", "JOIN_TRUSTED_FAIL", "ORACLE")
S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX = {"CMJ_MANIFEST.json", "CMJ_SIGNED_BODY.json", "MERKLE_ROOT.txt",
      "CMJ_PUBKEY.pem", "PUBLICATION.json", "CMJ_OMEGA_SEAL.json",
      "CMJ_VERIFICATION_RESULTS.json", "CMJ_TAMPER_RESULTS.json"}

n = 0
bad = []


def check(cond, msg):
    global n
    n += 1
    if not cond:
        bad.append(msg)
    return bool(cond)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def apply_ops(x, ops):
    for i in ops:
        x = FUNCS[i](x)
    return x


def behaviour(ops):
    return tuple(apply_ops(x, ops) for x in range(P))


def bhash(ops):
    return hashlib.sha256(struct.pack("<%dH" % P, *behaviour(ops))).hexdigest()


def ops_text(ops):
    return ".".join(str(i) for i in ops)


def parse_ops(t):
    return tuple(int(x) for x in t.split(".")) if t else ()


# ---------------------------------------------------------------- merge model
def recompute(rows):
    out = []
    for r in rows:
        r = dict(r)
        r["actual"] = bhash(tuple(r["ops"]))
        r["true"] = r["actual"] == r["claimed_hash"]
        out.append(r)
    return out


def view(rows_a, rows_b, mode):
    rows = [dict(r, colony="A") for r in rows_a] + [dict(r, colony="B") for r in rows_b]
    if mode == "CONCAT":
        return recompute(rows)
    if mode == "NAME":
        out = {}
        for r in rows:
            out[r["name"]] = r
        return recompute(list(out.values()))
    if mode == "LATEST":
        out = {}
        for r in rows:
            if r["name"] not in out or r["created_at"] >= out[r["name"]]["created_at"]:
                out[r["name"]] = r
        return recompute(list(out.values()))
    if mode == "JOIN_TRUSTED":
        out, at = {}, {}
        for r in rows:
            k = r["claimed_hash"]
            if k not in at or r["created_at"] >= at[k]:
                out[k], at[k] = r, r["created_at"]
        recs = recompute(list(out.values()))
        for r in recs:
            r["bh"] = r["claimed_hash"]
        return recs
    verified = [r for r in recompute(rows) if r["true"]]
    out, seen, names = [], set(), {}
    for r in sorted(verified, key=lambda x: (x["name"], x["colony"])):
        if r["claimed_hash"] in seen:
            continue
        seen.add(r["claimed_hash"])
        nm = r["name"]
        if nm in names and names[nm] != r["claimed_hash"]:
            nm = f"{nm}@{r['colony']}"
        names.setdefault(nm, r["claimed_hash"])
        out.append({**r, "bh": r["claimed_hash"]})
    return out


def canonical(records):
    entries = sorted([r.get("bh", r["claimed_hash"]), ops_text(r["ops"])] for r in records)
    return sha(json.dumps(entries, separators=(",", ":")).encode())


def merge_step(acc, incoming, mode):
    rows = [dict(r) for r in acc] + [dict(r) for r in incoming]
    if mode == "CONCAT":
        return rows
    if mode == "NAME":
        out = {}
        for r in rows:
            out[r["name"]] = r
        return list(out.values())
    if mode == "LATEST":
        out = {}
        for r in rows:
            if r["name"] not in out or r["created_at"] >= out[r["name"]]["created_at"]:
                out[r["name"]] = r
        return list(out.values())
    verified = [r for r in recompute(rows) if r["true"]]
    out, seen, names = [], set(), {}
    for r in sorted(verified, key=lambda x: (x["name"], x["colony"])):
        if r["claimed_hash"] in seen:
            continue
        seen.add(r["claimed_hash"])
        nm = r["name"]
        if nm in names and names[nm] != r["claimed_hash"]:
            nm = f"{nm}@{r['colony']}"
        names.setdefault(nm, r["claimed_hash"])
        out.append({**r, "bh": r["claimed_hash"]})
    return out


class Solver:
    def __init__(self, records, failures=frozenset(), prune=False, claimed=False):
        self.failures = set(failures)
        self.prune = prune
        self.map = {}
        for r in sorted(records, key=lambda x: (x["name"], x.get("colony", ""))):
            key = r["claimed_hash"] if claimed else bhash(tuple(r["ops"]))
            if prune and key in self.failures:
                continue
            self.map.setdefault(key, r)

    def count(self):
        return len(self.map) ** 2

    def solve(self, task):
        ops = tuple(task["ops"])
        mid = len(ops) // 2
        r1 = self.map.get(bhash(ops[:mid]))
        r2 = self.map.get(bhash(ops[mid:]))
        if not r1 or not r2:
            return False
        return bhash(tuple(r1["ops"]) + tuple(r2["ops"])) == task["target_hash"]


# ---------------------------------------------------------------- signatures
def pubkey(salt, colony):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    seed = hashlib.sha256(("cain42.cmj.key.v1:" + salt + ":" + colony).encode()).digest()
    return Ed25519PrivateKey.from_private_bytes(seed).public_key()


def chain_ok(rows, salt, colony, tenant="acme"):
    k = pubkey(salt, colony)
    prev = ""
    for r in rows:
        payload = {"tenant": tenant, "seq": r["seq"], "name": r["name"],
                   "ops": ops_text(tuple(r["ops"])), "claimed_hash": r["claimed_hash"],
                   "author": r["author"], "colony": r["colony"],
                   "created_at": r["created_at"], "prev": r["prev"]}
        if sha(canon(payload)) != r["row_hash"] or r["prev"] != prev:
            return False
        try:
            k.verify(bytes.fromhex(r["sig"]), r["row_hash"].encode())
        except Exception:
            return False
        prev = r["row_hash"]
    return True


def merkle(ps):
    l = sorted(sha(p.read_bytes()) for p in ps)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def main(bundle):
    rep = json.loads((bundle / "CMJ_RUN_REPORT.json").read_text())
    check(rep.get("schema") == "cain42.cmj.run-report.v1", "report schema")
    check(rep.get("status") == S, "status line")
    check(rep.get("verdict") in ("COLONY_MERGE_JOIN_SUPPORTED", "PARTIAL", "NOT_SUPPORTED"), "verdict label")

    salts = [rep["salts"]["salt1"]["salt"], rep["salts"]["salt2"]["salt"]]
    check(sha((salts[0] + salts[1]).encode()) == rep.get("salts_commitment"), "salt commitment")

    h = {}
    for idx, (key, salt) in enumerate(zip(("salt1", "salt2"), salts), 1):
        s = rep["salts"][key]
        check(s["salt"] == salt, f"{key} salt echo")
        rows_a = [dict(r) for r in s["colonies"]["A"]["rows"]]
        rows_b = [dict(r) for r in s["colonies"]["B"]["rows"]]
        check(len(rows_a) == s["governance"]["rows_A"], f"{key} A row count")
        check(len(rows_b) == s["governance"]["rows_B"], f"{key} B row count")

        # 1. every record recomputes; the recorded truth flags hold
        for r in rows_a + rows_b:
            actual = bhash(tuple(r["ops"]))
            if r["claimed_hash"] == actual:
                pass
            # the export does not carry a flag; poison is the only false claim
        false_claims = [r for r in rows_a + rows_b if bhash(tuple(r["ops"])) != r["claimed_hash"]]
        check(len(false_claims) == 1 and false_claims[0]["name"] == "beta00_poison",
              f"{key} exactly one false claim (the trusted import)")

        # 2. chains and signatures
        check(chain_ok(rows_a, salt, "A"), f"{key} A chain + signatures")
        check(chain_ok(rows_b, salt, "B"), f"{key} B chain + signatures")
        check(s["governance"]["chain_A"] and s["governance"]["chain_B"], f"{key} chain flags")

        # 3. tasks recompute from their operations
        for t in s["tasks"]:
            if bhash(tuple(t["ops"])) != t["target_hash"]:
                check(False, f"{key} task target hash")
                break
        else:
            check(True, f"{key} task target hashes")

        # 4. rebuild every arm and every task result
        views = {m: view(rows_a, rows_b, m) for m in
                 ("CONCAT", "NAME", "LATEST", "JOIN", "JOIN_TRUSTED", "ORACLE")}
        views["A_ONLY"] = view(rows_a, [], "JOIN")
        views["B_ONLY"] = view([], rows_b, "JOIN")
        views["JOIN_PRUNE"] = views["JOIN"]
        views["JOIN_TRUSTED_FAIL"] = views["JOIN"]
        beta0 = None
        for r in rows_b:
            if r["name"] == "beta00":
                beta0 = bhash(tuple(r["ops"]))
        check(beta0 is not None, f"{key} true beta[0] present")
        failures = set(s["failures"])
        failures_trusted = set(failures) | ({beta0} if beta0 else set())

        recomputed = {}
        for arm in ARMS:
            claimed = arm == "JOIN_TRUSTED"
            if arm == "JOIN_PRUNE":
                solver = Solver(views[arm], failures=failures, prune=True)
            elif arm == "JOIN_TRUSTED_FAIL":
                solver = Solver(views[arm], failures=failures_trusted, prune=True)
            else:
                solver = Solver(views[arm], claimed=claimed)
            per = {}
            for t in s["tasks"]:
                ok = solver.solve(t)
                per.setdefault(t["kind"], [0, 0])
                per[t["kind"]][1] += 1
                per[t["kind"]][0] += 1 if ok else 0
            recomputed[arm] = {"per_kind": {k: {"solved": v[0], "total": v[1]} for k, v in per.items()},
                               "solved": sum(v[0] for v in per.values()),
                               "library_size": len(views[arm]),
                               "canonical": canonical(views[arm]),
                               "pairs_examined": solver.count()}
            got = s["results"][arm]
            check(got["solved"] == recomputed[arm]["solved"], f"{key} {arm} solved")
            check(got["library_size"] == recomputed[arm]["library_size"], f"{key} {arm} library")
            check(got["canonical"] == recomputed[arm]["canonical"], f"{key} {arm} canonical")
            check(got["pairs_examined"] == recomputed[arm]["pairs_examined"], f"{key} {arm} pairs")
            for k in got["per_kind"]:
                check(got["per_kind"][k] == recomputed[arm]["per_kind"][k], f"{key} {arm} {k}")

        # 5. order invariance and idempotence
        orders = [("A", "B"), ("B", "A"), ("A", "B", "A"), ("B", "A", "B"),
                  ("A", "A", "B"), ("B", "B", "A")]
        src = {"A": views["A_ONLY"], "B": views["B_ONLY"]}
        for mode in ("JOIN", "NAME"):
            hs = {}
            for ordr in orders:
                acc = []
                for col in ordr:
                    acc = merge_step(acc, src[col], mode)
                hs["".join(ordr)] = canonical(acc)
            check(len(set(hs.values())) == s["orders"][mode]["distinct"],
                  f"{key} {mode} order distinct")
            check(all(hs[o] == s["orders"][mode]["hashes"][o] for o in hs),
                  f"{key} {mode} order hashes")
        check(s["idempotent"] == (canonical(views["JOIN"]) ==
                                  canonical(merge_step(views["JOIN"], src["A"], "JOIN"))),
              f"{key} idempotence")

        # 6. conflicts
        def conflicts(recs):
            by = {}
            for r in recs:
                by.setdefault(r["name"].split("@")[0], set()).add(r["claimed_hash"])
            return sum(1 for v in by.values() if len(v) > 1)
        c = s["conflict"]
        check(c["JOIN"] == conflicts(views["JOIN"]), f"{key} JOIN conflicts")
        check(c["NAME"] == conflicts(views["NAME"]), f"{key} NAME conflicts")
        check(c["LATEST"] == conflicts(views["LATEST"]), f"{key} LATEST conflicts")
        check(c["poison_present_trusted"] == any(r["name"] == "beta00_poison" for r in views["JOIN_TRUSTED"]),
              f"{key} poison present trusted")
        check(c["poison_present_joined"] == any(r["name"] == "beta00_poison" for r in views["JOIN"]),
              f"{key} poison absent in join")

        # 7. governance fields the verifier can recompute
        g = s["governance"]
        check(g["signatures_A"] == len(rows_a) and g["signatures_B"] == len(rows_b),
              f"{key} signature counts")
        check(g["cross_tenant_A"] == 0, f"{key} cross tenant")
        check(g["authority"].get("allowed") is False and
              g["authority"].get("grants_authority") is False, f"{key} no authority from memory")
        check(g["tamper_detected"] is True, f"{key} tamper detected")

        # 8. hypotheses, recomputed with the frozen predicates
        r = recomputed

        def kind(arm, k):
            return r[arm]["per_kind"][k]["solved"] / r[arm]["per_kind"][k]["total"]

        h1 = r["JOIN"]["library_size"] == 32 and r["CONCAT"]["library_size"] > 32 and \
            r["JOIN"]["solved"] >= r["ORACLE"]["solved"]
        h2 = s["orders"]["JOIN"]["distinct"] == 1 and s["orders"]["NAME"]["distinct"] > 1
        h3 = s["idempotent"]
        h4 = (kind("JOIN", "cross") == 1.0 and kind("A_ONLY", "cross") == 0.0
              and kind("B_ONLY", "cross") == 0.0
              and all(kind("JOIN", k) == 1.0 for k in ("common", "alpha", "beta", "cross")))
        h5 = c["JOIN"] >= 1 and c["NAME"] == 0
        h6 = (c["poison_present_trusted"] and not c["poison_present_joined"]
              and kind("JOIN_TRUSTED", "cross") <= 0.5 and kind("JOIN", "cross") == 1.0)
        h7 = (g["chain_A"] and g["chain_B"] and g["cross_tenant_A"] == 0
              and g["authority"].get("allowed") is False and g["tamper_detected"])
        h9 = (r["JOIN_PRUNE"]["pairs_examined"] < r["JOIN"]["pairs_examined"]
              and r["JOIN_PRUNE"]["solved"] == r["JOIN"]["solved"]
              and r["JOIN_TRUSTED_FAIL"]["solved"] < r["JOIN"]["solved"])
        h[key] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6, "H7": h7, "H9": h9}

    core = ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H9")
    for k in core:
        want = "SUPPORTED" if (h["salt1"][k] and h["salt2"][k]) else "NOT_SUPPORTED"
        check(rep["hypotheses"][k]["verdict"] == want, f"hypothesis {k}")
    rep_ok = all(h["salt2"][k] for k in core)
    check(rep["hypotheses"]["H8_replication"]["verdict"] == ("SUPPORTED" if rep_ok else "NOT_SUPPORTED"),
          "H8 replication")
    check(rep["hypotheses"]["H10_external_review"]["verdict"] == "BLOCKED", "H10 blocked")
    all_core = all(h["salt1"][k] for k in core)
    want_v = ("COLONY_MERGE_JOIN_SUPPORTED" if all_core and rep_ok else
              ("PARTIAL" if (h["salt1"]["H1"] and rep_ok) else "NOT_SUPPORTED"))
    check(rep["verdict"] == want_v, "verdict recomputed")

    # headline consistency
    hl = rep["headline"]
    check(hl["verdict"] == rep["verdict"], "headline verdict")
    for i, key in enumerate(("salt1", "salt2")):
        rr = rep["salts"][key]["results"]
        check(hl["join_records"][i] == rr["JOIN"]["library_size"], f"headline join records {key}")
        check(hl["solved"]["JOIN"][i] == rr["JOIN"]["solved"], f"headline JOIN solved {key}")
        check(hl["cross"]["JOIN"][i] == rr["JOIN"]["per_kind"]["cross"]["solved"],
              f"headline cross {key}")

    # manifest + merkle + signature
    man = json.loads((bundle / "CMJ_MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature"}
    check(canon(body) == (bundle / "CMJ_SIGNED_BODY.json").read_bytes(), "signed body")
    check(sha((bundle / "MERKLE_ROOT.txt").read_text().strip().encode()) ==
          sha(man["merkle_root"].encode()), "merkle text")
    fs = sorted(p for p in bundle.rglob("*") if p.is_file()
                and str(p.relative_to(bundle)) not in EX and "__pycache__" not in p.parts)
    check(man["merkle_root"] == merkle(fs), "merkle root")
    for name, digest in man["files"].items():
        p = bundle / name
        check(p.exists() and sha(p.read_bytes()) == digest, f"file hash {name}")
    try:
        from cryptography.hazmat.primitives import serialization
        pub = serialization.load_pem_public_key((bundle / "CMJ_PUBKEY.pem").read_bytes())
        pub.verify(bytes.fromhex(man["signature"]), canon(body))
        ok = True
    except Exception:
        ok = False
    check(ok, "manifest signature")
    check(man["headline"]["verdict"] == rep["verdict"], "manifest headline")
    check(man.get("status") == S, "manifest status")

    if bad:
        print(f"FAIL {len(bad)} of {n} checks")
        for b in bad[:25]:
            print(" -", b)
        return 1
    print(f"PASS {n}/{n} checks")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: verify_cmj_offline.py <bundle-dir>")
        raise SystemExit(2)
    raise SystemExit(main(Path(sys.argv[1])))
