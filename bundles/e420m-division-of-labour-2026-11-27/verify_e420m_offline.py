#!/usr/bin/env python3
"""E420-M standalone verifier — no CAIN import, stdlib + cryptography only.

It re-checks the signed bundle: manifest signature and file hashes, the frozen
preregistration, the committed salts, every reported sealed rate recomputed from the raw
sealed rows, every hypothesis and the verdict, and every exported memory entry (Ed25519
signature and SHA-256 chain). It also re-executes the eight primitives to confirm that an
"admitted" behaviour is what the ops actually compute — which is how the false claim in the
unverified arm is exposed.

Usage: python3 verify_e420m_offline.py <bundle-dir>
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

MOD = 1009
XS = [0, 1, 2, 3, 4, 5]
PRIMS = [
    lambda x: (x + 1) % MOD,
    lambda x: (x * 2) % MOD,
    lambda x: (x + 7) % MOD,
    lambda x: (x * x) % MOD,
    lambda x: (x * 3) % MOD,
    lambda x: (-x) % MOD,
    lambda x: (x + 13) % MOD,
    lambda x: (x * x * x + 1) % MOD,
]
SEED = "e420m-study-key-v1"
ARMS = ("DIVERSE_MEMORY", "DIVERSE_SILOED", "HOMOGENEOUS", "SOLO", "UNVERIFIED")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def beh(ops):
    out = []
    for x in XS:
        for p in ops:
            x = PRIMS[p](x)
        out.append(x)
    return out


def pub_for(agent):
    k = Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{agent}".encode()).digest())
    return k.public_key().public_bytes(serialization.Encoding.Raw,
                                       serialization.PublicFormat.Raw).hex()


def main(bdir: Path) -> int:
    checks = []

    def ck(name, ok):
        checks.append((name, bool(ok)))

    man = json.loads((bdir / "E420M_MANIFEST.json").read_text())
    sig = man.pop("signature")
    body = canon(man)
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(sig), body)
        ck("manifest signature", True)
    except Exception:
        ck("manifest signature", False)
    ck("merkle root", all(sha((bdir / n).read_bytes()) == h for n, h in man["files"].items()))
    for n in ("E420M_RUN_REPORT.json", "E420M_PREREGISTRATION.json", "E420M_PREREGISTRATION_FREEZE.json",
              "SALTS.json", "E420M_SEALED.json", "E420M_MEMORY_EXPORT.json"):
        ck(f"file present: {n}", (bdir / n).exists())

    pre = json.loads((bdir / "E420M_PREREGISTRATION.json").read_text())
    frz = json.loads((bdir / "E420M_PREREGISTRATION_FREEZE.json").read_text())
    ck("prereg freeze hash", sha(canon(pre)) == frz["prereg_sha256"])
    salts_doc = json.loads((bdir / "SALTS.json").read_text())
    ck("salt commitments", all(sha(s.encode()) == c for s, c in
                               zip(salts_doc["salts"], salts_doc["commitments"])))
    rep = json.loads((bdir / "E420M_RUN_REPORT.json").read_text())
    ck("salts match report", rep["salts"] == salts_doc["salts"])
    ck("no model calls", rep.get("model_calls") == 0 and rep.get("api_cost_usd") == 0.0)

    sealed = json.loads((bdir / "E420M_SEALED.json").read_text())
    rates = {}
    ok_rates = True
    for tag, salt in (("primary", rep["salts"][0]), ("replication", rep["salts"][1])):
        rates[tag] = {}
        for arm in ARMS:
            rates[tag][arm] = {}
            for g in (2, 3):
                rows = [r for r in sealed if r["salt"] == tag and r["arm"] == arm and r["gen"] == g]
                if not rows:
                    ok_rates = False
                    continue
                rate = sum(1 for r in rows if r["solved"]) / len(rows)
                rates[tag][arm][f"gen{g}"] = rate
                ok_rates = ok_rates and abs(rate - rep["arms"][tag][arm]["sealed"][f"gen{g}"]["rate"]) < 5e-6
    ck("sealed rates recomputed", ok_rates)

    # hypotheses, recomputed from the rates with the frozen rules
    def rate(tag, arm, g):
        return rates[tag][arm][g]

    calc = {
        "H1": all(rate(t, "DIVERSE_MEMORY", "gen2") - rate(t, "DIVERSE_SILOED", "gen2") >= 0.50
                  for t in ("primary", "replication")),
        "H2": all(rate(t, "DIVERSE_MEMORY", g) >= 0.90 * rate(t, "HOMOGENEOUS", g)
                  for t in ("primary", "replication") for g in ("gen2", "gen3")),
        "H3": all(rate(t, "DIVERSE_MEMORY", "gen3") >= 0.90 * rate(t, "SOLO", "gen3")
                  for t in ("primary", "replication")),
    }
    got = {k[1]: v["verdict"] for k, v in rep["hypotheses"].items() if k[0] == "H" and k[1:2].isdigit()}
    ck("H1 recomputed", (got.get("1") == "SUPPORTED") == calc["H1"])
    ck("H2 recomputed", (got.get("2") == "SUPPORTED") == calc["H2"])
    ck("H3 recomputed", (got.get("3") == "SUPPORTED") == calc["H3"])

    # memory: signatures, chains, and the real behaviour of every admission
    export = json.loads((bdir / "E420M_MEMORY_EXPORT.json").read_text())
    chain_ok = True
    sig_ok = True
    entries = 0
    false_by = {}
    for key, dbs in export.items():
        tag, arm = key.split("|")
        false_ops = set()
        for _path, rows in dbs.items():
            prev = "0" * 64
            for e in rows:
                entries += 1
                payload = {"tenant": e["tenant"], "seq": e["seq"], "agent": e["agent"],
                           "kind": e["kind"], "key": e["key"], "value": e["value"],
                           "prev": e["prev"], "created_at": e["created_at"]}
                b = canon(payload)
                if e["prev"] != prev or sha(bytes.fromhex(e["sig"]) + b) != e["hash"]:
                    chain_ok = False
                try:
                    Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub_for(e["agent"]))).verify(
                        bytes.fromhex(e["sig"]), b)
                except Exception:
                    sig_ok = False
                prev = e["hash"]
                v = e["value"]
                if e["kind"] == "admission" and "claimed_beh" in v:
                    if list(beh(v["ops"])) != list(v["claimed_beh"]):
                        false_ops.add(tuple(v["ops"]))
        false_by[(tag, arm)] = len(false_ops)
    ck("memory signatures", sig_ok)
    ck("memory chains", chain_ok)
    ck("memory entries exported", entries > 0)
    for tag in ("primary", "replication"):
        ck(f"H4 {tag}: unverified admits the lie", false_by[(tag, "UNVERIFIED")] > 0)
        ck(f"H4 {tag}: verified arms clean",
           all(false_by[(tag, a)] == 0
               for a in ("DIVERSE_MEMORY", "HOMOGENEOUS", "SOLO", "DIVERSE_SILOED")))
        ck(f"H4 {tag}: report agrees",
           bool(rep["arms"][tag]["UNVERIFIED"]["sealed"]["false_admitted"]) ==
           (false_by[(tag, "UNVERIFIED")] > 0))

    h4 = all(false_by[(t, "UNVERIFIED")] > 0 and
             all(false_by[(t, a)] == 0 for a in ("DIVERSE_MEMORY", "HOMOGENEOUS", "SOLO", "DIVERSE_SILOED"))
             for t in ("primary", "replication"))
    ck("H4 recomputed", (rep["hypotheses"]["H4_unverified_memory_admits_the_lie"]["verdict"] == "SUPPORTED") == h4)

    h5 = all(rep["arms"][t][a]["memory"]["chain_ok"] and
             rep["arms"][t][a]["memory"]["cross_tenant_refused"] and
             rep["arms"][t][a]["memory"]["authority_from_memory_refused"]
             for t in ("primary", "replication") for a in ARMS)
    ck("H5 recomputed", (rep["hypotheses"]["H5_integrity"]["verdict"] == "SUPPORTED") == h5)
    all_sup = all(v["verdict"] == "SUPPORTED" for k, v in rep["hypotheses"].items() if k != "H6_replication")
    ck("H6 replication recomputed", (rep["hypotheses"]["H6_replication"]["verdict"] == "SUPPORTED") == all_sup)
    expected = ("DIVISION_OF_LABOUR_SUPPORTED" if all_sup else
                "PARTIAL" if sum(1 for k, v in rep["hypotheses"].items()
                                 if k != "H6_replication" and v["verdict"] == "SUPPORTED") >= 4
                else "NOT_SUPPORTED")
    ck("verdict rule", rep["verdict"] == expected)
    ck("no engine source in bundle", not any((bdir / n).name in ("domain.py", "run.py", "worker.py", "memory.py")
                                             for n in man["files"]))

    ok = sum(1 for _, o in checks if o)
    for n, o in checks:
        print(("PASS " if o else "FAIL ") + n)
    print(f"E420M VERIFIER: {ok}/{len(checks)} PASS")
    return 0 if ok == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
