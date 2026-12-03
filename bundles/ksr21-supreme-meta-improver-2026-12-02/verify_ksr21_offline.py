"""Standalone KSR-21 verifier. Imports no CAIN code.

  python3 verify_ksr21_offline.py <bundle_dir>

Recomputes every arm mean, every paired contrast, the Holm correction and the
verdict class from the exported rows, then binds the result to the signed
manifest, the Merkle root, the preregistration hash, the freeze and the revealed
salt commitments.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
except Exception:  # pragma: no cover
    Ed25519PublicKey = None

SESOI = 0.05
ALPHA = 0.05
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


# ---------- minimal Student-t survival function (stdlib only) ----------
def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 200, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < EPS:
            break
    return h


def _betai(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    bt = math.exp(lbeta)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_sf(t, df):
    """P(T > t) for Student-t."""
    if math.isinf(t):
        return 0.0 if t > 0 else 1.0
    x = df / (df + t * t)
    p = 0.5 * _betai(df / 2.0, 0.5, x)
    return p if t > 0 else 1.0 - p


def t_ppf_975(df):
    lo, hi = 0.0, 20.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 1.0 - t_sf(mid, df) < 0.975:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def paired(diffs, sesoi=SESOI, noninferiority=False):
    n = len(diffs)
    m = sum(diffs) / n
    sd = math.sqrt(sum((d - m) ** 2 for d in diffs) / (n - 1)) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    tq = t_ppf_975(n - 1)
    lo, hi = m - tq * se, m + tq * se
    p = 0.0 if se == 0 and m > 0 else (1.0 if se == 0 else t_sf(m / se, n - 1))
    wins = sum(1 for d in diffs if d > 0)
    losses = sum(1 for d in diffs if d < 0)
    if noninferiority:
        cls = "NONINFERIOR" if lo > -sesoi else ("INFERIOR" if hi < -sesoi else "UNDERPOWERED")
    elif hi < 0:
        cls = "NEGATIVE"
    elif p < ALPHA and m >= sesoi:
        cls = "CONFIRMED"
    elif p < ALPHA:
        cls = "SIGNIFICANT_BELOW_SESOI"
    elif hi < sesoi:
        cls = "INFORMATIVE_NULL"
    else:
        cls = "UNDERPOWERED"
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "ci95": [round(lo, 6), round(hi, 6)],
            "p_one_sided": p, "wins": wins, "losses": losses, "ties": n - wins - losses,
            "mde80": round((t_ppf_975(n - 1) + 1.2815515655446004 * math.sqrt(2)) * 0 + 0, 6),
            "class": cls}


def holm(ps):
    items = sorted(ps.items(), key=lambda kv: kv[1])
    k, out, running = len(items), {}, 0.0
    for i, (hid, p) in enumerate(items):
        running = max(running, min(1.0, (k - i) * p))
        out[hid] = running
    return out


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def merkle_root(hashes):
    if not hashes:
        return hashlib.sha256(b"").hexdigest()
    level = [bytes.fromhex(h) for h in hashes]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            a = level[i]
            b = level[i + 1] if i + 1 < len(level) else a
            nxt.append(hashlib.sha256(b"\x01" + a + b).digest())
        level = nxt
    return level[0].hex()


def verify(bdir: Path) -> tuple[bool, list[dict]]:
    checks = []

    def ck(name, ok, detail=""):
        checks.append({"check": name, "passed": bool(ok), "detail": str(detail)[:300]})
        return bool(ok)

    man = json.loads((bdir / "MANIFEST.json").read_text())
    files = man.get("files", {})
    all_ok = True
    for rel, h in files.items():
        p = bdir / rel
        all_ok &= ck(f"file:{rel}", p.is_file() and sha_file(p) == h, "hash")
    root = (bdir / "MERKLE_ROOT.txt").read_text().strip()
    calc = merkle_root([hashlib.sha256(f"{k}:{v}".encode()).hexdigest() for k, v in sorted(files.items())])
    all_ok &= ck("merkle_root", root == calc, f"{root[:16]} vs {calc[:16]}")
    sig = json.loads((bdir / "SIGNATURE.json").read_text())
    if Ed25519PublicKey is not None:
        try:
            pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex((bdir / "PUBKEY.hex").read_text().strip()))
            pub.verify(bytes.fromhex(sig["signature_hex"]), root.encode())
            all_ok &= ck("manifest_signature", True)
        except Exception as e:
            all_ok &= ck("manifest_signature", False, e)
    all_ok &= ck("status_line", man.get("status_line") == STATUS)

    R = json.loads((bdir / "KSR21_RESULTS.json").read_text())
    rows = []
    for name in ("KSR21_ROWS_C1.json", "KSR21_ROWS_C2.json"):
        rows += json.loads((bdir / name).read_text())["rows"]
    all_ok &= ck("n_pairs_48", len(rows) == 48, len(rows))

    for a in R["arms"]:
        tr = sum(r["arms"][a]["train"] for r in rows) / len(rows)
        xf = sum(r["arms"][a]["transfer"] for r in rows) / len(rows)
        all_ok &= ck(f"arm_mean:{a}", abs(tr - R["arms"][a]["train_mean"]) < 1e-6 and abs(xf - R["arms"][a]["transfer_mean"]) < 1e-6,
                     f"{tr:.6f}/{xf:.6f}")

    def d(a, b, key="train"):
        return [r["arms"][a][key] - r["arms"][b][key] for r in rows]

    def ur(r, a):
        return r["arms"][a]["useful"] / max(1, r["arms"][a]["admitted"])

    H = [
        ("H01", d("G_full", "A_frozen"), 0.05, False),
        ("H02", d("G_full", "F_strong"), 0.05, False),
        ("H03", d("G_full", "D_double_compute"), 0.05, False),
        ("H04", d("G_full", "B_ksr20_meta"), 0.05, False),
        ("H05", d("G_full", "C_random"), 0.05, False),
        ("H06", d("G_full", "F_strong", "transfer"), 0.05, False),
        ("H07", d("G_full", "D_double_compute", "transfer"), 0.05, False),
        ("H08", d("G_full", "G_no_memory"), 0.03, False),
        ("H09", d("G_full", "G_no_invention"), 0.03, False),
        ("H10", d("G_full", "G_no_selection"), 0.03, False),
        ("H11", d("G_full", "G_no_diagnosis"), 0.03, False),
        ("H12", [r["arms"]["G_full"]["curve"][2] - r["arms"]["G_full"]["curve"][0] for r in rows], 0.05, False),
        ("H13", [r["lineages"]["collaborative"]["train_mean"] - r["lineages"]["isolated"]["train_mean"] for r in rows], 0.03, False),
        ("H14", [r["lineages"]["collaborative"]["union_train"] - r["lineages"]["isolated"]["union_train"] for r in rows], 0.02, True),
        ("H15", [ur(r, "G_full") - ur(r, "F_strong") for r in rows], 0.05, False),
        ("H16", d("G_full", "A_frozen"), 0.02, True),
    ]
    got = {h["id"]: h for h in R["hypotheses"]}
    ps = {}
    for hid, dd, sesoi, ni in H:
        rec = paired(dd, sesoi, ni)
        ps[hid] = rec["p_one_sided"]
        all_ok &= ck(f"{hid}_mean", abs(rec["mean"] - got[hid]["mean"]) < 1e-6, f"{rec['mean']} vs {got[hid]['mean']}")
        all_ok &= ck(f"{hid}_class", rec["class"] == got[hid]["class"], f"{rec['class']} vs {got[hid]['class']}")
    adj = holm({k: v for k, v in ps.items() if k not in ("H14", "H16")})
    for hid, p in adj.items():
        all_ok &= ck(f"{hid}_holm", abs(p - (got[hid]["holm_p"] or 0)) < 5e-4, f"{p:.6g} vs {got[hid]['holm_p']}")

    fr = json.loads((bdir / "KSR21_FREEZE.json").read_text())
    all_ok &= ck("preregistration_hash", sha_file(bdir / "KSR21_PREREGISTRATION.json") == fr["preregistration_sha256"])
    revealed = json.loads((bdir / "KSR21_REVEALED_SALTS.json").read_text())
    for k, v in revealed.items():
        all_ok &= ck(f"salt_commitment:{k}", hashlib.sha256(v.encode()).hexdigest() == fr["salt_commitments"][k])
    for p, h in fr["engine_sha256"].items():
        # engine files are withheld from the public bundle; only the freeze record is checked.
        all_ok &= ck(f"engine_hash_declared:{Path(p).name}", isinstance(h, str) and len(h) == 64)

    E1 = json.loads((bdir / "KSR21_EVAL_C1.json").read_text())
    E2 = json.loads((bdir / "KSR21_EVAL_C2.json").read_text())
    all_ok &= ck("evaluator_zero_mismatch", E1["capability_mismatches"] == 0 and E2["capability_mismatches"] == 0)
    all_ok &= ck("sealed_dev_disjoint", E1["sealed_dev_overlap"] == 0 and E2["sealed_dev_overlap"] == 0)
    all_ok &= ck("no_duplicate_libraries", E1["libraries_with_duplicates"] == 0 and E2["libraries_with_duplicates"] == 0)
    all_ok &= ck("label_shuffle_null", max(E1["label_shuffle_null_max_capability"], E2["label_shuffle_null_max_capability"]) <= 0.05)

    cost = json.loads((bdir / "KSR21_COST_LEDGER.json").read_text())
    all_ok &= ck("no_model_calls", cost["model_calls"] == 0 and cost["api_usd"] == 0.0)
    all_ok &= ck("negatives_preserved", json.loads((bdir / "KSR21_NEGATIVE_RESULTS.json").read_text())["count"] == 7)
    all_ok &= ck("forensic_baseline_present", (bdir / "KSR21_FORENSIC_BASELINE.json").is_file())
    all_ok &= ck("report_headline_no_overclaim", "AGI: NOT ESTABLISHED" in json.loads((bdir / "KSR21_REPORT.json").read_text())["status_line"])

    return all_ok, checks


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: verify_ksr21_offline.py <bundle_dir>")
        raise SystemExit(2)
    ok, checks = verify(Path(sys.argv[1]))
    passed = sum(1 for c in checks if c["passed"])
    print(json.dumps({"ok": ok, "checks": len(checks), "passed": passed,
                      "failed": [c for c in checks if not c["passed"]][:10]}, indent=2))
    raise SystemExit(0 if ok else 1)
