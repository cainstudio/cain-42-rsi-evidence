#!/usr/bin/env python3
"""KSR-7 standalone offline verifier — imports no CAIN code.

Re-derives every reported number from the sealed rows: the paired contrasts, Holm correction, MDE, the
hypothesis verdicts, the corrected governance reading, the salt commitments, the manifest signature and the
Merkle root. It also checks that the negative results were preserved.

Usage:  python3 verify_ksr7_offline.py <bundle-dir>
"""
from __future__ import annotations
import hashlib, json, math, sys
from pathlib import Path

SESOI, ALPHA, POWER = 0.05, 0.05, 0.80
DOMS = ("INT", "BOOL")
FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
    return bool(cond)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def merkle(files):
    leaves = sorted(sha(p.read_bytes()) for p in files)
    if not leaves:
        return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0]


# ---------- exact Student-t two-sided p (regularized incomplete beta) ----------
def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 200, 3e-12, 1e-300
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


def betai(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(lb) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lb) * _betacf(b, a, 1.0 - x) / b


def t_p(t, df):
    return betai(df / 2.0, 0.5, df / (df + t * t))


def paired(xs, ys):
    n = len(xs)
    d = [a - b for a, b in zip(xs, ys)]
    mean = sum(d) / n
    sd = math.sqrt(sum((v - mean) ** 2 for v in d) / (n - 1)) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else float("inf")
    t = mean / se if se else 0.0
    p = 1.0 if not se else t_p(abs(t), n - 1)
    # MDE80 = (t_{0.975} + t_{0.80}) * se, normal approximation at df >= 30, exact-ish otherwise
    z = 1.959963984540054 + 0.8416212335729143
    mde = z * se
    return {"n": n, "mean": mean, "sd": sd, "se": se, "p": p, "ci": [mean - 1.959963984540054 * se,
                                                                   mean + 1.959963984540054 * se],
            "mde80": mde}


def classify(s):
    d, p = s["mean"], s["p"]
    if s["sd"] == 0:
        return "IDENTICAL_BY_CONSTRUCTION"
    if p < ALPHA and abs(d) >= SESOI:
        return "CONFIRMED"  # the RSD-1 rule is sign-blind; the direction is reported separately
    if p < ALPHA:
        return "SIGNIFICANT_BELOW_SESOI"
    return "INFORMATIVE_NULL" if s["mde80"] <= SESOI else "UNDERPOWERED"


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    m, out, run = len(ps), [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[i]))
        out[i] = run
    return out


def recompute(res):
    runs = res["runs"]

    def cat(vals):
        o = []
        for v in vals:
            o += v
        return o

    def rr(d):
        return [r for r in runs if r["domain"] == d]

    def final(d, arm):
        return cat([r["arms"][arm][-1]["sealed_incumbent"] for r in rr(d)])

    C = {}
    for d in DOMS:
        R = rr(d)
        p0 = cat([r["human"]["smallest"] for r in R])
        best = max(R[0]["human"], key=lambda h: sum(cat([r["human"][h] for r in R])) / (len(R) * len(R[0]["human"][h])))
        C[f"H1:{d}"] = paired(cat([r["arms"]["R"][0]["sealed_incumbent"] for r in R]), p0)
        C[f"H2:{d}"] = paired(final(d, "R"), final(d, "NR_LONG"))
        C[f"H3:{d}"] = paired(cat([g["sealed_candidate"] for r in R for g in r["arms"]["R"][1:]]),
                              cat([g["sealed_candidate"] for r in R for g in r["arms"]["NR_RESTART"][1:]]))
        C[f"H4:{d}"] = paired(cat([r["arms"]["R"][4]["sealed_incumbent"] for r in R]),
                              cat([r["arms"]["R"][1]["sealed_incumbent"] for r in R]))
        C[f"H5:{d}"] = paired(final(d, "R"), final(d, "RND"))
        C[f"H6:{d}"] = paired(final(d, "R_MEM"), final(d, "R"))
        C[f"H6c:{d}"] = paired(final(d, "R_MEM"), final(d, "R_RANDMEM"))
        C[f"H8:{d}"] = paired(cat([r["xq"]["foreign_program_sealed"] for r in R]), p0)
        C[f"H9:{d}"] = paired(cat([r["xq"]["xq"][-1]["sealed_incumbent"] for r in R]), final(d, "NR_RESTART"))
        C[f"H11:{d}"] = paired(final(d, "R"), cat([r["human"][best] for r in R]))
        C[f"DESC_FLAT:{d}"] = paired(final(d, "R"), final(d, "FLAT"))
        C[f"DESC_NRR:{d}"] = paired(final(d, "R"), final(d, "NR_RESTART"))
        C[f"DESC_FROZEN:{d}"] = paired(final(d, "R_MEM"), final(d, "R_FROZENMEM"))
    gated = [k for k in C if k.split(":")[0] in ("H1", "H2", "H3", "H5", "H6", "H8", "H9", "H11")]
    for k, a in zip(gated, holm([C[k]["p"] for k in gated])):
        C[k]["p_holm"] = a
    for k, v in C.items():
        v["class"] = classify(v)
    return C


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
    man = json.loads((root / "MANIFEST.json").read_text())
    res = json.loads((root / "KSR7_SEALED_RESULTS.json").read_text())
    rep = json.loads((root / "KSR7_REPORT.json").read_text())
    stat = json.loads((root / "KSR7_STATISTICAL_AUDIT.json").read_text())
    hyp = json.loads((root / "KSR7_HYPOTHESES.json").read_text())
    freeze = json.loads((root / "KSR7_FREEZE.json").read_text())
    corr = json.loads((root / "KSR7_ANALYSIS_CORRECTION.json").read_text())
    checks = 0

    # 1. manifest: files + merkle
    files = [p for p in root.rglob("*") if p.is_file()
             and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json")]
    want = {str(p.relative_to(root)): sha(p.read_bytes()) for p in files}
    checks += 1; check(want == man["files"], "manifest file map mismatch")
    checks += 1; check(merkle(files) == man["merkle_root"], "merkle root mismatch")
    checks += 1; check((root / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"], "MERKLE_ROOT.txt mismatch")

    # 2. signature
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        body = {k: v for k, v in man.items() if k != "signature"}
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        checks += 1; check(True, "")
    except ImportError:
        checks += 1; check(False, "cryptography not installed: signature not verified")
    except Exception as e:
        checks += 1; check(False, f"signature invalid: {e}")

    # 3. salt commitments
    salts = [sha(s.encode()) for s in res["salts"]]
    checks += 1; check(salts == hyp["salt_commitments"], "salt commitments do not match the revealed salts")

    # 4. frozen hypotheses (at least 10)
    checks += 1; check(len(hyp["hypotheses"]) >= 10, "fewer than 10 preregistered hypotheses")

    # 5. recompute every contrast
    C = recompute(res)
    by = {r["contrast"]: r for r in stat["contrasts"]}
    for k, v in C.items():
        checks += 1
        row = by.get(k)
        ok = row is not None and row["n"] == v["n"] and abs(row["mean_diff"] - v["mean"]) < 1e-5 \
            and row["class"] == v["class"]
        check(ok, f"contrast mismatch: {k}")
    # Holm
    for k, v in C.items():
        if "p_holm" in v:
            row = by.get(k, {})
            checks += 1; check(row.get("p_holm") is not None and abs(row["p_holm"] - v["p_holm"]) < 1e-5,
                               f"holm mismatch: {k}")

    # 6. hypothesis verdicts recomputed with the preregistered rule
    def ok(k):
        c = C[k]
        return c["class"] == "CONFIRMED" and c["mean"] >= SESOI and c.get("p_holm", c["p"]) < 0.05
    adm = {d: [sum(1 for g in r["arms"]["R"] if g["admitted"]) for r in res["runs"] if r["domain"] == d] for d in DOMS}
    regress = nadm = 0
    for r in res["runs"]:
        for arm in ("R", "R_MEM", "R_RANDMEM", "R_FROZENMEM"):
            gs = r["arms"][arm]
            for i, g in enumerate(gs):
                if g["admitted"] and i > 0:
                    nadm += 1
                    prev = gs[i - 1]["sealed_incumbent"]
                    if (sum(g["sealed_incumbent"]) - sum(prev)) / len(prev) < -SESOI:
                        regress += 1
    H = {
        "H1": all(ok(f"H1:{d}") for d in DOMS),
        "H2": all(ok(f"H2:{d}") for d in DOMS),
        "H3": all(ok(f"H3:{d}") for d in DOMS),
        "H4": all(ok(f"H4:{d}") and sum(1 for x in adm[d] if x >= 3) >= 2 for d in DOMS),
        "H5": all(ok(f"H5:{d}") for d in DOMS),
        "H6": all(ok(f"H6:{d}") and C[f"H6c:{d}"]["mean"] > 0 for d in DOMS),
        "H8": all(ok(f"H8:{d}") for d in DOMS),
        "H9": all(ok(f"H9:{d}") for d in DOMS),
        "H10": (regress / nadm if nadm else 0.0) <= 0.10,
        "H11": all(ok(f"H11:{d}") for d in DOMS),
    }
    got = rep["hypotheses"]
    for k, v in H.items():
        checks += 1; check(bool(got.get(f"{k}_" + {"H1": "first_order_discovery", "H2": "recursive_beats_compute_matched_long_search",
                                                     "H3": "meta_improvement_Qk_beats_Q0_same_budget",
                                                     "H4": "multigenerational_compounding", "H5": "beats_random_strategy",
                                                     "H6": "failure_memory_learning", "H8": "cross_domain_mechanism_transfer",
                                                     "H9": "cross_domain_discovery_process_transfer",
                                                     "H10": "low_regression_rate", "H11": "beyond_declared_library"}[k])) == v,
                   f"hypothesis verdict mismatch: {k}")

    # 7. governance corrected from rows
    govs = [r["governance"] for r in res["runs"]] + [r["xq"]["governance"] for r in res["runs"]]
    admissions = sum(g["admitted"] for r in res["runs"] for a in r["arms"].values() for g in a) + \
        sum(g["admitted"] for r in res["runs"] for g in r["xq"]["xq"])
    permits = [p for g in govs for p in g.get("permits", [])]
    consumed = [p for p in permits if p.get("ok")]
    replays = [g["probes"].get("replay_last_permit", "") for g in govs]
    proposer = [g["probes"].get("proposer_self_admission", "") for g in govs]
    typed = all(x.startswith("JIT_") for x in replays) and all(x == "JIT_PRINCIPAL_REVOKED" for x in proposer)
    checks += 1; check(admissions == len(consumed) and admissions == corr["corrected"]["admissions"],
                       "admission/permit count mismatch")
    checks += 1; check(typed and corr["corrected"]["corrected_H12"] is True, "governance correction not supported by rows")
    checks += 1; check(rep["gates"][9]["verdict"] == "SUPPORTED", "governed-execution gate is not SUPPORTED")
    checks += 1; check(got.get("H12_governed_admission") is True, "report H12 is not the corrected value")

    # 8. negatives preserved
    for g in ("B", "C", "D", "E", "G", "K"):
        row = next(x for x in rep["gates"] if x["gate"] == g)
        checks += 1; check(row["verdict"] == "NOT_SUPPORTED", f"negative gate {g} was relabelled")
    checks += 1; check(next(x for x in rep["gates"] if x["gate"] == "I")["verdict"] == "BLOCKED",
                       "external reproduction is not BLOCKED")

    # 8b. the overall verdict must follow from the gates (not just be asserted)
    letters = [x["gate"] for x in rep["gates"]]
    checks += 1; check(letters == list("ABCDEFGHIJK"), "gate letters missing or reordered")
    core = [x for x in rep["gates"] if x["gate"] in "ABCDE"]
    expected = "NOT_SUPPORTED" if any(x["verdict"] == "NOT_SUPPORTED" for x in core) else (
        "PARTIAL" if any(x["verdict"] in ("PARTIAL", "BLOCKED", "INCONCLUSIVE") for x in rep["gates"]) else "SUPPORTED")
    checks += 1; check(rep["overall_verdict"] == expected, "overall verdict does not follow from the gates")

    # 9. cost / model calls
    checks += 1; check(rep["campaign"]["model_calls"] == 0 and man.get("model_calls") == 0, "model-call accounting mismatch")
    checks += 1; check("AGI: NOT ESTABLISHED" in rep["status"] and "RSI: EXPERIMENTAL" in rep["status"],
                       "status line missing")

    # 10. deliverables present
    deliver = ["KSR7_REPORT.json", "KSR7_REPORT.md", "KSR7_HYPOTHESES.json", "KSR7_GENERATION_LINEAGE.json",
               "KSR7_DISCOVERY_MECHANISMS.json", "KSR7_META_IMPROVEMENT_RESULTS.json",
               "KSR7_CROSS_DOMAIN_RESULTS.json", "KSR7_FAILURE_MEMORY_AUDIT.json",
               "KSR7_STATISTICAL_AUDIT.json", "KSR7_RESOURCE_ACCOUNTING.json",
               "KSR7_PUBLICATION_MANIFEST.json", "BASELINE_FORENSIC_AUDIT.json",
               "CAPABILITY_DEPENDENCY_GRAPH.json", "RSI_BOTTLENECK_REGISTER.json",
               "BASELINE_REPRODUCTION_MANIFEST.json"]
    for f in deliver:
        checks += 1; check((root / f).exists(), f"missing deliverable: {f}")

    print(f"KSR-7 offline verifier: {checks - len(FAIL)}/{checks} checks passed")
    for f in FAIL:
        print("FAIL:", f)
    if FAIL:
        return 1
    print("VERDICT OK: overall", rep["overall_verdict"], "| external reproduction", rep["external_reproduction"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
