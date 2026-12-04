#!/usr/bin/env python3
"""Standalone verifier for the RL2D-P bundle. Imports no CAIN code."""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
import statistics
import sys
from pathlib import Path

NF = 8
ROWS = list(itertools.product([0, 1], repeat=NF))
SAMPLE = 32
N = 192
SESOI = 0.15
SALTS = ("c3" * 32, "d4" * 32)
FAMILIES = ("F1", "F2", "F3")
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


def best(masks, tgt, nbits):
    ors = [0] * (1 << len(masks))
    bv = -1
    for m in range(1, 1 << len(masks)):
        low = m & -m
        k = low.bit_length() - 1
        v = ors[m ^ low] | masks[k]
        ors[m] = v
        a = nbits - (v ^ tgt).bit_count()
        if a > bv:
            bv = a
    return bv / nbits


def world(salt, fam, w):
    seed = hashlib.sha256(f"{salt}:{fam}:{w}".encode()).hexdigest()
    rnd = random.Random(bytes.fromhex(seed))
    a, b = rnd.sample(range(NF), 2)
    rest = [x for x in range(NF) if x not in (a, b)]
    if fam == "F3":
        c, d, e = rnd.sample(rest, 3)
    else:
        c, d = rnd.sample(rest, 2)
        e = None
    tkey = tuple(sorted((a, b)))
    y = []
    for r in ROWS:
        v = r[a] ^ r[b]
        if fam == "F2":
            v = v or (r[c] and r[d])
        elif fam == "F3":
            v = v or r[c] or r[d] or r[e]
        else:
            v = v or r[c] or r[d]
        y.append(1 if v else 0)
    tgt = sum(1 << i for i, v in enumerate(y) if v)
    lit = [sum(1 << i for i, r in enumerate(ROWS) if r[k]) for k in range(NF)]
    pairs = list(itertools.combinations(range(NF), 2))
    xor = {p: sum(1 << i for i, r in enumerate(ROWS) if r[p[0]] ^ r[p[1]]) for p in pairs}
    idx = rnd.sample(range(256), SAMPLE)
    st = sum(1 << k for k, r in enumerate(idx) if y[r])
    slit = [sum(1 << k for k in range(SAMPLE) if ROWS[idx[k]][k2]) for k2 in range(NF)]
    sx = {p: sum(1 << k for k in range(SAMPLE) if ROWS[idx[k]][p[0]] ^ ROWS[idx[k]][p[1]]) for p in pairs}
    extra = []
    if fam == "F2":
        extra = [sum(1 << i for i, r in enumerate(ROWS) if r[c] and r[d])]
    elif fam == "F3":
        extra = [lit[c], lit[d], lit[e]]
    none = best(lit, tgt, 256) >= 0.999
    oracle = best(lit + [xor[tkey]] + extra, tgt, 256) >= 0.999
    old = max(pairs, key=lambda p: (sx[p] & st).bit_count())
    old_solved = best(lit + [xor[old]] + extra, tgt, 256) >= 0.999
    cand = [p for p in pairs if sx[p] & st]
    jp, jfit = None, -1.0
    for p in cand:
        f = best(slit + [sx[p]], st, SAMPLE)
        if f > jfit:
            jfit, jp = f, p
    if jp is None:
        jp = old
    joint_solved = best(lit + [xor[jp]] + extra, tgt, 256) >= 0.999
    return {"none": none, "old_solved": old_solved, "joint_solved": joint_solved, "oracle": oracle}


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    man = json.loads((root / "MANIFEST.json").read_text())
    checks = []

    def ck(n, ok, d=""):
        checks.append({"check": n, "ok": bool(ok), "detail": d})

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
    rep = json.loads((root / "RL2P_RUN_REPORT.json").read_text())
    ck("report.status_line", rep.get("status_line") == STATUS)
    ck("report.model_calls_zero", rep.get("model_calls") == 0)

    solved = {"none": 0, "old": 0, "joint": 0, "oracle": 0}
    dnone, dold = [], []
    total = 0
    for salt in SALTS:
        for fam in FAMILIES:
            for w in range(N):
                d = world(salt, fam, w)
                if not d["oracle"]:
                    continue
                total += 1
                solved["none"] += int(d["none"])
                solved["old"] += int(d["old_solved"])
                solved["joint"] += int(d["joint_solved"])
                solved["oracle"] += 1
                dnone.append(int(d["joint_solved"]) - int(d["none"]))
                dold.append(int(d["joint_solved"]) - int(d["old_solved"]))
    mean = sum(dnone) / total
    mde = 2.802 * statistics.stdev(dnone) / math.sqrt(total) if total > 1 else 0
    ck("overall.recomputed", abs(rep["overall"]["mean_joint_minus_none"] - mean) <= 1e-6
       and abs(rep["overall"]["mde"] - mde) <= 1e-6, f"{mean:.6f} {mde:.6f}")
    ck("solved.recomputed", rep["overall"]["solved"] == solved, str(solved))
    H = rep["hypotheses"]
    ck("H1.recomputed", (mean >= SESOI and mde < SESOI) == H["H1_original_confirmed"]["supported"])
    ck("H2.recomputed", (sum(dold) / total > 0.01) == H["H2_joint_beats_score_one"]["supported"])
    ck("verdict", (rep["verdict"] == "RL2D_POWERED_REPLICATED") == all(v["supported"] for v in H.values()))
    ok = all(c["ok"] for c in checks)
    print(json.dumps({"ok": ok, "checks_passed": sum(1 for c in checks if c["ok"]),
                      "checks_total": len(checks), "checks": checks}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
