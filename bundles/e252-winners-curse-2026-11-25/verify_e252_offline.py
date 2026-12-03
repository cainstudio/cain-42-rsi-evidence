#!/usr/bin/env python3
"""E252 standalone offline verifier (stdlib + cryptography; imports no CAIN code).
Usage: python3 -I verify_e252_offline.py <bundle_dir>"""
import hashlib, json, math, sys
from pathlib import Path
S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = {"engine.py", "stats.py", "run.py", "prereg.py", "export_rows.py"}
EXTRA = {"E252_MANIFEST.json", "E252_SIGNED_BODY.json", "E252_VERIFICATION_RESULTS.json", "MANIFEST.json", "MERKLE_ROOT.txt",
         "PUBLICATION.json", "E252_OMEGA_SEAL.json", "E252_TAMPER_RESULTS.json"}


def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 300, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > FPMIN else FPMIN); h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; d = d if abs(d) > FPMIN else FPMIN
        c = 1 + aa / c; c = c if abs(c) > FPMIN else FPMIN
        d = 1 / d; h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; d = d if abs(d) > FPMIN else FPMIN
        c = 1 + aa / c; c = c if abs(c) > FPMIN else FPMIN
        d = 1 / d; de = d * c; h *= de
        if abs(de - 1) < EPS: break
    return h


def betainc(a, b, x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lb) * _betacf(a, b, x) / a
    return 1 - math.exp(lb) * _betacf(b, a, 1 - x) / b


def t_sf(t, df):
    """P(T > t) for Student t."""
    x = df / (df + t * t)
    p = 0.5 * betainc(df / 2, 0.5, x)
    return p if t > 0 else 1 - p


def paired(diffs):
    n = len(diffs); m = sum(diffs) / n
    v = sum((d - m) ** 2 for d in diffs) / (n - 1) if n > 1 else 0.0
    se = math.sqrt(v / n) if v > 0 else 0.0
    if se == 0:
        return {"n": n, "mean": m, "se": 0.0, "t": 0.0, "p_one_sided": 1.0 if m <= 0 else 0.0,
                "ci95": [m, m]}
    t = m / se; p = t_sf(t, n - 1)
    # 1.96 normal approximation for the CI half-width (n >= 40 everywhere it is reported)
    return {"n": n, "mean": m, "se": se, "t": t, "p_one_sided": p, "ci95": [m - 1.96 * se, m + 1.96 * se]}


def fisher_one_sided_less(a, n1, b, n2):
    """P(X <= a) for hypergeometric: a events of n1 in group 1, b of n2 in group 2 (tests rate1 < rate2)."""
    K = a + b; N = n1 + n2
    def lc(n, k): return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
    tot = lc(N, n1)
    lo = max(0, K - n2)
    return min(1.0, sum(math.exp(lc(K, x) + lc(N - K, n1 - x) - tot) for x in range(lo, a + 1)))


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0.0] * len(ps); run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i])); adj[i] = run
    return adj


def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def mean(x): return sum(x) / len(x)
def gkey(t): return json.dumps(t, sort_keys=True)
def r6(xs): return [round(x, 6) for x in xs]
def merkle(paths):
    leaves = sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2: leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0]


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else "."); c = []
    def ck(n, ok, d=""): c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})
    man = json.loads((B / "E252_MANIFEST.json").read_text())
    ck("status line", man.get("status") == S)
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]), canon(body)); ck("signature", True)
    except Exception as ex: ck("signature", False, ex)
    files = man.get("files", {})
    ck("files present", all((B / k).exists() for k in files))
    ck("file hashes", not [k for k, h in files.items() if (B / k).exists() and sha((B / k).read_bytes()) != h])
    ck("merkle root", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts}
    ck("no unlisted files", not (present - set(files) - EXTRA), sorted(present - set(files) - EXTRA)[:5])
    ck("engine source withheld", not any(Path(p).name in ENG for p in present))
    pre = json.loads((B / "E252_PREREGISTRATION.json").read_text()); frz = json.loads((B / "E252_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E252_RUN_REPORT.json").read_text()); salts = json.loads((B / "E252_SALTS_REVEALED.json").read_text())["sealed"]
    ck("prereg hash = freeze", sha((B / "E252_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"] == rep["preregistration_sha256"])
    ck("frozen before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", [sha(bytes.fromhex(s)) for s in salts] == pre["sealed_salt_commitments_sha256"])
    ck("external review not faked", json.loads((B / "E252_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")
    ck("no model calls", rep["resources"]["model_calls"] == 0 and rep["resources"]["api_spend_usd"] == 0)
    C = rep["constants"]; LIN, GENS = C["LIN"], C["GENS"]; G0 = {"n_init": 8, "repeats": 1, "temper": 1.0, "stop_margin": 2.0, "max_q": 64}
    # checkpoint chains and acceptance decisions
    nchk = 0; dec_bad = []
    for si in (0, 1):
        for rule in ("NAIVE", "SPLIT"):
            for l in range(LIN):
                chain = "0" * 64; champ = G0; lid = f"salt{si}/{rule}/L{l}"
                for g in range(1, GENS + 1):
                    rec = json.loads((B / "checkpoints" / f"salt{si}" / rule / f"L{l}" / f"gen{g}.json").read_text())
                    h = sha((chain + json.dumps({k: v for k, v in rec.items() if k != "hash"}, sort_keys=True)).encode())
                    if rec["prev"] != chain or rec["hash"] != h or rec["parent"] != champ: dec_bad.append(f"{lid} g{g} chain")
                    cm = [mean(x) for x in rec["cand_dev"]]; best = max(range(len(cm)), key=lambda i: (cm[i], -i))
                    if rule == "NAIVE":
                        prom = cm[best] > mean(rec["parent_dev"])
                    else:
                        st = paired([a - b for a, b in zip(rec["best_conf"], rec["parent_conf"])]); prom = st["mean"] > 0 and st["p_one_sided"] < 0.05
                        if len(rec["best_conf"]) != C["CONF_N"] or any(len(x) != C["SEL_N"] for x in rec["cand_dev"]): dec_bad.append(f"{lid} g{g} sizes")
                    if best != rec["best"] or prom != rec["promote"]: dec_bad.append(f"{lid} g{g} decision")
                    champ = rec["candidates"][best] if prom else rec["parent"]
                    if champ != rec["champion"] or champ != rep["champions"][lid][g - 1]: dec_bad.append(f"{lid} g{g} champion")
                    chain = rec["hash"]; nchk += 1
                if chain != rep["checkpoint_heads"][lid]: dec_bad.append(f"{lid} head")
    ck(f"checkpoint chains + acceptance decisions recomputed ({nchk} generations)", not dec_bad, dec_bad[:5])
    rows = json.loads((B / "E252_SEALED_ROWS.json").read_text()); ck("same-code re-execution reproduced run aggregates", rows["reproduced_run_aggregates"] is True)
    R = rows["rows"]
    ck("sealed row lengths", all(len(v) == C["NSEALED"] for s in R.values() for v in s.values()))
    arms = {}
    for si in (0, 1):
        Rs = R[f"salt{si}"]; a = {"G0": {"pt": Rs[gkey(G0)], "lm": None}}
        for rule in ("NAIVE", "SPLIT"):
            fin = [Rs[gkey(rep["champions"][f"salt{si}/{rule}/L{l}"][-1])] for l in range(LIN)]
            a[rule] = {"pt": r6([mean(x) for x in zip(*fin)]), "lm": [mean(x) for x in fin],
                       "gen": [r6([mean(x) for x in zip(*[Rs[gkey(G0 if g == 0 else rep["champions"][f"salt{si}/{rule}/L{l}"][g - 1])] for l in range(LIN)])]) for g in range(GENS + 1)]}
        fr = [Rs[gkey(rep["randsearch_finals"][f"salt{si}/L{l}"])] for l in range(LIN)]
        a["RANDSEARCH"] = {"pt": r6([mean(x) for x in zip(*fr)]), "lm": [mean(x) for x in fr]}
        arms[si] = a
        for rule in ("NAIVE", "SPLIT"):
            ck(f"salt{si} {rule} per-generation rows", a[rule]["gen"] == rep["arms"][f"salt{si}"][rule]["per_generation_sealed_avg"])
        for k in a:
            ck(f"salt{si} {k} sealed mean", abs(mean(a[k]["pt"]) - rep["arms"][f"salt{si}"][k]["sealed_mean"]) < 1e-9)
    def vs(a, x, y):
        lm = a[x]["lm"]; lb = a[y]["lm"] or [mean(a[y]["pt"])] * len(lm)
        st = paired([p - q for p, q in zip(a[x]["pt"], a[y]["pt"])]); st["lineages_positive"] = sum(1 for p, q in zip(lm, lb) if p - q > 0); return st
    H = {}
    fam = {"H1_split_gt_G0": vs(arms[0], "SPLIT", "G0"), "H3_split_gt_naive": vs(arms[0], "SPLIT", "NAIVE"), "H6_split_gt_randsearch": vs(arms[0], "SPLIT", "RANDSEARCH")}
    for (k, v), pa in zip(fam.items(), holm([v["p_one_sided"] for v in fam.values()])):
        H[k] = "SUPPORTED" if (v["mean"] > 0 and pa < 0.05 and v["lineages_positive"] >= 6) else "NOT_SUPPORTED"
        ck(f"{k} recomputed", H[k] == rep["hypotheses"][k]["verdict"] and abs(v["mean"] - rep["hypotheses"][k]["mean"]) < 1e-9, f"{H[k]} mean={v['mean']:.5f} p_holm={pa:.3g} pos={v['lineages_positive']}")
    fp = {}
    for rule in ("NAIVE", "SPLIT"):
        n = bad = 0
        for si in (0, 1):
            for l in range(LIN):
                for g in range(1, GENS + 1):
                    rec = json.loads((B / "checkpoints" / f"salt{si}" / rule / f"L{l}" / f"gen{g}.json").read_text())
                    if rec["promote"]:
                        n += 1; bad += mean(R[f"salt{si}"][gkey(rec["champion"])]) <= mean(R[f"salt{si}"][gkey(rec["parent"])])
        fp[rule] = (n, bad)
        gains = []
        for si in (0, 1):
            for l in range(LIN):
                for g in range(1, GENS + 1):
                    rec = json.loads((B / "checkpoints" / f"salt{si}" / rule / f"L{l}" / f"gen{g}.json").read_text())
                    if rec["promote"]: gains.append(round(mean(R[f"salt{si}"][gkey(rec["champion"])]) - mean(R[f"salt{si}"][gkey(rec["parent"])]), 9))
        ck(f"{rule} false-promotion gains match rows", sorted(gains) == sorted(round(x["sealed_gain"], 9) for x in rep["false_promotion_rows"][rule]))
    if fp["SPLIT"][0] == 0: H["H2_fewer_false_promotions"] = "NOT_TESTABLE"
    else:
        p = fisher_one_sided_less(fp["SPLIT"][1], fp["SPLIT"][0], fp["NAIVE"][1], fp["NAIVE"][0])
        lower = fp["NAIVE"][0] > 0 and fp["SPLIT"][1] / fp["SPLIT"][0] < fp["NAIVE"][1] / fp["NAIVE"][0]
        H["H2_fewer_false_promotions"] = "SUPPORTED" if (lower and p < 0.05) else "NOT_SUPPORTED"
    ck("H2 recomputed", H["H2_fewer_false_promotions"] == rep["hypotheses"]["H2_fewer_false_promotions"]["verdict"], f"{fp}")
    ga = arms[0]["SPLIT"]["gen"]; ups = downs = 0
    for g in range(1, GENS + 1):
        st = paired([x - y for x, y in zip(ga[g], ga[g - 1])]); dn = paired([y - x for x, y in zip(ga[g], ga[g - 1])])
        ups += st["mean"] > 0 and st["p_one_sided"] < 0.05; downs += st["mean"] < 0 and dn["p_one_sided"] < 0.05
    H["H4_compounding"] = "SUPPORTED" if (ups >= 2 and downs == 0) else "NOT_SUPPORTED"
    ck("H4 recomputed", H["H4_compounding"] == rep["hypotheses"]["H4_compounding"]["verdict"], f"up={ups} down={downs}")
    r = vs(arms[1], "SPLIT", "G0"); H["H5_replication"] = "SUPPORTED" if (r["mean"] > 0 and r["p_one_sided"] < 0.05 and r["lineages_positive"] >= 6) else "NOT_SUPPORTED"
    ck("H5 recomputed", H["H5_replication"] == rep["hypotheses"]["H5_replication"]["verdict"], f"mean={r['mean']:.5f} p={r['p_one_sided']:.3g} pos={r['lineages_positive']}")
    core = all(H[k] == "SUPPORTED" for k in ("H1_split_gt_G0", "H2_fewer_false_promotions", "H3_split_gt_naive", "H5_replication"))
    verdict = ("CORRECTED_RSI_SUPPORTED" + ("_COMPOUNDING" if H["H4_compounding"] == "SUPPORTED" else "")) if core else ("PARTIAL" if H["H1_split_gt_G0"] == "SUPPORTED" else "NOT_SUPPORTED")
    ck("verdict recomputed", verdict == rep["verdict"] == man.get("label"), f"{verdict} vs {rep['verdict']}")
    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e252.verify.v1", "checks": len(c), "passed": passed, "failed": [x for x in c if not x["ok"]], "verdict": verdict, "hypotheses": H}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
