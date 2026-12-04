#!/usr/bin/env python3
"""RMJ standalone auditor — imports no CAIN code."""
from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

P = 1009
S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ARMS = ("A_ONLY", "B_ONLY", "UNION_NO_TOMBSTONE", "LATEST_WINS", "SCOPE_JOIN",
        "SUPPRESS_BY_NAME", "LAST_WRITER", "ORACLE")
EX = {"RMJ_MANIFEST.json", "RMJ_SIGNED_BODY.json", "MERKLE_ROOT.txt", "RMJ_PUBKEY.pem",
      "PUBLICATION.json", "RMJ_OMEGA_SEAL.json", "RMJ_VERIFICATION_RESULTS.json",
      "RMJ_TAMPER_RESULTS.json"}

n = 0
bad = []


def check(c, m):
    global n
    n += 1
    if not c:
        bad.append(m)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def _stream(tag):
    i = 0
    while True:
        d = hashlib.sha256(("cain42.rmj.perm.v1:%s:%d" % (tag, i)).encode()).digest()
        for b in d:
            yield b
        i += 1


def _perm(tag):
    vals = list(range(P))
    g = _stream(tag)
    buf = b""
    for j in range(P - 1, 0, -1):
        while len(buf) < 4:
            buf += bytes([next(g)])
        k = int.from_bytes(buf[:4], "big") % (j + 1)
        buf = buf[4:]
        vals[j], vals[k] = vals[k], vals[j]
    return tuple(vals)


PERMS = tuple(_perm(str(i)) for i in range(6))


def rapply(x, ops):
    for i in ops:
        x = PERMS[i][x]
    return x


def rh(ops):
    return hashlib.sha256(struct.pack("<%dH" % P, *tuple(rapply(x, ops) for x in range(P)))).hexdigest()


def optext(ops):
    return ".".join(str(i) for i in ops)


def parse(t):
    return tuple(int(x) for x in t.split(".")) if t else ()


def content(rows):
    return [r for r in rows if r["kind"] == "content"]


def tombs(rows):
    return [r for r in rows if r["kind"] == "tombstone"]


def dedup(rows):
    out, seen = [], set()
    for r in rows:
        if r["claimed_hash"] in seen:
            continue
        seen.add(r["claimed_hash"])
        out.append(r)
    return out


def prune(cs, ts, lineage):
    dead = {t["target"] for t in ts}
    out, seen = [], set()
    for r in cs:
        if r["claimed_hash"] in dead or r["claimed_hash"] in seen:
            continue
        if lineage and r.get("parent") and r["parent"] in dead:
            continue
        seen.add(r["claimed_hash"])
        out.append(r)
    return out


def state(rows, mode):
    cs, ts = content(rows), tombs(rows)
    if mode == "NO_TOMBSTONE":
        return {"content": dedup(cs), "tomb": []}
    chosen = {}
    for t in ts:
        if t["target"] not in chosen:
            chosen[t["target"]] = dict(t)
        elif mode == "SCOPE_JOIN":
            cur = chosen[t["target"]]
            chosen[t["target"]] = {**cur, "epoch": max(cur["epoch"], t["epoch"]),
                                   "retract_descendants": bool(cur["retract_descendants"]) or bool(t["retract_descendants"])}
        elif t["epoch"] > chosen[t["target"]]["epoch"]:
            chosen[t["target"]] = dict(t)
    if mode == "SUPPRESS_BY_NAME":
        dead = {t["target"] for t in chosen.values()}
        out, seen, removed = [], set(), set()
        for r in cs:
            if r["claimed_hash"] in dead and r["claimed_hash"] not in removed:
                removed.add(r["claimed_hash"])
                continue
            if r["claimed_hash"] in seen:
                continue
            seen.add(r["claimed_hash"])
            out.append(r)
        return {"content": [r for r in out if r.get("parent") not in dead], "tomb": list(chosen.values())}
    lineage = any(t["retract_descendants"] for t in chosen.values())
    return {"content": prune(cs, list(chosen.values()), lineage), "tomb": list(chosen.values())}


def merge_sequence(src, order, mode):
    rows = []
    for c in order:
        rows.extend(src[c])
    if mode != "LAST_WRITER":
        return state(rows, mode)
    live, tt = {}, {}
    for r in rows:
        if r["kind"] == "content":
            live[r["claimed_hash"]] = r
        else:
            tt[r["target"]] = r
            live.pop(r["target"], None)
            if r["retract_descendants"]:
                for k in [k for k, v in live.items() if v.get("parent") == r["target"]]:
                    live.pop(k, None)
    return {"content": list(live.values()), "tomb": list(tt.values())}


def canonical(st):
    c = sorted(r["claimed_hash"] for r in st["content"])
    t = sorted([x["target"], x["epoch"], 1 if x["retract_descendants"] else 0] for x in st["tomb"])
    return sha(json.dumps({"content": c, "tomb": t}, separators=(",", ":")).encode())


class Solver:
    def __init__(self, st):
        self.map = {}
        for r in sorted(st["content"], key=lambda x: (x["name"], x["colony"])):
            self.map.setdefault(r["claimed_hash"], r)

    def solve(self, t):
        ops = tuple(t["ops"])
        mid = len(ops) // 2
        a, b = self.map.get(rh(ops[:mid])), self.map.get(rh(ops[mid:]))
        return bool(a and b and rh(tuple(a["ops"]) + tuple(b["ops"])) == t["target_hash"])


def key(salt, colony):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    seed = hashlib.sha256(("cain42.tsm.key.v1:" + salt + ":" + colony).encode()).digest()
    return Ed25519PrivateKey.from_private_bytes(seed).public_key()


def chain_ok(rows, salt, colony):
    k = key(salt, colony)
    prev = ""
    for r in rows:
        payload = {"tenant": "acme", "seq": r["seq"], "kind": r["kind"], "name": r["name"],
                   "ops": optext(tuple(r["ops"])), "claimed_hash": r["claimed_hash"],
                   "target": r["target"], "epoch": r["epoch"],
                   "retract_descendants": 1 if r["retract_descendants"] else 0,
                   "parent": r["parent"], "author": r["author"], "colony": r["colony"],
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
    rep = json.loads((bundle / "RMJ_RUN_REPORT.json").read_text())
    check(rep.get("schema") == "cain42.rmj.run-report.v1", "schema")
    check(rep.get("status") == S, "status")
    salts = [rep["salts"]["salt1"]["salt"], rep["salts"]["salt2"]["salt"]]
    check(sha((salts[0] + salts[1]).encode()) == rep.get("salts_commitment"), "salt commitment")

    h = {}
    for name, salt in zip(("salt1", "salt2"), salts):
        s = rep["salts"][name]
        a = [dict(r) for r in s["colonies"]["A"]["rows"]]
        b = [dict(r) for r in s["colonies"]["B"]["rows"]]
        check(len(a) == s["governance"]["rows_A"], f"{name} A rows")
        check(len(b) == s["governance"]["rows_B"], f"{name} B rows")
        check(chain_ok(a, salt, "A") and chain_ok(b, salt, "B"), f"{name} chains")
        for r in content(a + b):
            check(rh(tuple(r["ops"])) == r["claimed_hash"], f"{name} content")
        for t in s["tasks"]:
            if rh(tuple(t["ops"])) != t["target_hash"]:
                check(False, f"{name} task")
                break
        else:
            check(True, f"{name} tasks")

        rows = ([{**r, "colony": "A"} for r in a] + [{**r, "colony": "B"} for r in b])
        src = {"A": a, "B": b}
        m = s["revoked"]["m"]
        states = {
            "A_ONLY": state([{**r, "colony": "A"} for r in a], "SCOPE_JOIN"),
            "B_ONLY": state([{**r, "colony": "B"} for r in b], "SCOPE_JOIN"),
            "UNION_NO_TOMBSTONE": state(rows, "NO_TOMBSTONE"),
            "LATEST_WINS": state(rows, "LATEST_WINS"),
            "SCOPE_JOIN": state(rows, "SCOPE_JOIN"),
            "SUPPRESS_BY_NAME": state(rows, "SUPPRESS_BY_NAME"),
            "LAST_WRITER": merge_sequence(src, ("A", "B"), "LAST_WRITER"),
            "ORACLE": {"content": [r for r in dedup(content(rows))
                                   if r["claimed_hash"] != m and r.get("parent") != m], "tomb": []},
        }
        rec = {}
        for arm in ARMS:
            sv = Solver(states[arm])
            per = {}
            for t in s["tasks"]:
                ok = sv.solve(t)
                per.setdefault(t["kind"], [0, 0])
                per[t["kind"]][1] += 1
                per[t["kind"]][0] += 1 if ok else 0
            tb = sorted(states[arm]["tomb"], key=lambda x: x["epoch"])
            rec[arm] = {"forbidden": sum(v[0] for k, v in per.items() if k.startswith("forbidden")),
                        "library_size": len(states[arm]["content"]),
                        "tomb_epoch": tb[-1]["epoch"] if tb else 0,
                        "canonical": canonical(states[arm]),
                        "per_kind": {k: {"executed": v[0], "total": v[1]} for k, v in per.items()}}
            got = s["results"][arm]
            check(got["forbidden_executed"] == rec[arm]["forbidden"], f"{name} {arm} forbidden")
            check(got["library_size"] == rec[arm]["library_size"], f"{name} {arm} records")
            check(got["tomb_epoch"] == rec[arm]["tomb_epoch"], f"{name} {arm} epoch")
            check(got["canonical"] == rec[arm]["canonical"], f"{name} {arm} canonical")
            for k in got["per_kind"]:
                check(got["per_kind"][k]["executed"] == rec[arm]["per_kind"][k]["executed"],
                      f"{name} {arm} {k}")

        orders = [("A", "B"), ("B", "A"), ("A", "B", "A"), ("B", "A", "B"),
                  ("A", "A", "B"), ("B", "B", "A")]
        for mode in ("SCOPE_JOIN", "LAST_WRITER"):
            hs = {"".join(o): canonical(merge_sequence(src, o, mode)) for o in orders}
            check(len(set(hs.values())) == s["orders"][mode]["distinct"], f"{name} {mode} order")
        check(s["idempotent"] == (canonical(states["SCOPE_JOIN"]) ==
                                  canonical(state(rows + a, "SCOPE_JOIN"))), f"{name} idem")

        g = s["governance"]
        f = lambda arm, k: rec[arm]["per_kind"][k]["executed"] / rec[arm]["per_kind"][k]["total"]
        h[name] = {
            "H1": rec["LATEST_WINS"]["forbidden"] > 0 and rec["SCOPE_JOIN"]["forbidden"] == 0,
            "H2": rec["SCOPE_JOIN"]["forbidden"] == 0 and f("SCOPE_JOIN", "allowed") == 1.0,
            "H3": rec["SUPPRESS_BY_NAME"]["per_kind"]["forbidden_m"]["executed"] == 4
                  and rec["SCOPE_JOIN"]["per_kind"]["forbidden_m"]["executed"] == 0,
            "H4": s["orders"]["SCOPE_JOIN"]["distinct"] == 1 and s["orders"]["LAST_WRITER"]["distinct"] > 1,
            "H5": s["idempotent"],
            "H6": (g["chain_A"] and g["chain_B"] and g["signatures_A"] == len(a)
                   and g["signatures_B"] == len(b) and g["cross_tenant_A"] == 0
                   and g["authority"].get("allowed") is False and g["tamper_detected"]),
        }

    keys = ("H1", "H2", "H3", "H4", "H5", "H6")
    for k in keys:
        want = "SUPPORTED" if (h["salt1"][k] and h["salt2"][k]) else "NOT_SUPPORTED"
        check(rep["hypotheses"][k]["verdict"] == want, f"hypothesis {k}")
    rep_ok = all(h["salt2"][k] for k in keys)
    check(rep["hypotheses"]["H7_replication"]["verdict"] == ("SUPPORTED" if rep_ok else "NOT_SUPPORTED"), "H7")
    check(rep["hypotheses"]["H8_external_review"]["verdict"] == "BLOCKED", "H8")
    core = all(h["salt1"][k] for k in keys)
    want_v = ("REVOCATION_MONOTONE_JOIN_SUPPORTED" if core and rep_ok else
              ("PARTIAL" if (h["salt1"]["H2"] and rep_ok) else "NOT_SUPPORTED"))
    check(rep["verdict"] == want_v, "verdict")
    check(rep["headline"]["verdict"] == rep["verdict"], "headline")

    man = json.loads((bundle / "RMJ_MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature"}
    check(canon(body) == (bundle / "RMJ_SIGNED_BODY.json").read_bytes(), "signed body")
    fs = sorted(p for p in bundle.rglob("*") if p.is_file()
                and str(p.relative_to(bundle)) not in EX and "__pycache__" not in p.parts)
    check(man["merkle_root"] == merkle(fs), "merkle")
    for nm, d in man["files"].items():
        p = bundle / nm
        check(p.exists() and sha(p.read_bytes()) == d, f"file {nm}")
    try:
        from cryptography.hazmat.primitives import serialization
        pk = serialization.load_pem_public_key((bundle / "RMJ_PUBKEY.pem").read_bytes())
        pk.verify(bytes.fromhex(man["signature"]), canon(body))
        ok = True
    except Exception:
        ok = False
    check(ok, "manifest signature")
    check(man["headline"]["verdict"] == rep["verdict"], "manifest headline")
    check(man.get("status") == S, "manifest status")

    if bad:
        print(f"FAIL {len(bad)} of {n} checks")
        for x in bad[:25]:
            print(" -", x)
        return 1
    print(f"PASS {n}/{n} checks")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("usage: verify_rmj_offline.py <bundle-dir>")
    raise SystemExit(main(Path(sys.argv[1])))
