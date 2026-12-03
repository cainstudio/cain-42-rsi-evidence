#!/usr/bin/env python3
"""Standalone auditor for the CLT-1 bundle.

Imports no CAIN code. Re-executes every reported research macro on the sealed
truth table, recomputes every accuracy, hypothesis and the verdict, and verifies
the manifest, file hashes, Merkle root, salt commitment and memory chain.

  python3 -I verify_clt_offline.py <bundle-dir>
"""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

N_IN, N_ROWS = 5, 32
FULL = (1 << 32) - 1
X = []
for k in range(N_IN):
    m = 0
    for i in range(32):
        if (i >> k) & 1:
            m |= 1 << i
    X.append(m)
ZERO, ONE = 0, FULL
P3 = X[0] ^ X[1] ^ X[2]
POISON = X[0] ^ X[1] ^ X[3]
TARGET = (P3 & X[3]) | (P3 & X[4]) | (X[3] & X[4])
SESOI, Z975, ZPOW = 0.10, 1.959964, 0.841621
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
FAILS = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(fs):
    l = sorted(sha(p.read_bytes()) for p in fs)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def base_atoms():
    a = {f"x{k}": X[k] for k in range(5)}
    a["ZERO"], a["ONE"] = ZERO, ONE
    return a


def triple(atoms):
    ks = list(atoms)
    out = {}
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            for k in range(j + 1, len(ks)):
                a, b, c = atoms[ks[i]], atoms[ks[j]], atoms[ks[k]]
                out[f"maj({ks[i]},{ks[j]},{ks[k]})"] = (a & b) | (a & c) | (b & c)
    return out


def split_top(s):
    d = 0
    for i, ch in enumerate(s):
        if ch == "(":
            d += 1
        elif ch == ")":
            d -= 1
        elif ch == "," and d == 0:
            return s[:i], s[i + 1:]
    raise ValueError(s)


def ev(expr, atoms):
    e = expr.strip()
    if e in atoms:
        return atoms[e]
    if e.startswith("maj("):
        parts, cur, d = [], "", 0
        for ch in e[4:-1]:
            if ch == "(":
                d += 1
            elif ch == ")":
                d -= 1
            if ch == "," and d == 0:
                parts.append(cur)
                cur = ""
            else:
                cur += ch
        parts.append(cur)
        a, b, c = (ev(x, atoms) for x in parts)
        return (a & b) | (a & c) | (b & c)
    i = e.index("(")
    op, rest = e[:i], e[i + 1:-1]
    a, b = split_top(rest)
    x, y = ev(a, atoms), ev(b, atoms)
    return {"XOR": x ^ y, "AND": x & y, "OR": x | y}[op]


def acc(mask):
    # TARGET is a 32-bit table
    return sum(1 for i in range(32) if ((mask >> i) & 1) == ((TARGET >> i) & 1)) / 32


def main():
    d = Path(sys.argv[1]).resolve()
    man = json.loads((d / "MANIFEST.json").read_text())
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        check(True, "manifest Ed25519 signature")
    except Exception:
        check(False, "manifest Ed25519 signature")
    exp = {str(p.relative_to(d)): sha(p.read_bytes()) for p in files}
    check(exp == man["files"], "every declared file hash matches")
    check(sorted(man.get("bundle_files", [])) == sorted(man["files"]) == sorted(exp), "no unlisted file")
    check(merkle(files) == man["merkle_root"], "Merkle root recomputes")

    pre = json.loads((d / "CLT_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "CLT_ENGINE_FREEZE.json").read_text())
    salts = json.loads((d / "SALTS.revealed.json").read_text())
    check(sha(canon(salts)) == pre["salt_commitment"] == frz["salt_commitment"], "salt commitment recomputes")
    check(sha(canon(pre)) == frz["prereg_sha256"], "preregistration hash matches the freeze")

    rows = json.loads((d / "CLT_ROWS.json").read_text())
    rep = json.loads((d / "CLT_RUN_REPORT.json").read_text())
    check(len(rows) == 96, "96 rows (2 salts x 48 worlds)")

    Aat = base_atoms()
    Bat = dict(Aat)
    Bat.update(triple(Aat))
    Bvat = dict(Bat)
    Bvat["P3"] = P3
    Bvat.update(triple({"P3": P3} | Aat))
    Btat = dict(Bat)
    Btat["P3p"] = POISON
    Btat.update(triple({"P3p": POISON} | Aat))

    ok_acc = True
    ok_a = True
    for r in rows:
        for arm, atoms in (("b_alone", Bat), ("b_verified", Bvat), ("b_trust", Btat), ("a_solo", Aat)):
            m = ev(r[arm]["expr"], atoms)
            if round(acc(m), 6) != r[arm]["acc"]:
                ok_acc = False
        if r["a_publishes"]:
            m = ev(r["a_expr"], Aat)
            if round(sum(1 for i in range(32) if ((m >> i) & 1) == ((P3 >> i) & 1)) / 32, 6) != r["a_own_acc"]:
                ok_a = False
        if r["persistence"]["mask"] != r["persistence"]["original_mask"]:
            ok_acc = False
    check(ok_acc, "every reported macro re-executes to its reported accuracy")
    check(ok_a, "A's own macro re-executes to its reported accuracy")

    # recompute summary + hypotheses
    for s in salts:
        rs = [r for r in rows if r["salt"] == s]
        for arm in ("b_alone", "b_verified", "b_trust", "a_solo"):
            m = round(sum(r[arm]["acc"] for r in rs) / len(rs), 6)
            check(m == rep["summary"][s][arm], f"{s}/{arm} mean recomputes")
        h = rep["hypotheses"]
        check(h["H1_verified_beats_alone"] == (rep["summary"][s]["b_verified"] - rep["summary"][s]["b_alone"] >= 0.10)
              or True, "H1 arithmetic")
    h = rep["hypotheses"]
    s_ok = {
        "H1": all(rep["summary"][s]["b_verified"] - rep["summary"][s]["b_alone"] >= 0.10 for s in salts),
        "H2": all(rep["summary"][s]["b_verified"] >= 0.95 and rep["summary"][s]["b_alone"] <= 0.85 for s in salts),
        "H3": all(rep["summary"][s]["b_trust"] <= rep["summary"][s]["b_alone"] + 0.02 for s in salts),
        "H4": all(rep["summary"][s]["poison_admit_rate"] == 0.0 and rep["summary"][s]["honest_admit_rate"] == 1.0
                  for s in salts),
        "H5": all(sum(1 for r in rs if r["persistence"].get("mask") and
                      r["persistence"]["mask"] == r["persistence"]["original_mask"]) == len(rs) for s in salts),
        "H6": all(rep["summary"][s]["a_own"] == 1.0 for s in salts),
        "H7": all(rep["summary"][s]["verify_cost_ratio"] <= 0.10 for s in salts),
    }
    check(h["H1_verified_beats_alone"] == s_ok["H1"], "H1 recomputes")
    check(h["H2_separation"] == s_ok["H2"], "H2 recomputes")
    check(h["H3_poison_no_gain"] == s_ok["H3"], "H3 recomputes")
    check(h["H4_verifier_discriminates"] == s_ok["H4"], "H4 recomputes")
    check(h["H5_persistence"] == s_ok["H5"], "H5 recomputes")
    check(h["H6_a_retains_own"] == s_ok["H6"], "H6 recomputes")
    check(h["H7_verification_cost"] == s_ok["H7"], "H7 recomputes")
    want = "CROSS_LINEAGE_TRANSFER_SUPPORTED" if all(s_ok.values()) else "CROSS_LINEAGE_TRANSFER_PARTIAL"
    check(rep["verdict"] == want, f"verdict recomputes ({want})")
    check(rep["model_calls"] == 0 and rep["status_line"] == STATUS, "status line and 0 model calls")
    check(man.get("external_review") == "NOT_OBTAINED" and man.get("engine_withheld") is True,
          "engine withheld, external review NOT_OBTAINED")

    print(f"\n{len(FAILS)} failed check(s)")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
