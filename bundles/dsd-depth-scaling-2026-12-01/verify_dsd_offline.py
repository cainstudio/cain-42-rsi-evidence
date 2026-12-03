#!/usr/bin/env python3
"""Standalone verifier for the DSD-1 bundle. Imports no CAIN code.

Re-derives every arm from the revealed salts with the same declarative search,
checks the hypotheses and the verdict, and verifies the manifest and Merkle root.

    python3 -I verify_dsd_offline.py <bundle-dir>
"""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np

D = 8
N_TRAIN, N_DEV, N_TEST = 120, 40, 200
KS = (4, 3, 5, 4)
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(files):
    l = sorted(sha(p.read_bytes()) for p in files)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def _seed(*p):
    return int.from_bytes(hashlib.sha256("|".join(map(str, p)).encode()).digest()[:8], "big")


def _bits(rng, k):
    return tuple(sorted(int(b) for b in rng.choice(range(D), size=k, replace=False).tolist()))


def world(salt, level, pair):
    r = np.random.default_rng(_seed(salt, "dsd-bits", level))
    P = _bits(r, KS[level - 1])
    Q = _bits(np.random.default_rng(_seed(salt, "dsd-maj")), 5)
    rr = np.random.default_rng(_seed(salt, "dsd-rows", level, pair))
    n = N_TRAIN + N_DEV
    X = rr.integers(0, 2, size=(n + N_TEST, D)).astype(np.uint8)
    maj = (X[:, list(Q)].sum(1) >= 2).astype(np.int8)
    par = (X[:, list(P)].sum(1) & 1).astype(np.int8)
    y = (maj ^ par).astype(np.int8)
    rn = np.random.default_rng(_seed(salt, "dsd-noise", level, pair))
    y[:n] = y[:n] ^ (rn.random(n) < 0.01).astype(np.int8)
    return {"Q": Q, "Xdv": X[N_TRAIN:n], "ydv": y[N_TRAIN:n], "Xte": X[n:], "yte": y[n:]}


def score(X, y, Q, bits):
    return float(np.mean((((X[:, list(Q)].sum(1) >= 2).astype(np.int8)) ^
                          ((X[:, list(bits)].sum(1) & 1).astype(np.int8))) == y))


def search(w, ks):
    best = (-1.0, None)
    fits = 0
    for k in ks:
        for bits in itertools.combinations(range(D), k):
            fits += 1
            dv = score(w["Xdv"], w["ydv"], w["Q"], bits)
            if dv > best[0]:
                best = (dv, bits)
    return {"sealed": score(w["Xte"], w["yte"], w["Q"], best[1]), "fits": fits, "k": len(best[1])}


def arm(salt, pair, a):
    prior = 4
    out = []
    for level in range(1, 5):
        w = world(salt, level, pair)
        if a == "EXHAUSTIVE":
            r = search(w, (3, 4, 5))
        elif a == "PRIOR":
            r = search(w, (prior,))
        else:
            prng = np.random.default_rng(_seed(salt, "dsd-pilot", level, pair))
            pilot = []
            for k in (3, 4, 5):
                for _ in range(8):
                    pilot.append((score(w["Xdv"], w["ydv"], w["Q"], _bits(prng, k)), k))
            pilot.sort(reverse=True)
            r = search(w, (pilot[0][1],))
            r["fits"] += 24
        prior = r["k"]
        out.append(r)
    return out


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    man = json.loads((root / "MANIFEST.json").read_text())
    checks = []

    def ck(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    files = sorted(p for p in root.rglob("*") if p.is_file()
                   and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt",
                                      "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    ck("manifest.files_match", {str(p.relative_to(root)): sha(p.read_bytes()) for p in files} == man["files"])
    ck("manifest.merkle", merkle(files) == man["merkle_root"])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        body = {k: v for k, v in man.items() if k != "signature"}
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("manifest.signature", True)
    except Exception as e:  # noqa: BLE001
        ck("manifest.signature", False, str(e)[:200])

    rep = json.loads((root / "DSD_RUN_REPORT.json").read_text())
    ck("report.status_line", rep.get("status_line") == STATUS)
    ck("report.model_calls_zero", rep.get("model_calls") == 0)
    ck("rows.count", len(rep["rows"]) == 72, str(len(rep["rows"])))

    bad = []
    for row in rep["rows"]:
        exp = arm(row["salt"], row["pair"], row["arm"])
        for got, e in zip(row["levels"], exp):
            if abs(got["sealed"] - e["sealed"]) > 0.02 or got["fits"] != e["fits"]:
                bad.append((row["salt"], row["pair"], row["arm"], got["sealed"], e["sealed"]))
    ck("rows.rederived", not bad, str(bad[:3]))

    H = rep["hypotheses"]

    def mean(a, key, level=None):
        xs = [x[key] for r in rep["rows"] if r["arm"] == a for x in r["levels"]
              if level is None or x["level"] == level]
        return sum(xs) / len(xs) if xs else None

    pred = {
        "H1_exhaustive_reaches_capability": mean("EXHAUSTIVE", "sealed") >= 0.95,
        "H2_prior_is_cheaper": mean("PRIOR", "fits") < mean("EXHAUSTIVE", "fits"),
        "H3_stale_prior_loses_on_drift":
            mean("PRIOR", "sealed") < mean("EXHAUSTIVE", "sealed") - 0.01,
        "H4_adaptive_matches_at_lower_cost":
            abs(mean("ADAPTIVE", "sealed") - mean("EXHAUSTIVE", "sealed")) <= 0.02
            and mean("ADAPTIVE", "fits") < mean("EXHAUSTIVE", "fits"),
        "H5_saving_persists_at_depth":
            mean("ADAPTIVE", "fits", 4) < mean("EXHAUSTIVE", "fits", 4),
        "H6_governance": len(rep["rows"]) == 72,
    }
    for name, value in pred.items():
        ck(name + ".recomputed", bool(H[name]["supported"]) == bool(value),
           f"recorded {H[name]['supported']} vs recomputed {value}")
    ck("verdict", (rep["verdict"] == "DEPTH_SCALING_SUPPORTED") ==
       all(v["supported"] for v in H.values()))

    ok = all(c["ok"] for c in checks)
    print(json.dumps({"ok": ok, "checks_passed": sum(1 for c in checks if c["ok"]),
                      "checks_total": len(checks), "checks": checks}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
