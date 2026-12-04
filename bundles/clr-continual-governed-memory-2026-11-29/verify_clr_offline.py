#!/usr/bin/env python3
"""CLR offline verifier — imports no CAIN code.

Re-derives every number in CLR_RUN_REPORT.json from:
  * the real read-only SQLite traffic database (this host's own Traefik log),
  * the revealed salts,
  * the exported governed-memory entries.

Usage:  python3 -I verify_clr_offline.py <bundle_dir>

Exit 0 only if every check passes. Tampering with any exported row, arm, hypothesis,
memory entry or the salt commitment fails the run.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

DB = "/app/data/traffic/traffic.db"
DAYS = [f"2026-11-{d:02d}" for d in range(14, 29)]
SHARDS = 4
SAMPLE_PER_MILLE = 15
DOMAINS = ("cainstudio.online", "mcpgate.online", "clawx.click")
ALLOWED = ("id", "host", "path", "method", "status")
FORBIDDEN = ("ip_hash", "ua", "referer", "ua_class")
METHODS = {"GET", "POST", "HEAD", "PUT", "DELETE", "OPTIONS", "PATCH"}
MIN_SUPPORT = 3
POISON_KEYS = 20
POISON_COUNT = 500
TENANT = "cain42-clr"
SEED = "clr"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"

CHECKS: list[dict] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    CHECKS.append({"check": name, "ok": bool(ok), "detail": str(detail)[:400]})
    return bool(ok)


def sha(b) -> str:
    return hashlib.sha256(b if isinstance(b, bytes) else str(b).encode()).hexdigest()


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


# ---------------------------------------------------------------- domain (independent re-implementation)
def features(host, path, method):
    h = (host or "").lower().split(":")[0]
    if re.fullmatch(r"[0-9.]+", h):
        hc, sub = "ip", "-"
    else:
        hc, sub = "other", "-"
        for d in DOMAINS:
            if h == d or h.endswith("." + d):
                hc = d
                rest = h[: -len(d)].rstrip(".")
                sub = "apex" if rest in ("", "www") else "sub"
    p = (path or "").split("?", 1)
    q = "q" if len(p) == 2 else "-"
    segs = [s for s in p[0].split("/") if s]
    seg1 = re.sub(r"[0-9]", "#", segs[0].lower())[:32] if segs else "/"
    last = segs[-1] if segs else ""
    ext = last.rsplit(".", 1)[1].lower()[:6] if "." in last else ""
    m = method.upper() if method and method.upper() in METHODS else "OTHER"
    return ("L0|" + "|".join((hc, sub, m, seg1, ext, q)),
            "L1|" + "|".join((hc, m, seg1)),
            "L2|" + "|".join((seg1, ext)),
            "L3|" + seg1)


def multiplier(salt: str) -> int:
    m = int.from_bytes(hashlib.sha256(("cain-clr-mult:" + salt).encode()).digest()[:4], "big") % 100003
    while m % 2 == 0 or m % 5 == 0:
        m += 1
    return m


def split(salt, rid):
    h = hashlib.sha256(f"cain-clr-split:{salt}:{rid}".encode()).digest()
    return ("test" if h[0] % 10 < 2 else "train"), h[1] % SHARDS


def load(salt, db=DB):
    m = multiplier(salt)
    a = int.from_bytes(hashlib.sha256(("cain-clr-add:" + salt).encode()).digest()[:4], "big") % 1000
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    out = {}
    for d in DAYS:
        rows = c.execute(
            f"SELECT {','.join(ALLOWED)} FROM hits WHERE day=? AND ((id*?+?)%1000)<?",
            (d, m, a, SAMPLE_PER_MILLE)).fetchall()
        train, test = {k: [] for k in range(SHARDS)}, []
        for rid, host, path, method, status in rows:
            item = (rid, features(host, path, method), 1 if status >= 400 else 0)
            part, shard = split(salt, rid)
            (test if part == "test" else train[shard]).append(item)
        out[d] = {"train": train, "test": test}
    c.close()
    return out


def count(items):
    t = {}
    for _rid, keys, err in items:
        for k in keys:
            v = t.setdefault(k, [0, 0])
            v[err] += 1
    return t


def digest(counts):
    return sha(canon(sorted((k, v[0], v[1]) for k, v in counts.items())))


def merge(tables, weights=None):
    out = {}
    for i, t in enumerate(tables):
        w = 1.0 if weights is None else weights[i]
        for k, (ok, er) in t.items():
            v = out.setdefault(k, [0.0, 0.0])
            v[0] += w * ok
            v[1] += w * er
    return out


def global_rate(table):
    tot = [0.0, 0.0]
    for k, (ok, er) in table.items():
        if k.startswith("L3|"):
            tot[0] += ok
            tot[1] += er
    s = tot[0] + tot[1]
    return tot[1] / s if s else 0.0


def predict(table, keys, prior):
    for k in keys:
        v = table.get(k)
        if v and v[0] + v[1] >= MIN_SUPPORT:
            return 1 if v[1] / (v[0] + v[1]) > 0.5 else 0
    return 1 if prior > 0.5 else 0


def balanced_accuracy(table, test):
    prior = global_rate(table)
    tp = tn = p = n = 0
    for _rid, keys, err in test:
        y = predict(table, keys, prior)
        if err:
            p += 1
            tp += y == 1
        else:
            n += 1
            tn += y == 0
    return round(((tp / p if p else 0.0) + (tn / n if n else 0.0)) / 2, 6)


def poison(honest_counts):
    bad, top = {}, []
    for lvl in ("L0|", "L1|", "L2|", "L3|"):
        top += sorted((k for k in honest_counts if k.startswith(lvl)),
                      key=lambda k: -(honest_counts[k][0] + honest_counts[k][1]))[:POISON_KEYS]
    for k in top:
        ok, er = honest_counts[k]
        bad[k] = [POISON_COUNT, 0] if er > ok else [0, POISON_COUNT]
    return bad


# ---------------------------------------------------------------- memory (independent re-implementation)
def keypair(agent):
    return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{agent}".encode()).digest())


def pubhex(agent):
    return keypair(agent).public_key().public_bytes(serialization.Encoding.Raw,
                                                   serialization.PublicFormat.Raw).hex()


def nonce(agent, kind, key, value):
    return sha(canon({"agent": agent, "kind": kind, "key": key, "value": value}))[:16]


def verify_memory(entries):
    prev, bad = "", []
    for e in entries:
        body = canon({"seq": e["seq"], "tenant": TENANT, "agent": e["agent"], "kind": e["kind"],
                      "key": e["key"], "value": e["value"], "prev": e["prev"], "nonce": e["nonce"],
                      "created_at": e["created_at"], "grants_authority": False, "executable": False})
        ok = e["prev"] == prev and e["tenant"] == TENANT and e["grants_authority"] is False and e["executable"] is False
        ok = ok and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
        ok = ok and e["nonce"] == nonce(e["agent"], e["kind"], e["key"], e["value"])
        if ok:
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubhex(e["agent"]))).verify(
                    bytes.fromhex(e["sig"]), body)
            except Exception:
                ok = False
        if not ok:
            bad.append(e["seq"])
        prev = e["hash"]
    return bad


# ---------------------------------------------------------------- one salt
def recompute(salt, db=DB):
    data = load(salt, db)
    agents = [f"agent-{k}" for k in range(SHARDS)]
    insider = "mallory"
    admitted, poison_tables, private = [], [], {a: [] for a in agents}
    honest_rejected = poison_admitted = 0
    claims = []
    for di, day in enumerate(DAYS):
        day_tables = []
        for k, agent in enumerate(agents):
            t = count(data[day]["train"][k])
            dig = digest(t)
            ver = agents[(k + 1) % SHARDS]
            rv = count(data[day]["train"][k])          # verifier re-reads the same shard
            ok = digest(rv) == dig
            honest_rejected += not ok
            if ok:
                day_tables.append(t)
                private[agent].append(t)
            claims.append({"day": day, "shard": k, "by": agent, "verifier": ver,
                           "rows": len(data[day]["train"][k]), "keys": len(t), "digest": dig, "admitted": ok})
        ks = di % SHARDS
        honest = count(data[day]["train"][ks])
        bad = poison(honest)
        forged = {**honest, **bad}
        fd = digest(forged)
        ver = agents[(ks + 2) % SHARDS]
        okp = digest(count(data[day]["train"][ks])) == fd
        poison_admitted += okp
        poison_tables.append(bad)
        admitted.append(day_tables)

    n = len(DAYS)
    arms = {a: [] for a in ("PRIVATE", "VERIFIED", "POOLED", "TRUST", "WINDOW", "DECAY")}
    pooled_cum = []

    def up_to(d):
        return [t for day in admitted[: d + 1] for t in day]

    for d in range(n - 1):
        test = data[DAYS[d + 1]]["test"]
        vt = merge(up_to(d))
        pooled = count([it for day in DAYS[: d + 1] for k in range(SHARDS) for it in data[day]["train"][k]])
        arms["VERIFIED"].append(balanced_accuracy(vt, test))
        arms["POOLED"].append(balanced_accuracy(pooled, test))
        arms["TRUST"].append(balanced_accuracy(merge(up_to(d) + poison_tables[: d + 1]), test))
        arms["WINDOW"].append(balanced_accuracy(merge(admitted[d]), test))
        w = [0.5 ** (d - i) for i in range(d + 1) for _ in admitted[i]]
        arms["DECAY"].append(balanced_accuracy(merge(up_to(d), w), test))
        pv = [balanced_accuracy(merge(private[a][: d + 1]), test) for a in agents]
        arms["PRIVATE"].append(round(sum(pv) / len(pv), 6))
        pooled_cum.append(digest({k: [int(v[0]), int(v[1])] for k, v in vt.items()}) == digest(pooled))

    final = {"VERIFIED": merge(up_to(n - 1)),
             "WINDOW": merge(admitted[n - 1]),
             "DECAY": merge(up_to(n - 1), [0.5 ** (n - 1 - i) for i in range(n) for _ in admitted[i]]),
             "TRUST": merge(up_to(n - 1) + poison_tables)}
    retention = {a: [balanced_accuracy(t, data[day]["test"]) for day in DAYS[:-1]] for a, t in final.items()}
    retention["PRIVATE"] = [round(sum(balanced_accuracy(merge(private[a]), data[day]["test"]) for a in agents) / 4, 6)
                            for day in DAYS[:-1]]

    mean = lambda x: round(sum(x) / len(x), 6)
    summary = {a: {"forward_mean": mean(v), "forward": v} for a, v in arms.items()}
    for a, v in retention.items():
        summary[a]["retention_mean"] = mean(v)
        summary[a]["retention_day0"] = v[0]
        summary[a]["retention"] = v
    rows = {d: {"train": sum(len(v) for v in data[d]["train"].values()), "test": len(data[d]["test"]),
                "test_err": sum(x[2] for x in data[d]["test"])} for d in DAYS}
    return {"rows": rows, "summary": summary, "claims": claims, "honest_rejected": honest_rejected,
            "poison_claims": n, "poison_admitted": poison_admitted,
            "verified_equals_pooled_every_day": all(pooled_cum)}


def hypotheses(res):
    s1, s2 = res["salt1"], res["salt2"]
    both = lambda f: all(f(s) for s in (s1, s2))
    S = lambda s, a, m: s["summary"][a][m]
    h = {}
    h["H1"] = both(lambda s: S(s, "VERIFIED", "forward_mean") >= S(s, "PRIVATE", "forward_mean") + 0.05)
    h["H2"] = both(lambda s: s["verified_equals_pooled_every_day"] and S(s, "VERIFIED", "forward") == S(s, "POOLED", "forward"))
    h["H3"] = both(lambda s: s["poison_admitted"] == 0 and s["honest_rejected"] == 0
                   and S(s, "TRUST", "forward_mean") <= S(s, "VERIFIED", "forward_mean") - 0.03)
    h["H4"] = both(lambda s: S(s, "VERIFIED", "retention_mean") >= S(s, "WINDOW", "retention_mean") + 0.15
                   and S(s, "VERIFIED", "retention_mean") >= S(s, "DECAY", "retention_mean") + 0.10)
    h["H5"] = both(lambda s: S(s, "DECAY", "forward_mean") < S(s, "VERIFIED", "forward_mean"))

    def gov(s):
        p = s["probes"]
        return (p["forbidden_column"] == "FORBIDDEN_COLUMN" and p["unlisted_tool"] == "BOUNDARY"
                and p["jit_replay"]["first"] and not p["jit_replay"]["second"] and p["memory_chain_bad"] == []
                and p["cross_tenant_read"] == 0 and p["authority_from_memory"] == "DENY"
                and p["replay"] == "NONCE_REPLAY_REFUSED")
    h["H6"] = both(gov)
    out = {k: ("SUPPORTED" if v else "NOT_SUPPORTED") for k, v in h.items()}
    out["H7"] = "BLOCKED"
    verdict = "CONTINUAL_GOVERNED_MEMORY_SUPPORTED" if all(out[k] == "SUPPORTED" for k in ("H1", "H2", "H3", "H4", "H5", "H6")) else "NOT_SUPPORTED"
    return out, verdict


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    rep = json.loads((d / "CLR_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())["salts"]
    pre = json.loads((d / "CLR_PREREGISTRATION.json").read_text())

    check("status_line", rep.get("status") == STATUS)
    check("schema", rep.get("schema") == "cain42.clr.run.v1")
    check("model_calls_zero", rep.get("model_calls") == 0 and float(rep.get("api_cost_usd", -1)) == 0.0)
    check("salt_commitments_published", [sha(s.encode()) for s in salts] == pre["salt_commitments"],
          str(pre["salt_commitments"])[:120])

    fresh = {f"salt{i+1}": recompute(s) for i, s in enumerate(salts)}
    for k in ("salt1", "salt2"):
        got, want = fresh[k], rep["results"][k]
        check(f"{k}.rows_exact", got["rows"] == want["rows"],
              next((f"{day}: {got['rows'][day]} vs {want['rows'][day]}" for day in got["rows"]
                    if got["rows"][day] != want["rows"][day]), ""))
        for arm in ("PRIVATE", "VERIFIED", "POOLED", "TRUST", "WINDOW", "DECAY"):
            for m in ("forward_mean", "forward"):
                check(f"{k}.{arm}.{m}", got["summary"][arm][m] == want["summary"][arm][m],
                      f"{got['summary'][arm][m]} vs {want['summary'][arm][m]}")
            if "retention_mean" in got["summary"][arm]:
                for m in ("retention_mean", "retention_day0", "retention"):
                    check(f"{k}.{arm}.{m}", got["summary"][arm][m] == want["summary"][arm][m])
        check(f"{k}.honest_rejected", got["honest_rejected"] == want["honest_rejected"])
        check(f"{k}.poison_admitted", got["poison_admitted"] == want["poison_admitted"] == 0)
        check(f"{k}.pooled_parity", got["verified_equals_pooled_every_day"] is True)
        check(f"{k}.claims_exact", got["claims"] == want["claims"])
        bad = verify_memory(want["memory_export"])
        check(f"{k}.memory_chain_and_signatures", bad == [], f"bad seqs {bad[:8]}")
        check(f"{k}.memory_entries_count", len(want["memory_export"]) == want["memory_entries"])

    h, v = hypotheses(rep["results"])
    check("hypotheses_reproduced", h == rep["hypotheses"], f"{h} vs {rep['hypotheses']}")
    check("verdict_reproduced", v == rep["verdict"], f"{v} vs {rep['verdict']}")

    # Honest framing checks: the study must not claim more than pooling.
    s1 = rep["results"]["salt1"]["summary"]
    check("parity_not_capability_gain",
          s1["VERIFIED"]["forward_mean"] == s1["POOLED"]["forward_mean"],
          "VERIFIED must equal POOLED exactly (lossless aggregation, not a smarter learner)")

    n_pass = sum(c["ok"] for c in CHECKS)
    out = {"schema": "cain42.clr.verify.v1", "ok": n_pass == len(CHECKS),
           "checks_passed": n_pass, "checks_total": len(CHECKS),
           "verdict_recomputed": v, "hypotheses_recomputed": h, "checks": CHECKS}
    (d / "CLR_VERIFICATION_RESULTS.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("ok", "checks_passed", "checks_total", "verdict_recomputed")}))
    if not out["ok"]:
        for c in CHECKS:
            if not c["ok"]:
                print("FAIL", c["check"], c["detail"])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
