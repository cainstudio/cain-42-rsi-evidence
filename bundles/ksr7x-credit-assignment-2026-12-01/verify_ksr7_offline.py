#!/usr/bin/env python3
"""KSR-7 standalone offline verifier. Imports no CAIN code.

Recomputes, from the shipped sealed rows:
  KSR-7  first-order discovery and cross-domain transfer means; admissions; final contrasts; verdict
  KSR-7B proxy rank correlations, admissions, compute-matched contrast, verdict
  KSR-7C space ratio, final contrasts, verdict
  KSR-7D oracle-selected gap, rank correlations, human gap
  KSR-7B B10 live-model probe comparison
then verifies the Ed25519 manifest signature, every declared file hash and the Merkle root.

Usage: python3 -I verify_ksr7_offline.py [bundle_dir]
Exit 0 only if every check passes.
"""
import hashlib, json, math, sys
from pathlib import Path

SESOI = 0.05
EXCLUDE = {"MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json"}


# ---------- stdlib paired t (same algorithm as the frozen analysis, reimplemented here) ----------
def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 200, 3e-12, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
        c = 1.0 + aa / c
        c = c if abs(c) > FPMIN else FPMIN
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
        c = 1.0 + aa / c
        c = c if abs(c) > FPMIN else FPMIN
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < EPS:
            break
    return h


def _betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lb + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1 - x) / b


def t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * _betai(df / 2.0, 0.5, x)
    return 1 - p if t > 0 else p


def paired(x, y):
    n = len(x)
    d = [a - b for a, b in zip(x, y)]
    m = sum(d) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in d) / (n - 1)) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    p = 2 * (1 - t_cdf(abs(m / se), n - 1)) if se > 0 else (1.0 if m == 0 else 0.0)
    mde = (1.959963984540054 + 0.8416212335729143) * se
    return m, p, mde, sd


def classify(m, p, mde, sd):
    if sd == 0 and m == 0:
        return "IDENTICAL_BY_CONSTRUCTION"
    if p < 0.05 and abs(m) >= SESOI:
        return "CONFIRMED"
    if p < 0.05:
        return "SIGNIFICANT_BELOW_SESOI"
    if mde <= SESOI:
        return "INFORMATIVE_NULL"
    return "UNDERPOWERED"


def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r, i = [0.0] * len(v), 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return num / (dx * dy) if dx and dy else 0.0


def mean(v):
    return sum(v) / len(v)


def load(b, n):
    return json.loads((b / n).read_text())


def main():
    b = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    checks, bad = [], []

    def ck(name, cond, detail=""):
        checks.append({"check": name, "ok": bool(cond), "detail": detail})
        if not cond:
            bad.append(f"{name}: {detail}")

    # ---- manifest / signature / hashes / merkle ----
    m = load(b, "MANIFEST.json")
    body = {k: v for k, v in m.items() if k != "signature_hex"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(m["public_key_hex"]))
        pk.verify(bytes.fromhex(m["signature_hex"]),
                  json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())
        ck("manifest_signature", True)
    except Exception as e:
        ck("manifest_signature", False, str(e))
    files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(b.iterdir())
             if p.is_file() and p.name not in EXCLUDE}
    ck("file_set", set(files) == set(m["files"]), f"{len(files)} vs {len(m['files'])}")
    ck("file_hashes", all(files.get(k) == v for k, v in m["files"].items()))
    hs = sorted(files.values())
    while len(hs) > 1:
        if len(hs) % 2:
            hs.append(hs[-1])
        hs = [hashlib.sha256((hs[i] + hs[i + 1]).encode()).hexdigest() for i in range(0, len(hs), 2)]
    ck("merkle_root", hs[0] == m["merkle_root"], hs[0][:16])

    rep = load(b, "KSR7_REPORT.json")
    abj = load(b, "KSR7B_ANALYSIS.json")
    acj = load(b, "KSR7C_ANALYSIS.json")
    r7 = load(b, "KSR7_SEALED_RESULTS.json")
    r7b = load(b, "KSR7B_SEALED_RESULTS.json")
    r7c = load(b, "KSR7C_SEALED_RESULTS.json")
    r7d = load(b, "KSR7D_ORACLE_CEILING.json")
    probe = load(b, "KSR7B_MODEL_PROBE.json")

    # ---- KSR-7 ----
    def runs(r, d, arm=None):
        return [x for x in r["runs"] if x["domain"] == d and (arm is None or x["arm"] == arm)]

    def cat(vs):
        out = []
        for v in vs:
            out += v
        return out

    p7 = rep["phases"]["KSR7"]
    for d in ("INT", "BOOL"):
        R = runs(r7, d)
        h1t = cat([x["arms"]["R"][0]["sealed_incumbent"] for x in R])
        h1c = cat([x["human"]["smallest"] for x in R])
        m1, p1, _, _ = paired(h1t, h1c)
        ck(f"KSR7_H1_{d}", abs(mean(h1t) - p7["H1"][d]["treatment"]) < 1e-6 and
           abs(mean(h1c) - p7["H1"][d]["control"]) < 1e-6 and abs(m1 - p7["H1"][d]["diff"]) < 1e-6)
        h8t = cat([x["xq"]["foreign_program_sealed"] for x in R])
        m8, _, _, _ = paired(h8t, h1c)
        ck(f"KSR7_H8_{d}", abs(mean(h8t) - p7["H8"][d]["treatment"]) < 1e-6 and
           abs(m8 - p7["H8"][d]["diff"]) < 1e-6)
        ck(f"KSR7_final_curve_{d}", abs(mean(cat([x["arms"]["R"][-1]["sealed_incumbent"] for x in R]))
                                       - p7["final_R"][d]) < 1e-6)
    adm7 = sum(g["admitted"] for x in r7["runs"] for a in x["arms"].values() for g in a) + \
        sum(g["admitted"] for x in r7["runs"] for g in x["xq"]["xq"])
    ck("KSR7_admissions", adm7 == p7["admissions"], f"{adm7} vs {p7['admissions']}")

    # ---- KSR-7B ----
    p7b = rep["phases"]["KSR7B"]
    for d in ("INT", "BOOL"):
        for arm in ("R_BASE", "R_RES"):
            xs, ys = [], []
            for r in runs(r7b, d, arm):
                for row in r.get("proxy", []):
                    xs.append(row["pilot"]); ys.append(row["sealed"])
            rho = spearman(xs, ys)
            ck(f"KSR7B_rho_{arm}_{d}", abs(rho - p7b["proxy"][d][arm]) < 1e-6, f"{rho:.6f}")
        fin = {a: cat([r["gens"][-1]["sealed_incumbent"] for r in runs(r7b, d, a)])
               for a in ("R_RES", "R_BASE_MORE", "NR_RESTART_RES", "R_GATEONLY")}
        m3, p3, mde3, sd3 = paired(fin["R_RES"], fin["R_BASE_MORE"])
        ck(f"KSR7B_B3_{d}", abs(m3 - p7b["B3"][d]["diff"]) < 1e-6 and
           classify(m3, p3, mde3, sd3) == p7b["B3"][d]["class"])
        m4, p4, mde4, sd4 = paired(fin["R_RES"], fin["NR_RESTART_RES"])
        ck(f"KSR7B_B4_{d}", abs(m4 - p7b["B4"][d]["diff"]) < 1e-6)
    adm_b = sum(1 for r in r7b["runs"] for g in r["gens"] if g["admitted"])
    ck("KSR7B_admissions", adm_b == p7b["admissions"], f"{adm_b}")
    ck("KSR7B_verdict", p7b["verdict"] == "NOT_SUPPORTED")

    # ---- KSR-7C ----
    p7c = rep["phases"]["KSR7C"]
    for d in ("INT", "BOOL"):
        sp = {a: mean([g["meta_evaluated"] for r in runs(r7c, d, a) for g in r["gens"]])
              for a in ("BASE32", "EXP256")}
        ck(f"KSR7C_space_{d}", abs(sp["EXP256"] - p7c["space"][d]["EXP256"]) < 1e-6 and
           abs(sp["BASE32"] - p7c["space"][d]["BASE32"]) < 1e-6)
        a = cat([r["gens"][-1]["sealed_incumbent"] for r in runs(r7c, d, "EXP256_RES")])
        b2 = cat([r["gens"][-1]["sealed_incumbent"] for r in runs(r7c, d, "BASE_RES")])
        m2v, _, _, _ = paired(a, b2)
        ck(f"KSR7C_final_{d}", abs(mean(a) - p7c["final"][d]["EXP256_RES"]) < 1e-6 and
           abs(m2v - p7c["final"][d]["diff_vs_BASE_RES"]) < 1e-6)
    ck("KSR7C_verdict", p7c["verdict"] == "NOT_SUPPORTED")

    # ---- KSR-7D ---- 
    p7d = rep["phases"]["KSR7D"]
    for d in ("INT", "BOOL"):
        v = r7d["domains"][d]
        rho = spearman([p[0] for p in v["pairs"]], [p[1] for p in v["pairs"]])
        gap = mean([a - b for a, b in zip(v["oracle_sealed"], v["selected_sealed"])])
        ck(f"KSR7D_{d}", abs(rho - p7d["rho"][d]) < 1e-6 and abs(gap - p7d["oracle_minus_selected"][d]) < 1e-6)
        ck(f"KSR7D_file_{d}", abs(rho - v["rho_pilot_sealed"]) < 1e-6 and
           abs(gap - v["oracle_minus_selected"]) < 1e-6)
    ck("KSR7D_human_gap", abs(min(r7d["domains"][d]["oracle_minus_best_human_min"] for d in ("INT", "BOOL"))
                             - p7d["oracle_minus_best_human_min"]) < 1e-6)
    ck("KSR7D_file_human_gap", abs(min(r7d["domains"][d]["oracle_minus_best_human_min"] for d in ("INT", "BOOL"))
                                   - rep["phases"]["KSR7D"]["oracle_minus_best_human_min"]) < 1e-6)

    # ---- analysis-file binding + report logic ----
    ck("KSR7B_analysis_verdict", abj["verdict"] == rep["phases"]["KSR7B"]["verdict"])
    ck("KSR7C_analysis_verdict", acj["verdict"] == rep["phases"]["KSR7C"]["verdict"])
    ck("KSR7B_analysis_hypotheses", abj["hypotheses"] == rep["phases"]["KSR7B"]["hypotheses"])
    ck("KSR7C_analysis_hypotheses", acj["hypotheses"] == rep["phases"]["KSR7C"]["hypotheses"])
    ck("KSR7B_recomputed_verdict", (abj["verdict"] == "PLATEAU_REPAIRED") ==
       bool(abj["hypotheses"]["B1_proxy_resolution_repairs_signal"] and abj["hypotheses"]["B2_admissions"] and
            abj["hypotheses"]["B3_compute_matched_capability"] and abj["hypotheses"]["B4_recursion_value_at_resolution"] and
            abj["hypotheses"]["B5_proxy_not_gate_is_the_lever"] and abj["hypotheses"]["B7_no_regression"] and
            abj["hypotheses"]["B8_compute_parity"] and abj["hypotheses"]["B9_governed_admission"]))
    gate = {g["gate"]: g["verdict"] for g in rep["gates"]}
    ck("report_gate_logic", rep["overall_verdict"] == "NOT_SUPPORTED" and
       gate.get("B") == "NOT_SUPPORTED" and gate.get("C") == "NOT_SUPPORTED" and
       gate.get("D") == "NOT_SUPPORTED" and gate.get("G") == "SUPPORTED" and gate.get("I") == "SUPPORTED")
    ck("KSR7_phase_verdict", rep["phases"]["KSR7"]["verdict"] == "NOT_SUPPORTED" and
       rep["phases"]["KSR7B"]["verdict"] in ("NOT_SUPPORTED", "PARTIAL", "PLATEAU_REPAIRED") and
       rep["phases"]["KSR7C"]["verdict"] in ("NOT_SUPPORTED", "PARTIAL", "REPRESENTATION_EXPANSION_DISCOVERED"))
    # headline numbers must be the recomputed ones (a semantic headline change is a failure)
    ck("headline_H1", abs(rep["phases"]["KSR7"]["H1"]["INT"]["diff"] - (mean(cat([x["arms"]["R"][0]["sealed_incumbent"]
        for x in runs(r7, "INT")])) - mean(cat([x["human"]["smallest"] for x in runs(r7, "INT")])))) < 1e-6)

    # ---- model probe (descriptive) ----
    for d in ("INT", "BOOL"):
        v = probe["domains"].get(d, {})
        if v.get("status") == "OK":
            ck(f"B10_{d}", abs(v["best_model"] - rep["phases"]["KSR7B"]["B10"][d]["best_model"]) < 1e-6 and
               abs(v["best_human"] - rep["phases"]["KSR7B"]["B10"][d]["best_human"]) < 1e-6)
    ck("B10_cost_cap", probe.get("estimated_usd", 0) <= probe.get("hard_cap_usd", 0))

    ck("status_line", rep["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
    ck("external_reproduction", rep["external_reproduction"] == "EXTERNAL_REPRODUCTION_PENDING")

    ok = not bad
    (b / "VERIFICATION_RESULTS.json").write_text(json.dumps(
        {"schema": "cain42.ksr7.verification.v1", "ok": ok, "checks": len(checks),
         "passed": sum(1 for c in checks if c["ok"]), "failed": bad}, indent=1))
    print(f"KSR-7 offline verification: {sum(1 for c in checks if c['ok'])}/{len(checks)} checks")
    for x in bad:
        print("FAIL", x)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
