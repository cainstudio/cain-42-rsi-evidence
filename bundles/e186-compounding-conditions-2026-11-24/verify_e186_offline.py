#!/usr/bin/env python3
"""E186 offline verifier (stdlib + cryptography; no CAIN code). usage: python3 -I verify_e186_offline.py <bundle>
Recomputes every statistic and the verdict from raw per-task rows."""
import hashlib, json, math, sys
from pathlib import Path
D = Path(sys.argv[1]); C = []
def check(n, ok, d=""):
    C.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d else ""))
def J(n): return json.loads((D / n).read_text())
def merkle(h):
    L = sorted(h)
    while len(L) > 1:
        if len(L) % 2: L.append(L[-1])
        L = [hashlib.sha256((L[i] + L[i+1]).encode()).hexdigest() for i in range(0, len(L), 2)]
    return L[0]
T63 = 1.998340543  # two-sided 95% t quantile, df 63
def tsf(t, df):    # Student-t upper tail by Simpson integration (substitution x = t + u/(1-u))
    if t < 0: return 1 - tsf(-t, df)
    k = math.exp(math.lgamma((df+1)/2) - math.lgamma(df/2)) / math.sqrt(df*math.pi)
    n, s = 20000, 0.0
    for i in range(n + 1):
        u = i / n
        f = 0.0 if u >= 1 else k*(1+(t+u/(1-u))**2/df)**(-(df+1)/2)/(1-u)**2
        s += f * (1 if i in (0, n) else 4 if i % 2 else 2)
    return s / (3*n)
def paired(d):
    n = len(d); m = sum(d)/n; sd = math.sqrt(sum((x-m)**2 for x in d)/(n-1)); se = sd/math.sqrt(n)
    if se == 0: return {"mean": m, "lo": m, "hi": m, "p": 0.0 if m > 0 else 1.0}
    return {"mean": m, "lo": m-T63*se, "hi": m+T63*se, "p": tsf(m/se, n-1)}
def analyse(rows):
    G = lambda r, g, k="0": sum(r["gens"][g]["sealed"][k])/30
    steps = [paired([G(r,g)-G(r,g-1) for r in rows]) for g in range(1,6)]
    order = sorted(range(5), key=lambda i: steps[i]["p"]); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (5-rank)*steps[i]["p"])); steps[i]["holm"] = run
        steps[i]["supported"] = steps[i]["mean"] > 0 and steps[i]["lo"] > 0 and run < .05
    c = 0
    for s in steps:
        if not s["supported"]: break
        c += 1
    rnd = paired([G(r,5)-sum(r["gens"][5]["rand"])/30 for r in rows]); cmp_ = paired([G(r,5)-sum(r["compute"])/30 for r in rows])
    dr = {k: paired([G(r,5,k)-G(r,0,k) for r in rows]) for k in ("0","1","3","6")}
    m = [dr[k]["mean"] for k in ("0","1","3","6")]
    H = {"H1": c >= 3, "H2": rnd["lo"] > 0, "H3": cmp_["lo"] > 0, "H4": dr["6"]["hi"] < .05, "H5": m[0] > m[1] > m[2] > m[3]}
    return {"curve": [sum(G(r,g) for r in rows)/len(rows) for g in range(6)], "steps": steps, "consecutive": c, "vs_random": rnd, "vs_compute": cmp_, "drift": dr, "H": H}
def close(a, b):
    if isinstance(a, dict): return isinstance(b, dict) and a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
    if isinstance(a, list): return isinstance(b, list) and len(a) == len(b) and all(map(close, a, b))
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str): return a == b
    return abs(a-b) < 1e-6
try:
    man = J("E186_MANIFEST.json"); files = man["files"]
    check("no_unlisted_files", {str(p.relative_to(D)) for p in D.rglob("*") if p.is_file()} - {"E186_MANIFEST.json", "PUBLICATION.json"} == set(files))
    check("file_hashes", all(hashlib.sha256((D/f).read_bytes()).hexdigest() == h for f, h in files.items()), str(len(files)))
    check("merkle", merkle(files.values()) == man["merkle_root"])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]), json.dumps({k: v for k, v in man.items() if k != "signature"}, sort_keys=True, separators=(",", ":")).encode()); ok = True
    except Exception: ok = False
    check("signature", ok)
    pre, fz, salts, an = J("E186_PREREGISTRATION.json"), J("E186_PREREGISTRATION_FREEZE.json"), J("E186_SALTS_REVEALED.json"), J("E186_ANALYSIS.json")
    check("prereg_hash", hashlib.sha256((D/"E186_PREREGISTRATION.json").read_bytes()).hexdigest() == fz["preregistration_sha256"])
    check("salts", all(hashlib.sha256(salts[k].encode()).hexdigest() == v for k, v in pre["salt_commitments_sha256"].items()))
    res = {}
    for lab in ("main", "rep"):
        rows = [json.loads(l) for l in (D/f"raw/{lab}.jsonl").read_text().splitlines()]
        check(f"{lab}_complete", [r["d"] for r in rows] == list(range(64)) and all(len(r["gens"]) == 6 and all(len(v) == 30 for g in r["gens"] for v in list(g["sealed"].values())+[g["rand"]]) and len(r["compute"]) == 30 for r in rows))
        res[lab] = analyse(rows)
        check(f"{lab}_statistics", close(res[lab], an["salts"][lab]))
    v = all(res[l]["H"][h] for l in res for h in ("H1","H2","H3","H4"))
    check("verdict", an["verdict"] == man["verdict"] == ("CONDITIONAL_COMPOUNDING_SUPPORTED" if v else "NOT_SUPPORTED"), an["verdict"])
    check("no_engine_source", not [p for p in D.rglob("*.py") if p.name != "verify_e186_offline.py"])
except Exception as ex: check("bundle_readable", False, repr(ex)[:150])
print(f"\n{sum(C)}/{len(C)} checks passed"); sys.exit(0 if all(C) else 1)
