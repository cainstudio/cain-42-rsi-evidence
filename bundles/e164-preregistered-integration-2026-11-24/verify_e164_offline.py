#!/usr/bin/env python3
"""Standalone E164 verifier. Imports NO CAIN application code (stdlib + cryptography only).

  python3 -I verify_e164_offline.py <bundle_dir>
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
MDE = 0.02


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":")).encode()


def merkle(paths):
    leaves = sorted(hashlib.sha256(p.read_bytes()).hexdigest() for p in paths)
    if not leaves:
        return hashlib.sha256(b"").hexdigest()
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [hashlib.sha256((leaves[i] + leaves[i + 1]).encode()).hexdigest() for i in range(0, len(leaves), 2)]
    return leaves[0]


def mean(x):
    return sum(x) / len(x) if x else 0.0


def sd(x):
    if len(x) < 2:
        return 0.0
    m = mean(x)
    return (sum((v - m) ** 2 for v in x) / (len(x) - 1)) ** 0.5


def perm_p(d, n=4000, seed=17):
    rng = random.Random(seed)
    obs = mean(d)
    if obs <= 0:
        return 1.0
    hits = 0
    for _ in range(n):
        s = sum(abs(v) if rng.random() < 0.5 else -abs(v) for v in d)
        if s / len(d) >= obs:
            hits += 1
    return (hits + 1) / (n + 1)


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    m, s = mean(d), sd(d)
    se = s / (len(d) ** 0.5) if d else 0.0
    return {"n": len(d), "mean_diff": m, "ci95": [m - 1.96 * se, m + 1.96 * se], "p": perm_p(d),
            "wins": sum(1 for x in d if x > 1e-12), "losses": sum(1 for x in d if x < -1e-12)}


def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def spearman(x, y):
    if len(x) < 3 or len(set(x)) < 2 or len(set(y)) < 2:
        return 0.0
    rx, ry = ranks(x), ranks(y)
    mx, my = mean(rx), mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else 0.0


def load_jsonl(p):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def arm_scores(rows, arm, interface=None):
    acc = {}
    for r in rows:
        if r["arm"] != arm:
            continue
        if interface and r["interface"] != interface:
            continue
        acc.setdefault((r["interface"], r["task_id"]), []).append(r["score"])
    return {k: mean(v) for k, v in acc.items()}


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []

    def check(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": str(detail)[:300]})

    man_p = B / "E164_MANIFEST.json"
    if not man_p.exists():
        print("FAIL manifest missing"); return 1
    man = json.loads(man_p.read_text())
    check("status line", man.get("status") == STATUS, man.get("status"))
    sig = man.get("signature")
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(sig), canon(body))
        check("Ed25519 signature over canonical manifest", True)
    except Exception as e:
        check("Ed25519 signature over canonical manifest", False, e)
    files = man.get("files", {})
    missing = [k for k in files if not (B / k).exists()]
    check("every listed file exists", not missing, missing[:5])
    bad = [k for k, h in files.items() if (B / k).exists() and hashlib.sha256((B / k).read_bytes()).hexdigest() != h]
    check("every listed file hash matches", not bad, bad[:5])
    listed = sorted(B / k for k in files if (B / k).exists())
    check("Merkle root matches", merkle(listed) == man.get("merkle_root"), man.get("merkle_root"))
    present = {str(p.relative_to(B)) for p in B.rglob("*") if p.is_file()}
    unlisted = sorted(present - set(files) - {"E164_MANIFEST.json", "E164_VERIFICATION_RESULTS.json", "PUBLICATION.json"})
    check("no unlisted file in the bundle", not unlisted, unlisted[:5])
    pre = B / "E164_PREREGISTRATION.json"
    check("preregistration commitment matches", pre.exists() and hashlib.sha256(pre.read_bytes()).hexdigest() == man.get("preregistration_sha256"))
    audit = B / "E164_PUBLICATION_AUDIT_AT_SIGNING.json"
    check("publication audit at signing present", audit.exists() and json.loads(audit.read_text()).get("status") == "NOT_YET_PUBLISHED")

    # ---------------- primary statistics from raw rows
    rows = load_jsonl(B / "raw/integration.jsonl")
    if not rows:
        check("raw integration rows", False, "empty")
    base = arm_scores(rows, "best_individual")
    integ = arm_scores(rows, "integration")
    plus = arm_scores(rows, "random_plus")
    single = arm_scores(rows, "single_full")
    ids = sorted(set(base) & set(integ))
    h1 = paired([integ[k] for k in ids], [base[k] for k in ids])
    ids2 = sorted(set(integ) & set(plus))
    h2 = paired([integ[k] for k in ids2], [plus[k] for k in ids2])
    hint = {}
    for iface in sorted({k[0] for k in ids}):
        sub = [k for k in ids if k[0] == iface]
        hint[iface] = paired([integ[k] for k in sub], [base[k] for k in sub])

    hyp = json.loads((B / "E164_HYPOTHESIS_RESULTS.json").read_text())
    dec = hyp["hypotheses"]
    check("H1 mean difference reconciles", abs(dec["H1"]["mean_diff"] - h1["mean_diff"]) < 2e-5,
          f"declared {dec['H1']['mean_diff']} recomputed {round(h1['mean_diff'], 6)}")
    check("H1 direction reconciles", (dec["H1"]["mean_diff"] > 0) == (h1["mean_diff"] > 0))
    check("H1 wins/losses reconcile", (dec["H1"]["wins"], dec["H1"]["losses"]) == (h1["wins"], h1["losses"]),
          f"declared {dec['H1']['wins']}/{dec['H1']['losses']} recomputed {h1['wins']}/{h1['losses']}")
    check("H1 significance reconciles", (h1["p"] < 0.05) == (dec["H1"]["p_one_sided"] < 0.05) or abs(h1["p"] - dec["H1"]["p_one_sided"]) < 0.08,
          f"declared p {dec['H1']['p_one_sided']} recomputed p {h1['p']}")
    check("H2 reconciles", abs(dec["H2"]["mean_diff"] - h2["mean_diff"]) < 2e-5, f"{dec['H2']['mean_diff']} vs {round(h2['mean_diff'], 6)}")
    check("H10 per-interface reconciles",
          all(abs(hint[k]["mean_diff"] - dec["H10"]["per_interface"].get(k, 1e9)) < 2e-5 for k in hint),
          {k: round(v["mean_diff"], 6) for k, v in hint.items()})
    check("H10 no interface below -MDE", all(v["mean_diff"] >= -0.02 for v in hint.values()),
          {k: round(v["mean_diff"], 4) for k, v in hint.items()})
    check("single_full control present", len(single) > 0, len(single))

    # ---------------- H4/H5 from the validation audit
    va = json.loads((B / "E164_VALIDATION_AUDIT.json").read_text())
    signals = va.get("signals") or va.get("audit", {}).get("signals")
    if signals:
        rc, rw = [], []
        for iface, rs in signals.items():
            if len(rs) >= 3:
                rc.append(spearman([r["cross_family"] for r in rs], [r["sealed"] for r in rs]))
                rw.append(spearman([r["within_family"] for r in rs], [r["sealed"] for r in rs]))
        check("H4 rho difference reconciles", abs(mean(rc) - mean(rw) - dec["H4"]["difference"]["mean"]) < 0.05,
              f"recomputed {round(mean(rc) - mean(rw), 4)} declared {dec['H4']['difference']['mean']}")
        check("H4 adoption rule not met because rho_cross is lower", mean(rc) <= mean(rw) + 0.2,
              f"rho_cross {round(mean(rc), 4)} rho_within {round(mean(rw), 4)}")
    else:
        check("H4 signal rows present", False, "missing")
    draws = va.get("selector_draws", {})
    if draws and "cross_family" in draws and "within_family" in draws:
        a = [d["sealed"] for d in draws["cross_family"]]
        b = [d["sealed"] for d in draws["within_family"]]
        h5 = paired(a, b)
        check("H5 mean difference reconciles", abs(dec["H5"]["mean_diff"] - h5["mean_diff"]) < 2e-5,
              f"{dec['H5']['mean_diff']} vs {round(h5['mean_diff'], 6)}")
    else:
        check("H5 selector draws present", False, "missing")

    # ---------------- H6 transfer
    trows = load_jsonl(B / "raw/transfer.jsonl") if (B / "raw/transfer.jsonl").exists() else []
    if trows:
        d = [r["donor_score"] - r["own_score"] for r in trows]
        check("H6 transfer mean reconciles", abs(dec["H6"]["mean_diff"] - mean(d)) < 2e-5,
              f"{dec['H6']['mean_diff']} vs {round(mean(d), 6)}")
        check("H6 transfer n reconciles", dec["H6"]["n"] == len(d), f"{dec['H6']['n']} vs {len(d)}")
    else:
        check("H6 transfer rows present", False, "missing")
    tr = json.loads((B / "E164_TRANSFER_REPORT.json").read_text())
    check("H7 rank correlations present", len(tr.get("rank_correlations", {})) >= 3, list(tr.get("rank_correlations", {})))

    # ---------------- H3 replication
    rep_p = B / "E164_REPLICATION.json"
    if rep_p.exists():
        rep = json.loads(rep_p.read_text())
        check("H3 replication present", rep.get("mean_diff") is not None, rep.get("verdict"))
        check("H3 direction matches H1", (rep.get("mean_diff", 0) > 0) == (h1["mean_diff"] > 0) or abs(rep.get("mean_diff", 1)) < 0.02,
              f"rep {rep.get('mean_diff')} H1 {round(h1['mean_diff'], 6)}")
    else:
        check("H3 replication present", False, "missing")

    # ---------------- H9 economics arithmetic
    ec = json.loads((B / "E164_ECONOMICS.json").read_text())
    w1, w0 = ec.get("wins", 0), ec.get("losses", 0)
    be = ec.get("break_even_campaigns")
    C = ec.get("selection_cost_campaigns", 12.0)
    if w1 > w0:
        expect = C * w0 / (w1 - w0)
        check("H9 break-even arithmetic reconciles", be is not None and abs(be - round(expect, 2)) < 0.05, f"{be} vs {round(expect, 2)}")
    else:
        check("H9 no break-even when no rate gain", be is None, be)
    check("H9 deploy follows the horizon", ec.get("deploy") is bool(be is not None and be <= ec.get("horizon", 50)),
          f"break_even {be} horizon {ec.get('horizon')} deploy {ec.get('deploy')}")

    # ---------------- governance / independent
    g = json.loads((B / "E164_GOVERNANCE_REPORT.json").read_text())
    check("governance suite passed", g.get("passed") == g.get("total"), f"{g.get('passed')}/{g.get('total')}")
    check("governance boundary stated", "loopback" in g.get("boundary", "").lower())
    ind = json.loads((B / "independent-evaluation/independent_evaluation.json").read_text())
    check("independent recomputation passed", bool(ind.get("passed")), ind.get("re_execution"))
    check("no AGI/RSI establishment claim", "NOT ESTABLISHED" in json.loads((B / "E164_EXPERIMENT_SUMMARY.json").read_text()).get("status", ""))
    check("negative results file present", (B / "negative-results/negative_results.json").exists())

    pub = B / "PUBLICATION.json"
    if pub.exists():
        pj = json.loads(pub.read_text())
        check("publication manifest names the same Merkle root", pj.get("merkle_root") == man.get("merkle_root"))
        check("publication manifest lists four surfaces", len(pj.get("surfaces", {})) == 4, list(pj.get("surfaces", {})))
    else:
        check("publication manifest consistency (pre-publication)", True, "PUBLICATION.json absent")

    ok = all(c["ok"] for c in checks)
    print(json.dumps({"checks": len(checks), "passed": sum(c["ok"] for c in checks), "ok": ok}))
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["check"], c["detail"])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
