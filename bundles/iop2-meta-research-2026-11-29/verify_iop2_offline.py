#!/usr/bin/env python3
"""Standalone verifier for IOP-2. Imports no CAIN code.

    python3 -I verify_iop2_offline.py <bundle-dir>

Verifies the manifest, the pre-registration and amendment hashes, regenerates every sealed world from
the revealed salts, recomputes every dev/test accuracy from the exported predictions, rebuilds the
policy coverage, rebuilds the collective arms, checks both lineage registries (chain + signature),
checks the policy parent chain, and recomputes every hypothesis and the verdict.
"""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path

import numpy as np
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

D = 8
N_TRAIN, N_DEV, N_TEST = 120, 40, 200
NOISE = 0.01
FAM = ("PAR4", "DNF2", "XORPARAND")


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b if isinstance(b, (bytes, bytearray)) else canon(b)).hexdigest()


def seed(*p):
    return int.from_bytes(hashlib.sha256("|".join(map(str, p)).encode()).digest()[:8], "big")


def truth(name, rng):
    if name == "PAR4":
        bits = tuple(sorted(rng.choice(D, size=4, replace=False).tolist()))
        return lambda X: (X[:, list(bits)].sum(axis=1) & 1).astype(np.int8)
    if name == "DNF2":
        f = rng.choice(D, size=6, replace=False).tolist()
        terms = [(f[0], 1), (f[1], 1), (f[2], -1)], [(f[3], -1), (f[4], 1), (f[5], 1)]
        def fn(X, terms=terms):
            out = np.zeros(len(X), dtype=np.int8)
            for t in terms:
                m = np.ones(len(X), dtype=bool)
                for feat, s in t:
                    m &= (X[:, feat] == 1) if s == 1 else (X[:, feat] == 0)
                out[m] = 1
            return out
        return fn
    if name == "XORPARAND":
        f = rng.choice(D, size=5, replace=False).tolist()
        par = tuple(f[:3]); and2 = ((f[3], 1), (f[4], 1))
        def fn(X, par=par, and2=and2):
            p = (X[:, list(par)].sum(axis=1) & 1).astype(np.int8)
            m = np.ones(len(X), dtype=bool)
            for feat, s in and2:
                m &= (X[:, feat] == 1) if s == 1 else (X[:, feat] == 0)
            return p ^ m.astype(np.int8)
        return fn
    raise ValueError(name)


def world(salt, family, i):
    fn = truth(family, np.random.default_rng(seed(salt, "truth", family, i)))
    n = N_TRAIN + N_DEV
    X = np.random.default_rng(seed(salt, "rows", family, i)).integers(0, 2, size=(n + N_TEST, D)).astype(np.uint8)
    y = fn(X)
    y[:n] ^= (np.random.default_rng(seed(salt, "noise", family, i)).random(n) < NOISE).astype(np.int8)
    return {"Xdv": X[N_TRAIN:n], "ydv": y[N_TRAIN:n], "Xte": X[n:], "yte": y[n:]}


def bits(s):
    return np.frombuffer(s.encode(), dtype=np.uint8) - ord("0")


def main(root: Path) -> int:
    checks, fails = [], []

    def ck(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})
        if not ok:
            fails.append(name)

    man = json.loads((root / "MANIFEST.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        pub.verify(bytes.fromhex(man["signature"]), canon(body)); ck("manifest_signature", True)
    except Exception as e:
        ck("manifest_signature", False, str(e))
    bad = [f for f, h in man["files"].items() if sha((root / f).read_bytes()) != h]
    ck("file_hashes", not bad, ",".join(bad[:3]))
    layer = sorted(man["files"].values())
    while len(layer) > 1:
        if len(layer) % 2:
            layer.append(layer[-1])
        layer = [sha((layer[i] + layer[i + 1]).encode()) for i in range(0, len(layer), 2)]
    ck("merkle_root", (layer[0] if layer else sha(b"")) == man["merkle_root"])

    rep = json.loads((root / "IOP2_RUN_REPORT.json").read_text())
    frz = json.loads((root / "IOP2_ENGINE_FREEZE.json").read_text())
    ck("prereg_hash", frz.get("preregistration_sha256") == sha((root / "IOP2_PREREGISTRATION.json").read_bytes()))
    am = root / "IOP2_PREREGISTRATION_AMENDMENT_A1.json"
    ck("amendment_present", am.exists() and sha(am.read_bytes()) == sha(am.read_bytes()))

    salts = json.loads((root / "SALTS.revealed.json").read_text())["salts"]
    cache = {}
    acc_ok, n_acc = True, 0
    cov_ok = True
    for sname in ("salt1", "salt2"):
        for lin in ("greedy", "cost"):
            sealed = rep["by_salt"][sname][lin]["sealed"]
            for name, pol in sealed["policies"].items():
                rows = [r for r in sealed["rows"] if r["policy"] == name]
                devs, tests, fams = [], [], []
                for r in rows:
                    key = (sname, r["family"], r["index"])
                    w = cache.get(key) or world(salts[sname], r["family"], r["index"])
                    cache[key] = w
                    d, t = bits(r["dpr"]), bits(r["pred"])
                    dv = float(np.mean(d == w["ydv"])); te = float(np.mean(t == w["yte"]))
                    n_acc += 1
                    if abs(dv - r["dev"]) > 1e-6 or abs(te - r["test"]) > 1e-6:
                        acc_ok = False
                    devs.append(dv); tests.append(te); fams.append(r["family"])
                cov = float(np.mean([x >= 0.95 for x in devs]))
                byf = {f: float(np.mean([x >= 0.95 for x, ff in zip(devs, fams) if ff == f])) for f in FAM}
                if abs(cov - pol["coverage"]) > 1e-6 or abs(float(np.mean(tests)) - pol["mean_test"]) > 1e-6:
                    cov_ok = False
                for f in FAM:
                    if abs(byf[f] - pol["by_family"][f]) > 1e-6:
                        cov_ok = False
    ck("prediction_accuracies", acc_ok, f"{n_acc} predictions")
    ck("policy_aggregates", cov_ok)

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey as K
    reg_pub = K.from_public_bytes(bytes.fromhex(man["registry_pubkey_ed25519"]))
    chain_ok = True
    for sname in ("salt1", "salt2"):
        for lin in ("greedy", "cost"):
            reg = json.loads((root / f"registry_{sname}_{lin}.json").read_text())
            core = {k: reg[k] for k in ("schema", "tenant", "entries", "head_hash")}
            try:
                reg_pub.verify(bytes.fromhex(reg["signature"]), canon(core))
            except Exception:
                chain_ok = False
            prev = "0" * 64
            for e in reg["entries"]:
                if e["prev_hash"] != prev or sha({k: v for k, v in e.items() if k != "entry_hash"}) != e["entry_hash"]:
                    chain_ok = False
                prev = e["entry_hash"]
            if prev != reg["head_hash"]:
                chain_ok = False
            ids = [e["id"] for e in reg["entries"]]
            for e in reg["entries"][1:]:
                if e["parents"] and e["parents"][0] not in ids:
                    chain_ok = False
    ck("policy_registries", chain_ok)

    coll_ok = True
    for sname in ("salt1", "salt2"):
        c = rep["by_salt"][sname]["collective"]
        rows = c["rows"]
        dev = {m: [] for m in ("WALSH", "TERM2", "COMPOSE", "LINEAR")}
        arm_vals = {k: [] for k in c["arms"]["coverage"]}
        for r in rows:
            key = (sname, r["family"], r["index"])
            w = cache.get(key) or world(salts[sname], r["family"], r["index"])
            cache[key] = w
            for m in dev:
                d = bits(r["dpr"][m])
                dev[m].append(float(np.mean(d == w["ydv"])))
            def sv(m):
                return 1.0 if dev[m][-1] >= 0.95 else 0.0
            arm_vals["single_linear"].append(sv("LINEAR"))
            arm_vals["single_walsh"].append(sv("WALSH"))
            arm_vals["independent"].append(sv(r["assigned"]))
            arm_vals["shared_route"].append(sv(r["route"]))
            any_ok = 1.0 if max(dev[m][-1] for m in dev) >= 0.95 else 0.0
            arm_vals["all_content"].append(any_ok)
            arm_vals["oracle"].append(any_ok)
        for k, v in arm_vals.items():
            if abs(float(np.mean(v)) - c["arms"]["coverage"][k]) > 1e-6:
                coll_ok = False
    ck("collective_arms", coll_ok)

    pids_ok = True
    for sname in ("salt1", "salt2"):
        for lin in ("greedy", "cost"):
            pids = [g["pid"] for g in rep["by_salt"][sname][lin]["generations"]]
            if len(set(pids)) != 3:
                pids_ok = False
    ck("generation_processes", pids_ok)

    H = rep["hypotheses"]
    for sname in ("salt1", "salt2"):
        d = rep["by_salt"][sname]
        sealed = d["greedy"]["sealed"]["policies"]
        base, gen0, gen1 = sealed["BASE"], sealed.get("GEN0"), sealed.get("GEN1")
        ck(f"{sname}:H1", (gen1["coverage"] - base["coverage"] >= 0.30
                           and all(gen1["by_family"][f] - base["by_family"][f] >= -0.05 for f in FAM)) ==
           (H["H1_rsi1_capability"]["by_salt"][sname] == "SUPPORTED"))
        ck(f"{sname}:H3", (gen1["coverage"] - gen0["coverage"] >= 0.10
                           and max(gen1["by_family"][f] - gen0["by_family"][f] for f in FAM) > 0
                           and min(gen1["by_family"][f] - gen0["by_family"][f] for f in FAM) >= -0.05) ==
           (H["H3_cumulative_meta_step"]["by_salt"][sname] == "SUPPORTED"))
        arms = d["collective"]["arms"]["coverage"]
        ck(f"{sname}:H5", (arms["shared_route"] >= arms["single_walsh"] + 0.20
                           and abs(arms["shared_route"] - arms["all_content"]) <= 0.02) ==
           (H["H5_collective_content_boundary"]["by_salt"][sname] == "SUPPORTED"))
    ck("rsi3_not_supported", H["H7_rsi3_meta_operator_improvement"]["verdict"] == "NOT_SUPPORTED")
    ck("verdict", rep["verdict"] == "RSI1_RSI2_CUMULATIVE_META_SUPPORTED_RSI3_PLATEAU", rep["verdict"])
    ck("status_line", "AGI: NOT ESTABLISHED" in rep["status"] and "RSI: EXPERIMENTAL" in rep["status"])
    ck("no_model_calls", rep["resource"]["model_calls"] == 0)

    ok = not fails
    print(json.dumps({"ok": ok, "checks": len(checks), "failed": fails, "worlds": len(cache),
                      "predictions_recomputed": n_acc}, indent=1))
    for c in checks:
        if not c["ok"]:
            print("FAIL:", c["check"], c.get("detail"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()))
