"""Standalone verifier for the CROWN improver-selection bundle (stdlib only; no CAIN imports).

For CROWN-1, CROWN-1b and CROWN-2 it checks: every file hash and the Merkle root in
MANIFEST.json; revealed salts match the preregistered commitments; the rows use those
salts; every reported hypothesis and verdict equals a fresh re-analysis of the raw rows;
CROWN-2 API accounting sums to the report; no API-key-like string appears anywhere.
Record-level: the engine source is withheld (its SHA-256 is in each preregistration).
Usage: python3 -I verify_crown_offline.py <bundle_dir>    exit 0 = all checks pass
"""
import hashlib, json, math, os, statistics as st, sys

bd = sys.argv[1] if len(sys.argv) > 1 else "."
fails, n = [], [0]


def ok(c, m):
    n[0] += 1
    if not c:
        fails.append(m)


J = lambda f: json.load(open(os.path.join(bd, f)))
man = J("MANIFEST.json")
for f, h in man["files"].items():
    ok(hashlib.sha256(open(os.path.join(bd, f), "rb").read()).hexdigest() == h, f"hash {f}")
L = [bytes.fromhex(man["files"][f]) for f in sorted(man["files"])]
while len(L) > 1:
    L = [hashlib.sha256(L[i] + (L[i + 1] if i + 1 < len(L) else L[i])).digest() for i in range(0, len(L), 2)]
ok(L[0].hex() == man["merkle_root"], "merkle root")
ok(open(os.path.join(bd, "MERKLE_ROOT.txt")).read().strip() == man["merkle_root"], "MERKLE_ROOT.txt")
for f in os.listdir(bd):
    if os.path.isfile(os.path.join(bd, f)):
        ok(("sk" + "-ant-").encode() not in open(os.path.join(bd, f), "rb").read(), f"api-key-like string in {f}")


def ci(xs):
    m, s = st.mean(xs), st.stdev(xs)
    h = (2.201 if len(xs) == 12 else 2.0) * s / math.sqrt(len(xs))
    return {"mean": round(m, 5), "lo": round(m - h, 5), "hi": round(m + h, 5), "n": len(xs)}


def slope(ys):
    xs = list(range(1, len(ys) + 1)); mx, my = st.mean(xs), st.mean(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def late(l, a):
    return st.mean(r["sealed"][a] for r in l["rows"] if r["gen"] >= 3)


def by_salt(Ls, a, b):
    return {s: round(st.mean(late(l, a) - late(l, b) for l in Ls if l["salt"] == s), 5) for s in sorted({l["salt"] for l in Ls})}


def crown1(d):
    Ls = d["lineages"]; dif = lambda a, b: [late(l, a) - late(l, b) for l in Ls]
    h1, h1s = ci(dif("B", "A")), by_salt(Ls, "B", "A")
    h2 = ci([slope([r["sealed"]["B"] - r["sealed"]["D"] for r in l["rows"]]) - slope([r["sealed"]["A"] - r["sealed"]["D"] for r in l["rows"]]) for l in Ls])
    h3, h4 = ci(dif("B", "C")), ci(dif("A", "D"))
    rb, rd = st.mean(l["retention_gen1"]["B"] for l in Ls), st.mean(l["retention_gen1"]["D"] for l in Ls)
    v = lambda x: "SUPPORTED" if x else "NOT_SUPPORTED"
    H = {"H1_primary": v(h1["lo"] > 0 and all(x > 0 for x in h1s.values())), "H2_compounding": v(h2["lo"] > 0),
         "H3_B_vs_random": v(h3["lo"] > 0), "H4_first_order": v(h4["lo"] > 0), "H5_retention": v(rb >= rd - 0.02)}
    nums = {"H1_primary": h1, "H2_compounding": h2, "H3_B_vs_random": h3, "H4_first_order": h4}
    verdict = "CLADE_SELECTION_COMPOUNDS" if H["H1_primary"] == H["H2_compounding"] == "SUPPORTED" else ("NOT_SUPPORTED" if H["H1_primary"] != "SUPPORTED" else "PARTIAL")
    return H, nums, verdict


def crown2(d):
    Ls = d["lineages"]
    h1, h1s = ci([late(l, "M") - late(l, "A") for l in Ls]), by_salt(Ls, "M", "A")
    h2 = ci([slope([r["sealed"]["M"] - r["sealed"]["D"] for r in l["rows"]]) - slope([r["sealed"]["A"] - r["sealed"]["D"] for r in l["rows"]]) for l in Ls])
    h3 = ci([late(l, "M") - late(l, "D") for l in Ls])
    calls = [c for l in Ls for c in l["calls"]]
    fills = sum(l["random_fills"] for l in Ls); slots = len(calls) * 12
    v = lambda x: "SUPPORTED" if x else "NOT_SUPPORTED"
    H = {"H1_primary": v(h1["lo"] > 0 and all(x > 0 for x in h1s.values())), "H2_growing_advantage": v(h2["lo"] > 0),
         "H3_M_vs_frozen": v(h3["lo"] > 0), "H4_validity": v((slots - fills) / slots >= 0.9)}
    nums = {"H1_primary": h1, "H2_growing_advantage": h2, "H3_M_vs_frozen": h3}
    cost = round(sum(c.get("cost_usd", 0) for c in calls), 4)
    return H, nums, ("CLAUDE_PROPOSER_SUPPORTED" if H["H1_primary"] == "SUPPORTED" else "NOT_SUPPORTED"), cost, len(calls)


for P, fn in (("CROWN1", crown1), ("CROWN1B", crown1), ("CROWN2", crown2)):
    pre, rows, rep, salts = J(f"{P}_PREREGISTRATION.json"), J(f"{P}_ROWS.json"), J(f"{P}_REPORT.json"), J(f"{P}_SALTS_REVEALED.json")
    ok([hashlib.sha256(s.encode()).hexdigest() for s in salts] == pre["salt_commitments"], f"{P} salt commitments")
    ok(sorted({l["salt"] for l in rows["lineages"]}) == sorted(salts), f"{P} rows use committed salts")
    res = fn(rows)
    H, nums, verdict = res[0], res[1], res[2]
    for k, val in H.items():
        ok(rep["hypotheses"][k]["verdict"] == val, f"{P} {k} verdict")
    for k, val in nums.items():
        got = [x for x in rep["hypotheses"][k].values() if isinstance(x, dict) and "mean" in x][0]
        ok(got == val, f"{P} {k} numbers")
    ok(rep["verdict"] == verdict, f"{P} verdict")
    if P == "CROWN2":
        ok(abs(rep["api"]["cost_usd"] - res[3]) < 1e-4 and rep["api"]["calls"] == res[4], "CROWN2 API accounting")
        ok(rep["api"]["cost_usd"] <= pre["budget"]["working_cap_usd"], "CROWN2 under working cap")

print(json.dumps({"checks": n[0], "failures": fails, "verdicts": {p: J(f"{p}_REPORT.json")["verdict"] for p in ("CROWN1", "CROWN1B", "CROWN2")}}, indent=1))
print(f"CROWN VERIFY: {n[0]} checks, {len(fails)} failures")
sys.exit(1 if fails else 0)
