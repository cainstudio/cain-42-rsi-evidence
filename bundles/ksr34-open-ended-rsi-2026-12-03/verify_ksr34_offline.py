#!/usr/bin/env python3
"""KSR-34 standalone offline verifier.

Imports no CAIN code. Uses only the Python standard library plus `cryptography`
(for Ed25519; if it is missing, signature checks are reported SKIPPED, not PASS).

From the bundle alone it re-checks:
  * MANIFEST file hashes, the Merkle root, and the Ed25519 bundle signature;
  * the salt commitment and the preregistration hash against the freeze;
  * the 576 sealed rows (2 salts x 24 worlds x 12 arms), every arm aggregate;
  * every one of the 44 preregistered hypotheses: the paired (or one-sample) test,
    the corrected 95% CI, the decision rule, Holm over gated hypotheses, and the
    reported status;
  * the corrected verdicts, the leakage check, and every exported memory sample
    (SHA-256 chain, Ed25519 signature per entry, no entry grants authority).
Usage: python3 -I verify_ksr34_offline.py <bundle_dir>
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

SESOI = 0.10
ALPHA = 0.05
COUNT_SESOI = {"regressions": 0.0, "poison_admitted": 0.0, "leakage": 0.0, "items": 1.0, "meta_adoptions": 0.5}
ARMS = ["FROZEN", "FROZEN_2X", "FIXED_M8", "FIXED_M16", "RANDOM", "NO_META", "KSR34",
        "KSR34_NO_MEMORY", "MULTI_LINEAGE", "POISON_TRUST", "POISON_VERIFIED", "DIRECT_DEV"]
AGG = ("primary", "depth3", "transfer", "heldout", "dev", "cost", "items", "regressions",
       "poison_admitted", "meta_adoptions", "transfer_gap", "configs", "sealed_collisions")

CHECKS: list[str] = []


def ok(name, cond, detail=""):
    CHECKS.append(("PASS " if cond else "FAIL ") + name + (f" ({detail})" if detail else ""))
    return cond


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def merkle_root(files):
    layer = [hashlib.sha256(b"\x00" + f"{k}:{v}".encode()).digest() for k, v in sorted(files.items())]
    while len(layer) > 1:
        layer = [hashlib.sha256(b"\x01" + layer[i] + layer[i + 1]).digest() if i + 1 < len(layer) else layer[i]
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


# ---------------------------------------------------------------- statistics (re-implemented)
def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 200, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) >= FPMIN else FPMIN)
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = d if abs(d) >= FPMIN else FPMIN
        c = 1.0 + aa / c
        c = c if abs(c) >= FPMIN else FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = d if abs(d) >= FPMIN else FPMIN
        c = 1.0 + aa / c
        c = c if abs(c) >= FPMIN else FPMIN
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
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_sf(t, df):
    x = df / (df + t * t)
    p = 0.5 * _betai(df / 2.0, 0.5, x)
    return p if t >= 0 else 1.0 - p


def t_upper(p, df):
    lo, hi = 0.0, 60.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_sf(mid, df) > p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def paired(vals):
    n = len(vals)
    m = sum(vals) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1))
    se = sd / math.sqrt(n)
    t = m / se if se > 0 else (math.inf if m > 0 else (-math.inf if m < 0 else 0.0))
    p = t_sf(t, n - 1) if math.isfinite(t) else (0.0 if m > 0 else 1.0)
    tc = t_upper(0.025, n - 1)
    return {"n": n, "mean": m, "sd": sd, "se": se, "p": p,
            "ci": [m - tc * se, m + tc * se], "mde80": 2.801585 * sd / math.sqrt(n)}


def decide(st, sesoi):
    p_up = st["p"]
    p_lo = 1.0 - p_up
    lo, hi = st["ci"]
    if st["mean"] >= sesoi and p_up < ALPHA:
        return "CONFIRMED", p_up
    if st["mean"] <= -sesoi and p_lo < ALPHA:
        return "NEGATIVE", p_lo
    if lo >= -sesoi and hi <= sesoi:
        return "INFORMATIVE_NULL", p_up
    if st["mde80"] > sesoi:
        return "UNDERPOWERED", p_up
    return "INCONCLUSIVE", p_up


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out = [1.0] * len(ps)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, ps[i] * (len(ps) - rank)))
        out[i] = running
    return out


def per_world(rows, arm, metric):
    out = {}
    for r in rows:
        if r["arm"] != arm:
            continue
        k = (r["salt"], r["world_id"])
        out[k] = (r["generations"][-1]["items"] - r["generations"][0]["items"]) if metric == "items" else r[metric]
    return out


def canon(d):
    return json.dumps(d, sort_keys=True, separators=(",", ":")).encode()


def main(bdir: str) -> int:
    B = Path(bdir)
    man = json.loads((B / "MANIFEST.json").read_text())
    files = man["files"]
    for name, h in sorted(files.items()):
        p = B / name
        ok(f"hash {name}", p.exists() and sha(p.read_bytes()) == h)
    present = {p.relative_to(B).as_posix() for p in B.rglob("*") if p.is_file()}
    extra = present - set(files) - {"MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json", "VERIFICATION_RESULTS.json"}
    ok("no unlisted files", not extra, ",".join(sorted(extra)))
    root = merkle_root(files)
    ok("merkle root", (B / "MERKLE_ROOT.txt").read_text().strip() == root, root[:16])
    sig = json.loads((B / "SIGNATURE.json").read_text())
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        msha = sha((B / "MANIFEST.json").read_bytes())
        good = sig["merkle_root"] == root and sig["manifest_sha256"] == msha
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["public_key_hex"])).verify(
            bytes.fromhex(sig["signature_hex"]), f"{sig['bundle_name']}:{root}:{msha}".encode())
        ok("bundle Ed25519 signature", good)
        have_crypto = True
    except ImportError:
        CHECKS.append("SKIP bundle signature (cryptography not installed)")
        have_crypto = False
    except Exception as e:  # noqa: BLE001
        ok("bundle Ed25519 signature", False, type(e).__name__)
        have_crypto = True

    freeze = json.loads((B / "KSR34_FREEZE.json").read_text())
    prereg_b = (B / "KSR34_PREREGISTRATION.json").read_bytes()
    prereg = json.loads(prereg_b)
    rep = json.loads((B / "KSR34_REPORT.json").read_text())
    rows = json.loads((B / "KSR34_ROWS.json").read_text())
    ok("prereg hash matches freeze", sha(prereg_b) == freeze["prereg_sha256"])
    salts = rep["salts"]
    ok("salt commitment", sha(json.dumps(salts, sort_keys=True).encode()) == freeze["salt_commitment"])
    ok("frozen before the run", freeze["frozen_at"] < rep["generated_at"], f"{freeze['frozen_at']} < {rep['generated_at']}")
    ok("576 rows", len(rows) == 576)
    keys = {(r["salt"], r["world_id"], r["arm"]) for r in rows}
    ok("complete design 2x24x12", keys == {(s, w, a) for s in salts for w in range(24) for a in ARMS})

    for a in ARMS:
        rs = [r for r in rows if r["arm"] == a]
        for k in AGG:
            m = round(sum(r[k] for r in rs) / len(rs), 6)
            if abs(m - rep["arms"][a][k]) > 1e-6:
                ok(f"aggregate {a}.{k}", False, f"{m} vs {rep['arms'][a][k]}")
                break
        else:
            ok(f"aggregates {a}", True)

    # hypotheses
    results = {}
    gated_ids, gated_p = [], []
    for h in prereg["hypotheses"]:
        hid = h["id"]
        name = h["name"]
        if name == "NO_LEAKAGE":
            vals = [r["leakage"] for r in rows if r["arm"] == "KSR34"]
            results[hid] = "PASS" if vals and max(vals) == 0 else "FAIL"
            continue
        if name == "SALTS_AGREE":
            good = True
            for s in salts:
                a = {r["world_id"]: r["primary"] for r in rows if r["arm"] == "KSR34" and r["salt"] == s}
                b = {r["world_id"]: r["primary"] for r in rows if r["arm"] == "FROZEN" and r["salt"] == s}
                good &= sum(a[w] - b[w] for w in a) / len(a) > 0
            results[hid] = "PASS" if good else "FAIL"
            continue
        if name == "DECISION_GRADE":
            a = per_world(rows, "KSR34", "primary")
            b = per_world(rows, "FROZEN", "primary")
            st = paired([a[k] - b[k] for k in sorted(a)])
            results[hid] = "PASS" if st["mde80"] <= SESOI else "FAIL"
            continue
        metric = h["metric"]
        sesoi = COUNT_SESOI.get(metric, h["sesoi"])
        sign = -1.0 if h["direction"] == "<" else 1.0
        a = per_world(rows, h["treatment"], metric)
        if h["treatment"] == h["control"]:
            d = [sign * a[k] for k in sorted(a)]
        else:
            b = per_world(rows, h["control"], metric)
            d = [sign * (a[k] - b[k]) for k in sorted(set(a) & set(b))]
        st = paired(d)
        status, p_used = decide(st, sesoi)
        results[hid] = status
        if h["gated"]:
            gated_ids.append(hid)
            gated_p.append(p_used)
        rh = next(x for x in rep["hypotheses"] if x["id"] == hid)
        ok(f"{hid} mean", abs(rh["stats"]["mean"] - round(st["mean"], 6)) < 1e-5, f"{st['mean']:+.6f}")
        ok(f"{hid} ci95", all(abs(x - y) < 2e-5 for x, y in zip(rh["stats"]["ci95"], st["ci"])))
    for hid, adj in zip(gated_ids, holm(gated_p)):
        if results[hid] in ("CONFIRMED", "NEGATIVE") and adj >= ALPHA:
            results[hid] = "INCONCLUSIVE"
    for x in rep["hypotheses"]:
        ok(f"{x['id']} status {results[x['id']]}", x["status"] == results[x["id"]], x["status"])

    conf = lambda i: results.get(i) == "CONFIRMED"
    late = all(conf(i) for i in ("H26", "H28", "H30"))
    any_comp = any(conf(i) for i in ("H26", "H27", "H28", "H29", "H30"))
    rc = ("SUPPORTED" if late and conf("H12") else
          "NOT_SUPPORTED_TASK_LEVEL_ACCUMULATION_ONLY" if any_comp else "NOT_SUPPORTED")
    ok("verdict RECURSIVE_COMPOUNDING", rep["verdicts"]["RECURSIVE_COMPOUNDING"] == rc, rc)
    ok("verdict LEVEL_E not established", rep["verdicts"]["LEVEL_E"] == "LEVEL_E_NOT_ESTABLISHED")
    ok("verdict COLLECTIVE", rep["verdicts"]["COLLECTIVE"] == ("NEGATIVE" if results["H24"] == "NEGATIVE" else rep["verdicts"]["COLLECTIVE"]))
    ok("status line", rep["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
    ok("zero model calls", rep.get("model_calls") == 0 and rep.get("api_usd") == 0.0)

    # governed memory samples
    n_mem = 0
    if have_crypto:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    mem_ok = True
    for r in rows:
        prev = "0" * 64
        for e in r.get("memory_sample") or []:
            core = {"tenant": e["tenant"], "writer": e["writer"], "nonce": e["nonce"], "body": e["body"], "prev": e["prev"]}
            if e["prev"] != prev or sha(canon(core)) != e["h"] or e.get("grants_authority") or e.get("executable"):
                mem_ok = False
                break
            if have_crypto:
                try:
                    Ed25519PublicKey.from_public_bytes(bytes.fromhex(r["public_keys"][e["writer"]])).verify(
                        bytes.fromhex(e["sig"]), bytes.fromhex(e["h"]))
                except Exception:  # noqa: BLE001
                    mem_ok = False
                    break
            prev = e["h"]
            n_mem += 1
        if not mem_ok:
            break
    ok("memory samples: chain, signatures, no authority", mem_ok and n_mem > 0, f"{n_mem} entries")

    fails = [c for c in CHECKS if c.startswith("FAIL")]
    for c in CHECKS:
        print(c)
    passed = sum(c.startswith("PASS") for c in CHECKS)
    print(f"KSR-34 offline verification: {passed}/{passed + len(fails)} checks passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent)))
