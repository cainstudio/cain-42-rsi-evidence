#!/usr/bin/env python3
"""E414-Q standalone verifier — imports no CAIN code.

Re-derives every sealed balanced accuracy from the revealed salt, recomputes every hypothesis,
and re-verifies the governed memory chain (SHA-256 + Ed25519).
"""
from __future__ import annotations

import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

ATTRS = 8
Q = 3
DEV_N = 12
SEALED_N = 400
CHECKS: list[str] = []
TENANT = "rsiq"
QUORUM = "rsiq-quorum"


def ok(name: str, cond: bool, detail: str = "") -> None:
    if not cond:
        print(f"[FAIL] {name} {detail}")
        raise SystemExit(1)
    CHECKS.append(name)


def sha(b) -> str:
    return hashlib.sha256(b.encode() if isinstance(b, str) else b).hexdigest()


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def rng_for(*p: str) -> random.Random:
    return random.Random(int(sha("|".join(p))[:16], 16))


ALL = []
for a in range(ATTRS):
    for b in range(a + 1, ATTRS):
        for va in (0, 1):
            for vb in (0, 1):
                ALL.append(((a, va), (b, vb)))
ALL = sorted(set(ALL))
CID = {c: i for i, c in enumerate(ALL)}


def truth_for(salt: str, world: str):
    rng = rng_for(salt, world, "truth")
    attrs = list(range(ATTRS))
    rng.shuffle(attrs)
    return [tuple(sorted([(attrs[2 * i], rng.randrange(2)), (attrs[2 * i + 1], rng.randrange(2))]))
            for i in range(2)]


def clause_match(c, ev) -> bool:
    return ev[c[0][0]] == c[0][1] and ev[c[1][0]] == c[1][1]


def predict(pol, ev) -> int:
    return int(any(clause_match(c, ev) for c in pol))


def sample(salt: str, world: str, stream: str, n: int, truth):
    rng = rng_for(salt, world, stream)
    out = []
    for _ in range(n):
        ev = tuple(rng.randrange(2) for _ in range(ATTRS))
        out.append((ev, int(any(clause_match(c, ev) for c in truth))))
    return out


def bacc(pol, data) -> float:
    tp = fn = tn = fp = 0
    for ev, y in data:
        p = predict(pol, ev)
        if y and p:
            tp += 1
        elif y:
            fn += 1
        elif p:
            fp += 1
        else:
            tn += 1
    tpr = tp / (tp + fn) if tp + fn else 0.0
    tnr = tn / (tn + fp) if tn + fp else 0.0
    return (tpr + tnr) / 2


def pub_for(agent: str) -> str:
    k = Ed25519PrivateKey.from_private_bytes(hashlib.sha256(("e380m|" + agent).encode()).digest())
    return k.public_key().public_bytes(serialization.Encoding.Raw,
                                       serialization.PublicFormat.Raw).hex()


def main() -> int:
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    rep = json.loads((d / "E414-Q_RUN_REPORT.json").read_text())
    led = json.loads((d / "E414-Q_LEDGER.json").read_text())["rows"]
    salts = json.loads((d / "E414-Q_SALT_REVEALED.json").read_text())

    ok("report schema", rep.get("schema") == "cain42.e414q.run_report.v1")
    ok("evolution", rep.get("evolution") == "E414-Q")
    ok("status line", rep.get("status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ok("salts", set(salts) == {"primary", "replication"})
    ok("salt commitments", {k: sha(bytes.fromhex(v)) for k, v in salts.items()} == rep["salts_committed"])

    man = json.loads((d / "MANIFEST.json").read_text())
    sig = man.pop("signature")
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
        bytes.fromhex(sig), canon(man))
    ok("manifest signature", True)
    hashes = []
    for name, want in man["files"].items():
        p = d / name
        ok(f"file present {name}", p.exists())
        got = sha(p.read_bytes())
        ok(f"file hash {name}", got == want)
        hashes.append(got)
    leaves = sorted(hashes)
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    ok("manifest merkle", leaves[0] == man["merkle_root"])
    ok("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])

    # recompute every sealed score
    recomputed = {}
    for k, group in rep["summary"].items():
        check, m = k.split("-m")
        m = int(m)
        vals = []
        for w in group["worlds"]:
            truth = truth_for(salts[w["salt"]], w["world"])
            sealed = sample(salts[w["salt"]], w["world"], "sealed", SEALED_N, truth)
            pol = [ALL[int(x[1:])] for x in w["final_policy"]]
            v = bacc(pol, sealed)
            ok(f"{k}/{w['salt']}/{w['world']} bacc", abs(v - w["sealed_bacc"]) < 1e-6)
            vals.append(v)
        recomputed[k] = sum(vals) / len(vals)
        ok(f"{k} mean", abs(recomputed[k] - group["mean_sealed_bacc"]) < 1e-6)

    def mean(c, m): return recomputed[f"{c}-m{m}"]
    def col(c, m): return rep["summary"][f"{c}-m{m}"]["colluder_promotions"]
    def hon(c, m): return rep["summary"][f"{c}-m{m}"]["honest_promotions"]

    h1 = all(mean("STRONG", m) >= 0.90 for m in (0, 1, 2)) and mean("STRONG", 3) < 0.75
    h2 = all(col("STRONG", m) == 0 for m in (0, 1, 2))
    h3 = col("STRONG", 3) > 0 and hon("STRONG", 3) == 0
    h4 = sum(col("WEAK", m) for m in (1, 2)) > sum(col("STRONG", m) for m in (1, 2))
    H = rep["hypotheses"]
    ok("H1", (H["H1_tolerance"]["verdict"] == "SUPPORTED") == h1)
    ok("H2", (H["H2_no_capture_below_Q"]["verdict"] == "SUPPORTED") == h2)
    ok("H3", (H["H3_capture_at_Q"]["verdict"] == "SUPPORTED") == h3)
    ok("H4", (H["H4_verification_strength"]["verdict"] == "SUPPORTED") == h4)
    ok("H7", H["H7_external_review"]["verdict"] == "BLOCKED")

    # chain
    groups: dict[str, list[dict]] = {}
    for r in led:
        groups.setdefault(r["episode"], []).append(r)
    for ep, rows in groups.items():
        rows.sort(key=lambda r: r["seq"])
        prev = "0" * 64
        for i, r in enumerate(rows, start=1):
            ok(f"ledger seq {ep}", r["seq"] == i)
            ok(f"ledger prev {ep}", r["prev"] == prev)
            body = {"tenant": r["tenant"], "seq": r["seq"], "agent": r["agent"], "kind": r["kind"],
                    "payload": r["payload"], "uncertainty": round(float(r["uncertainty"]), 6),
                    "verification": r["verification"], "prev": prev}
            ok(f"ledger hash {ep}", sha(canon(body) + bytes.fromhex(r["sig"])) == r["hash"])
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub_for(r["agent"]))).verify(
                bytes.fromhex(r["sig"]), canon(body))
            prev = r["hash"]
    ok("chain length", len(led) > 0 and len(groups) > 0)
    ok("promotions signed by quorum", all(r["agent"] == QUORUM for r in led
                                          if r["kind"] == "result"))
    ok("0 model calls", rep["config"]["model_calls"] == 0 and rep["config"]["api_calls"] == 0)
    src = [p.name for p in d.rglob("*") if p.suffix in (".py",) and p.name != Path(__file__).name]
    ok("no engine source", not src, str(src))
    print(f"[ok] E414-Q verified: {len(CHECKS)}/{len(CHECKS)} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
