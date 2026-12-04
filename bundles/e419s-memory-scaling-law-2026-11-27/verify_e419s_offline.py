#!/usr/bin/env python3
"""E419-S standalone auditor (imports no CAIN code).

Re-derives the sealed tasks from the revealed salts, re-executes the sealed endpoint from each arm's
stored final library, recomputes every hypothesis and the verdict, and re-verifies the exported
memory chain and the signed manifest.
"""
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

MOD = 1009
XS = [0, 1, 2, 3, 4, 5]
PRIMS = [lambda x: (x + 1) % MOD, lambda x: (x + 7) % MOD, lambda x: (x * 2) % MOD,
         lambda x: (x * x) % MOD, lambda x: (x * x * x + 1) % MOD, lambda x: (-x) % MOD]
TENANT = "cain42-e419s"
SEED = "e419s"
PAIRS = [(a, b) for a in range(6) for b in range(6)]
QUADS = list(itertools.product(range(6), repeat=4))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def beh(ops):
    b = list(XS)
    for i in ops:
        b = [PRIMS[i](x) for x in b]
    return tuple(b)


def apply_step(step, b, lib):
    ops = [step[1]] if step[0] == "p" else list(lib[step[1]]["ops"])
    out = list(b)
    for i in ops:
        out = [PRIMS[i](x) for x in out]
    return tuple(out)


def solve(target, lib, depth=2):
    steps = [("m", k) for k in sorted(lib)] + [("p", i) for i in range(6)]
    ident = tuple(XS)
    if target == ident:
        return []
    seen = {ident}
    cur = [(ident, [])]
    for _ in range(depth):
        nxt = []
        for b, prog in cur:
            for s in steps:
                nb = apply_step(s, b, lib)
                if nb in seen:
                    continue
                if nb == target:
                    return prog + [s]
                seen.add(nb)
                nxt.append((nb, prog + [s]))
        cur = nxt
        if not cur:
            break
    return None


def true_ops(prog, lib):
    out = []
    for s in prog:
        out.extend([s[1]] if s[0] == "p" else list(lib[s[1]]["ops"]))
    return out


def rng(*parts):
    return random.Random(int(hashlib.sha256(canon(list(parts))).hexdigest()[:16], 16))


def sealed_tasks(salt):
    r = rng(salt, "sealed4")
    return [list(t) for t in r.sample(QUADS, 40)]


def measure(lib, tasks4, trusting):
    solved = 0
    for ops in tasks4:
        prog = solve(beh(ops), lib)
        if prog is not None and list(beh(true_ops(prog, lib))) == list(beh(ops)):
            solved += 1
    probe_false = 0
    if trusting:
        for p in PAIRS:
            target = list(beh(p))
            hit = next((k for k in sorted(lib) if list(lib[k].get("claimed", lib[k]["beh"])) == target), None)
            if hit and list(beh(lib[hit]["ops"])) != target:
                probe_false += 1
    return solved, probe_false


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    rep = json.loads((d / "E419S_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())
    checks = []

    def ck(n, ok):
        checks.append((n, bool(ok)))

    ck("schema", rep.get("schema") == "cain42.e419s.run.v1")
    ck("status", rep.get("status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("salts", rep["salt_commitment"] == {k: sha(v.encode()) for k, v in salts.items()})
    prep = d / "E419S_PREREGISTRATION.json"
    frzp = d / "E419S_PREREGISTRATION_FREEZE.json"
    if prep.exists() and frzp.exists():
        frz = json.loads(frzp.read_text())
        ck("prereg hash", sha(prep.read_bytes()) == frz["preregistration_sha256"])
        ck("salts frozen", frz["salt_commitments"] == rep["salt_commitment"])
        ck("engine committed", bool(frz.get("engine_sha256")))

    # memory chain (the primary SHARED_16 arm)
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
    agents = rep["design"]["agents"] + ["mallory"]
    pubs = {}
    for a in agents:
        k = Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{a}".encode()).digest())
        pubs[a] = k.public_key().public_bytes_raw().hex()
    entries = rep["raw"]["entries"]
    prev, bad = "", []
    for e in entries:
        payload = {k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev",
                                     "created_at", "grants_authority", "executable")}
        body = canon(payload)
        ok = e["prev"] == prev and e["tenant"] == TENANT
        ok = ok and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
        if ok:
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubs[e["agent"]])).verify(
                    bytes.fromhex(e["sig"]), body)
            except Exception:
                ok = False
        if not ok:
            bad.append(e["seq"])
        prev = e["hash"]
    ck("chain valid", not bad)
    ck("no authority from memory", all(e.get("grants_authority") is False and e.get("executable") is False
                                       for e in entries))

    # sealed re-execution from the revealed salts
    t1, t2 = sealed_tasks(salts["salt1"]), sealed_tasks(salts["salt2"])
    arms = rep["arms"]
    rec = {}
    for key, arm in arms.items():
        for sn, tasks in (("salt1", t1), ("salt2", t2)):
            if arm.get("libraries_all"):
                solved = max(measure(lb, tasks, trusting=False)[0]
                             for lb in arm["libraries_all"].values())
            else:
                solved = measure(arm["library"], tasks, trusting=(arm["arm"] == "UNVERIFIED"))[0]
            reported = arm["sealed"][sn]["best"]["solved4"]
            rec[(key, sn)] = solved
            ck(f"sealed {key} {sn}", solved == reported)
    sh16 = rec[("SHARED_16_salt1", "salt1")]
    pr16 = rec[("PRIVATE_16_salt1", "salt1")]
    sh4 = rec[("SHARED_4_salt1", "salt1")]
    pr4 = rec[("PRIVATE_4_salt1", "salt1")]
    solo = rec[("SOLO_1_salt1", "salt1")]
    sh16b = rec[("SHARED_16_salt2", "salt2")]
    pr16b = rec[("PRIVATE_16_salt2", "salt2")]
    solo2 = rec[("SOLO_1_salt2", "salt2")]
    _, pf_unv = measure(arms["UNVERIFIED_16_salt1"]["library"], t1, trusting=True)
    _, pf_sh = measure(arms["SHARED_16_salt1"]["library"], t1, trusting=True)

    rules = {
        "H1_shared_beats_private16": sh16 >= 36 and pr16 <= 24,
        "H2_gap_grows_with_team": (sh16 - pr16) > (sh4 - pr4),
        "H3_memory_not_headcount": solo >= sh16 - 2,
        "H4_governance": (arms["SHARED_16_salt1"]["refused"] >= 3
                          and arms["SHARED_16_salt1"]["integrity"]["chain_valid"]
                          and arms["NODEDUP_16_salt1"]["final_library"] > arms["SHARED_16_salt1"]["final_library"]),
        "H5_unverified_harm": pf_unv >= 3 and pf_sh == 0,
        "H6_replication": sh16b >= 36 and pr16b <= 24,
    }
    ck("hypotheses", all(rep["hypotheses"][k]["verdict"] ==
                         ("SUPPORTED" if v else "NOT_SUPPORTED") for k, v in rules.items()))
    verdict = "GOVERNED_MEMORY_SCALING_LAW_SUPPORTED" if all(rules.values()) else "NOT_SUPPORTED"
    ck("verdict", rep["verdict"] == verdict)
    ck("solo reported", rep["measurements"]["solo"] == {"salt1": solo, "salt2": solo2})
    ck("probe false", rep["measurements"]["unverified_probe_false"] == pf_unv
       and rep["measurements"]["shared_probe_false"] == pf_sh)

    # manifest
    manp = d / "E419S_MANIFEST.json"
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
        ck("engine withheld", not (d / "run.py").exists() and not (d / "worker.py").exists())
        extra = {"PUBLICATION.json", "E419S_OMEGA_SEAL.json", "MANIFEST.json", "MERKLE_ROOT.txt",
                 "E419S_PUBKEY.pem", "E419S_SIGNED_BODY.json", "E419S_VERIFICATION_RESULTS.json",
                 "E419S_TAMPER_RESULTS.json", "E419S_MANIFEST.json"}
        actual = {str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
        ck("no unexpected files", actual <= (set(man["files"]) | extra))

    fails = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks) - len(fails)}/{len(checks)} checks passed")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
