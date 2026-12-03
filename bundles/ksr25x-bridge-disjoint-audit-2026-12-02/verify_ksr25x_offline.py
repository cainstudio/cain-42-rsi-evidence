#!/usr/bin/env python3
"""Standalone verifier for the KSR-25X bundle. Imports no CAIN code.

usage: python3 -I verify_ksr25x_offline.py [bundle_dir]
Recomputes every arm mean, paired statistic, Holm adjustment, decision status and the
verdict from KSR25X_ROWS.json; checks salt commitments, rows digest, manifest, Merkle root
and Ed25519 signature.
"""
import hashlib, json, math, sys
from pathlib import Path

B = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent)
ok_all, n_ok, n = True, 0, 0


def rec(name, ok, detail=""):
    global ok_all, n_ok, n
    n += 1; n_ok += bool(ok); ok_all &= bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" ({detail})" if detail else ""))


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def merkle(files):
    lv = [bytes.fromhex(files[k]) for k in sorted(files)]
    if not lv: return hashlib.sha256(b"").hexdigest()
    while len(lv) > 1:
        if len(lv) % 2: lv.append(lv[-1])
        lv = [hashlib.sha256(lv[i] + lv[i + 1]).digest() for i in range(0, len(lv), 2)]
    return lv[0].hex()


def betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-300 else 1e-300); h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; c = 1 + aa / c
        d = 1 / (d if abs(d) > 1e-300 else 1e-300); c = c if abs(c) > 1e-300 else 1e-300; h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; c = 1 + aa / c
        d = 1 / (d if abs(d) > 1e-300 else 1e-300); c = c if abs(c) > 1e-300 else 1e-300
        de = d * c; h *= de
        if abs(de - 1) < 1e-14: break
    return h


def t_sf(t, df):
    x = df / (df + t * t)
    lb = math.lgamma(df / 2 + 0.5) - math.lgamma(df / 2) - math.lgamma(0.5)
    bt = math.exp(lb + (df / 2) * math.log(x) + 0.5 * math.log(1 - x))
    ib = bt * betacf(df / 2, 0.5, x) / (df / 2) if x < (df / 2 + 1) / (df / 2 + 1.5) else 1 - bt * betacf(0.5, df / 2, 1 - x) / 0.5
    return 0.5 * ib if t >= 0 else 1 - 0.5 * ib


def decide(mean, p, mde, sesoi):
    if p < 0.05:
        if mean >= sesoi: return "CONFIRMED_DECISION_GRADE" if mde <= sesoi else "CONFIRMED_UNDERPOWERED"
        return "NEGATIVE" if mean < 0 else "SIGNIFICANT_BELOW_SESOI"
    return "UNDERPOWERED" if mde > sesoi else "INFORMATIVE_NULL"


def main():
    man = json.loads((B / "MANIFEST.json").read_text())
    for f, h in man["files"].items():
        rec(f"hash:{f}", (B / f).is_file() and sha(B / f) == h)
    extra = {p.name for p in B.iterdir() if p.is_file()} - set(man["files"]) - {"MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json"}
    rec("no_unlisted_files", not extra, ",".join(sorted(extra)))
    root = merkle(man["files"])
    rec("merkle_root", (B / "MERKLE_ROOT.txt").read_text().strip() == root, root[:16])
    sig = json.loads((B / "SIGNATURE.json").read_text())
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["public_key_hex"])).verify(
            bytes.fromhex(sig["signature_hex"]), f"{sig['bundle_name']}:{root}:{sha(B / 'MANIFEST.json')}".encode())
        rec("ed25519_signature", sig["merkle_root"] == root)
    except Exception as e:
        rec("ed25519_signature", False, type(e).__name__)
    rows = json.loads((B / "KSR25X_ROWS.json").read_text())
    rep = json.loads((B / "KSR25X_REPORT.json").read_text())
    fz = json.loads((B / "KSR25X_FREEZE.json").read_text())
    rec("rows_digest", hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest() == rep["rows_sha256"])
    rec("freeze_binding", rep.get("freeze_sha256") == sha(B / "KSR25X_FREEZE.json"))
    rec("salt_commitments", [hashlib.sha256(s.encode()).hexdigest() for s in rep["salts"]] == fz["salt_commitments"])
    rec("hypotheses_match_freeze", [{k: h[k] for k in ("id", "endpoint", "contrast", "sesoi")} for h in rep["hypotheses"]]
        == [{k: h[k] for k in ("id", "endpoint", "contrast", "sesoi")} for h in fz["hypotheses"]])
    W, salts, arms = fz["worlds_per_salt"], rep["salts"], fz["arms"]
    idx = {(r["salt"], r["world_id"], r["arm"]): r for r in rows}
    rec("row_count", len(rows) == len(salts) * W * len(arms) == rep["n_rows"], str(len(rows)))
    rec("charged_parity", all(r["charged_evals"] == (2240 if r["arm"].endswith("2X") else 1120) for r in rows))
    for a in arms:
        for k, v in rep["arms"][a].items():
            m = sum(r[k] for r in rows if r["arm"] == a) / (len(salts) * W)
            rec(f"arm:{a}:{k}", abs(m - v) < 1e-5, f"{m:.6f}")
    ps, recomputed = [], []
    for h in rep["hypotheses"]:
        a, b = [x.strip() for x in h["contrast"].split("-")]
        d = [idx[(s, w, a)][h["endpoint"]] - idx[(s, w, b)][h["endpoint"]] for s in salts for w in range(W)]
        k = len(d); mean = sum(d) / k
        sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (k - 1))
        p = t_sf(mean / (sd / math.sqrt(k)), k - 1) if sd > 1e-12 else (0.0 if mean > 0 else 1.0)
        mde = (1.96 + 0.8416) * sd / math.sqrt(k)
        st = h["stats"]
        rec(f"{h['id']}:mean_sd_mde", abs(mean - st["mean"]) < 1e-5 and abs(sd - st["sd"]) < 1e-5 and abs(mde - st["mde80"]) < 1e-5,
            f"{mean:+.4f} mde {mde:.4f}")
        rec(f"{h['id']}:p", abs(p - st["p_one_sided"]) < 1e-6 or (p < 1e-12 and st["p_one_sided"] < 1e-12), f"{p:.3g}")
        ps.append(p); recomputed.append((h, mean, mde))
    order = sorted(range(len(ps)), key=lambda i: ps[i]); holm = [1.0] * len(ps); prev = 0.0
    for r_, i in enumerate(order):
        prev = max(prev, min(1.0, ps[i] * (len(ps) - r_))); holm[i] = prev
    status = {}
    for (h, mean, mde), adj in zip(recomputed, holm):
        s = decide(mean, adj, mde, h["sesoi"])
        status[h["id"]] = s
        rec(f"{h['id']}:status", s == h["status"], s)
    if status["X1"].startswith("CONFIRMED") and not status["X2"].startswith("CONFIRMED"):
        v = "KSR25_GAIN_IS_BRIDGE_REUSE"
    elif status["X1"].startswith("CONFIRMED") and status["X2"].startswith("CONFIRMED"):
        v = "KSR25_GAIN_TRANSFERS_TO_DISJOINT_BRIDGES"
    else:
        v = "KSR25_SHARED_GAIN_NOT_REPLICATED"
    rec("verdict", v == rep["verdict"], v)
    rec("model_calls_zero", rep.get("model_calls") == 0)
    print(f"{n_ok}/{n} checks pass")
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
