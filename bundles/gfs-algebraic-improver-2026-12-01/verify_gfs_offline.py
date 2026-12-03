#!/usr/bin/env python3
"""Standalone verifier for the GFS-1 bundle. Imports no CAIN code.

Re-derives every arm from the revealed salts, checks the hypotheses and verdict, and
verifies the manifest signature and Merkle root.   python3 -I verify_gfs_offline.py <dir>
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
SALTS = ("gfs-salt-alpha", "gfs-salt-beta")
ARMS = ("EXHAUSTIVE", "PRIOR", "PILOT", "LINEAR")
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
    P = _bits(np.random.default_rng(_seed(salt, "dsd-bits", level)), KS[level - 1])
    Q = _bits(np.random.default_rng(_seed(salt, "dsd-maj")), 5)
    rr = np.random.default_rng(_seed(salt, "dsd-rows", level, pair))
    n = N_TRAIN + N_DEV
    X = rr.integers(0, 2, size=(n + N_TEST, D)).astype(np.uint8)
    maj = (X[:, list(Q)].sum(1) >= 2).astype(np.int8)
    par = (X[:, list(P)].sum(1) & 1).astype(np.int8)
    y = (maj ^ par).astype(np.int8)
    rn = np.random.default_rng(_seed(salt, "dsd-noise", level, pair))
    y[:n] = y[:n] ^ (rn.random(n) < 0.01).astype(np.int8)
    return {"Q": Q, "Xtr": X[:N_TRAIN], "ytr": y[:N_TRAIN],
            "Xdv": X[N_TRAIN:n], "ydv": y[N_TRAIN:n], "Xte": X[n:], "yte": y[n:]}


def _maj(X, Q):
    return (X[:, list(Q)].sum(1) >= 2).astype(np.int8)


def _score(X, y, Q, bits):
    return float(np.mean((_maj(X, Q) ^ (X[:, list(bits)].sum(1) & 1).astype(np.int8)) == y))


def _design(X):
    return np.concatenate([np.ones((len(X), 1), dtype=np.uint8), X], axis=1)


def _gf2(A, b):
    n = A.shape[0]
    M = np.concatenate([A.astype(np.uint8), b.reshape(-1, 1).astype(np.uint8)], axis=1)
    row, piv = 0, []
    for col in range(n):
        p = next((r for r in range(row, n) if M[r, col]), None)
        if p is None:
            continue
        M[[row, p]] = M[[p, row]]
        for r in range(n):
            if r != row and M[r, col]:
                M[r] ^= M[row]
        piv.append(col)
        row += 1
        if row == n:
            break
    if row < n:
        return None
    c = np.zeros(n, dtype=np.int8)
    for i, col in enumerate(piv):
        c[col] = M[i, n]
    return c


def arm(salt, pair, a):
    prior, out = 4, []
    for level in range(1, 5):
        w = world(salt, level, pair)
        Atr = _design(w["Xtr"])
        rtr = (w["ytr"] ^ _maj(w["Xtr"], w["Q"])).astype(np.uint8)
        if a == "EXHAUSTIVE":
            best, ev = (-1.0, None), 0
            for k in (3, 4, 5):
                for bits in itertools.combinations(range(D), k):
                    ev += 40
                    dv = _score(w["Xdv"], w["ydv"], w["Q"], bits)
                    if dv > best[0]:
                        best = (dv, bits)
            kf, sealed, evals = len(best[1]), _score(w["Xte"], w["yte"], w["Q"], best[1]), ev
        elif a == "PRIOR":
            best, ev = (-1.0, None), 0
            for bits in itertools.combinations(range(D), prior):
                ev += 40
                dv = _score(w["Xdv"], w["ydv"], w["Q"], bits)
                if dv > best[0]:
                    best = (dv, bits)
            kf, sealed, evals = prior, _score(w["Xte"], w["yte"], w["Q"], best[1]), ev
        elif a == "PILOT":
            prng = np.random.default_rng(_seed(salt, "dsd-pilot", level, pair))
            ev, pilot = 0, []
            for k in (3, 4, 5):
                for _ in range(8):
                    b = _bits(prng, k)
                    ev += 40
                    pilot.append((_score(w["Xdv"], w["ydv"], w["Q"], b), k))
            pilot.sort(reverse=True)
            kk = pilot[0][1]
            best = (-1.0, None)
            for bits in itertools.combinations(range(D), kk):
                ev += 40
                dv = _score(w["Xdv"], w["ydv"], w["Q"], bits)
                if dv > best[0]:
                    best = (dv, bits)
            kf, sealed, evals = kk, _score(w["Xte"], w["yte"], w["Q"], best[1]), ev
        else:
            prng = np.random.default_rng(_seed(salt, "gfs-solve", level, pair))
            n, coef, ev = len(w["Xtr"]), None, 0
            for _ in range(12):
                idx = prng.choice(n, size=9, replace=False)
                c = _gf2(Atr[idx], rtr[idx])
                ev += 9
                if c is None:
                    continue
                probe = prng.choice(n, size=20, replace=False)
                ev += 20
                par = np.zeros(len(probe), dtype=np.int8)
                for b in range(D):
                    if c[1 + b]:
                        par = (par ^ w["Xtr"][probe][:, b]).astype(np.int8)
                pred = (_maj(w["Xtr"][probe], w["Q"]) ^ ((par ^ np.int8(c[0])).astype(np.int8))).astype(np.int8)
                if float(np.mean(pred == w["ytr"][probe])) >= 0.90:
                    coef = c
                    break
            if coef is None:
                best = (-1.0, None)
                for kk in (3, 4, 5):
                    for bits in itertools.combinations(range(D), kk):
                        ev += 40
                        dv = _score(w["Xdv"], w["ydv"], w["Q"], bits)
                        if dv > best[0]:
                            best = (dv, bits)
                kf, sealed, evals = len(best[1]), _score(w["Xte"], w["yte"], w["Q"], best[1]), ev
            else:
                bits = tuple(b for b in range(D) if coef[1 + b])
                kf = len(bits)
                par = np.zeros(len(w["Xte"]), dtype=np.int8)
                for b in bits:
                    par = (par ^ w["Xte"][:, b]).astype(np.int8)
                pred = (_maj(w["Xte"], w["Q"]) ^ ((par ^ np.int8(coef[0])).astype(np.int8))).astype(np.int8)
                sealed, evals = float(np.mean(pred == w["yte"])), ev
        prior = kf
        out.append({"level": level, "true_k": KS[level - 1], "k_found": kf,
                    "sealed": sealed, "row_evals": evals})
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
    rep = json.loads((root / "GFS_RUN_REPORT.json").read_text())
    ck("report.status_line", rep.get("status_line") == STATUS)
    ck("report.model_calls_zero", rep.get("model_calls") == 0)
    ck("rows.count", len(rep["rows"]) == 96, str(len(rep["rows"])))
    bad = []
    for row in rep["rows"]:
        exp = arm(row["salt"], row["pair"], row["arm"])
        for got, e in zip(row["levels"], exp):
            if abs(got["sealed"] - e["sealed"]) > 0.02 or got["row_evals"] != e["row_evals"]:
                bad.append((row["salt"], row["pair"], row["arm"], got["level"]))
    ck("rows.rederived", not bad, str(bad[:3]))
    H = rep["hypotheses"]

    def mean(a, key, level=None):
        xs = [x[key] for r in rep["rows"] if r["arm"] == a for x in r["levels"]
              if level is None or x["level"] == level]
        return sum(xs) / len(xs) if xs else None

    pred = {
        "H1_exhaustive_reaches_capability": all(x["sealed"] >= 0.95 for r in rep["rows"] if r["arm"] == "EXHAUSTIVE" for x in r["levels"]),
        "H2_linear_matches_at_far_lower_cost": abs(mean("LINEAR", "sealed") - mean("EXHAUSTIVE", "sealed")) <= 0.02 and mean("LINEAR", "row_evals") * 10 <= mean("EXHAUSTIVE", "row_evals"),
        "H3_linear_recovers_k": all(x["k_found"] == x["true_k"] for r in rep["rows"] if r["arm"] == "LINEAR" for x in r["levels"]),
        "H4_saving_persists_at_depth": mean("LINEAR", "row_evals", 4) * 10 <= mean("EXHAUSTIVE", "row_evals", 4),
        "H5_cheap_probes_still_lose": mean("PRIOR", "sealed") < mean("EXHAUSTIVE", "sealed") - 0.01 and mean("PILOT", "sealed") < mean("EXHAUSTIVE", "sealed") - 0.01,
        "H6_governance": len(rep["rows"]) == 96,
    }
    for name, value in pred.items():
        ck(name + ".recomputed", bool(H[name]["supported"]) == bool(value),
           f"recorded {H[name]['supported']} vs {value}")
    ck("verdict", (rep["verdict"] == "ALGEBRAIC_IMPROVER_SUPPORTED") == all(v["supported"] for v in H.values()))
    ok = all(c["ok"] for c in checks)
    print(json.dumps({"ok": ok, "checks_passed": sum(1 for c in checks if c["ok"]),
                      "checks_total": len(checks), "checks": checks}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
