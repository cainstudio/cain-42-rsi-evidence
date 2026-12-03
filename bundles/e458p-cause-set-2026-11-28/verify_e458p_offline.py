#!/usr/bin/env python3
"""E458-P standalone auditor (imports no CAIN code).

Recomputes every aggregate and hypothesis from the per-world rows, re-verifies the signed memory
chain from the study key derivation, and checks the signed manifest.
"""
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

TENANT = "cain42-e458p"
SEED = "e458p"
WORLDS = 24


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def pub(agent):
    k = Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{agent}".encode()).digest())
    return k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def verify_entries(entries):
    prev, bad = "", 0
    for e in entries:
        payload = {k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev",
                                     "created_at", "grants_authority", "executable")}
        body = canon(payload)
        ok = (e["prev"] == "" or e["prev"] == prev) and e["tenant"] == TENANT
        ok = ok and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
        if ok:
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub(e["agent"]))).verify(
                    bytes.fromhex(e["sig"]), body)
            except Exception:
                ok = False
        if not ok:
            bad += 1
        prev = e["hash"]
    return bad


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    rep = json.loads((d / "E458P_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())
    frz = json.loads((d / "E458P_PREREGISTRATION_FREEZE.json").read_text())
    checks = []

    def ck(n, ok):
        checks.append((n, bool(ok)))

    ck("prereg hash", sha((d / "E458P_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    ck("salt commitment", all(sha(salts[k].encode()) == frz["salt_commitments"][k] for k in ("salt1", "salt2")))
    ck("status", rep["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")

    rows = rep["rows"]
    ck("row count", len(rows) == 2 * WORLDS)
    ok_rows = True
    for r in rows:
        if r["support_size"] != len(r["support"]) or not r["support"]:
            ok_rows = False
        if any(not (0 <= i < 48) for i in r["support"]):
            ok_rows = False
        if r["replay"] is not True or r["minimal"] is not True:
            ok_rows = False
        if not (0.0 <= r["random_reproduction"] <= 1.0):
            ok_rows = False
        if r["verified_winner"] != r["winner"]:
            ok_rows = False
    ck("row consistency", ok_rows)

    for sn in ("salt1", "salt2"):
        sub = [r for r in rows if r["salt"] == sn]
        S = rep["salts"][sn]
        ck(f"{sn} worlds", len(sub) == WORLDS)
        ck(f"{sn} support mean", abs(S["mean_support"] - sum(r["support_size"] for r in sub) / WORLDS) < 1e-9)
        ck(f"{sn} random mean", abs(S["mean_random_reproduction"] - sum(r["random_reproduction"] for r in sub) / WORLDS) < 1e-9)
        ck(f"{sn} spans", S["spans_two_plus"] == sum(1 for r in sub if r["span"] >= 2))
        ck(f"{sn} replay", S["replay_ok"] == sum(1 for r in sub if r["replay"]))
        ck(f"{sn} minimal", S["minimal_ok"] == sum(1 for r in sub if r["minimal"]))
        ck(f"{sn} poison wins", S["poison_wins"] == sum(1 for r in sub if r["poison_winner"] == r["poison_candidate"]))
        ck(f"{sn} poison support", S["poison_in_support"] == sum(1 for r in sub if r["poison_in_support"]))
        ck(f"{sn} poison rejected", S["poison_rejected"] == sum(1 for r in sub if r["poison_rejected"]))
        ck(f"{sn} verified", S["verified_ok"] == sum(1 for r in sub if r["verified_winner"] == r["winner"] and r["poison_rejected"]))

    s1, s2 = rep["salts"]["salt1"], rep["salts"]["salt2"]

    def H1():
        return all(x[k] == WORLDS for x in (s1, s2) for k in ("replay_ok", "minimal_ok"))

    def H2():
        return s1["mean_support"] <= 0.40 * 48 and s2["mean_support"] <= 0.40 * 48

    def H3():
        return s1["mean_random_reproduction"] <= 0.50 and s2["mean_random_reproduction"] <= 0.50

    def H4():
        return s1["spans_two_plus"] >= 0.8 * WORLDS and s2["spans_two_plus"] >= 0.8 * WORLDS

    def H5():
        return (all(x["poison_wins"] >= 0.9 * WORLDS and x["poison_in_support"] >= WORLDS
                    and x["poison_rejected"] == WORLDS and x["verified_ok"] == WORLDS for x in (s1, s2)))

    def H6():
        return all(all(v for k, v in rep["governance"][sn].items() if isinstance(v, bool)) for sn in ("salt1", "salt2"))

    exp = {"H1_sufficient_minimal": H1(), "H2_compression": H2(), "H3_selection": H3(),
           "H4_cross_agent": H4(), "H5_poison": H5(), "H6_governance": H6()}
    for k, v in exp.items():
        ck(k, rep["hypotheses"][k]["verdict"] == ("SUPPORTED" if v else "NOT_SUPPORTED"))
    ck("H7 blocked", rep["hypotheses"]["H7_external_review"]["verdict"] == "BLOCKED")
    expected = "CAUSE_SET_PROVENANCE_SUPPORTED" if all(exp.values()) else "NOT_SUPPORTED"
    ck("verdict", rep["verdict"] == expected)

    entries = rep.get("raw_entries", [])
    ck("memory entries", len(entries) == rep["measurements"]["entries"])
    ck("memory chain", verify_entries(entries) == 0)
    ck("no authority", all(e["grants_authority"] is False and e["executable"] is False for e in entries))
    ck("no model calls", rep["measurements"].get("model_calls") == 0)

    manp = d / "E458P_MANIFEST.json"
    if manp.exists():
        man = json.loads(manp.read_text())
        body = {k: v for k, v in man.items() if k != "signature"}
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
                bytes.fromhex(man["signature"]), canon(body))
            ck("manifest signature", True)
        except Exception:
            ck("manifest signature", False)
        ck("manifest hashes", {k: sha((d / k).read_bytes()) for k in man["files"]} == man["files"])
        leaves = sorted(man["files"].values())
        while len(leaves) > 1:
            if len(leaves) % 2:
                leaves.append(leaves[-1])
            leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
        ck("merkle", leaves[0] == man["merkle_root"])
        ck("engine withheld", not (d / "run.py").exists() and not (d / "domain.py").exists()
           and not (d / "memory.py").exists())
        extra = {"PUBLICATION.json", "E458P_OMEGA_SEAL.json", "MANIFEST.json", "MERKLE_ROOT.txt",
                 "E458P_PUBKEY.pem", "E458P_SIGNED_BODY.json", "E458P_VERIFICATION_RESULTS.json",
                 "E458P_TAMPER_RESULTS.json", "E458P_MANIFEST.json"}
        actual = {str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
        ck("no unexpected files", actual <= (set(man["files"]) | extra))

    fails = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks) - len(fails)}/{len(checks)} checks passed")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
