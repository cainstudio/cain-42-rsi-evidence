#!/usr/bin/env python3
"""E192 offline verifier (stdlib + cryptography; no CAIN code). usage: python3 -I verify_e192_offline.py <bundle>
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
T = 2.011740514  # two-sided 95% t quantile, df 47
ARMS = ("g0", "frozen", "adapt", "prune", "scratch", "scratchx")
def paired(d):
    n = len(d); m = sum(d)/n; se = math.sqrt(sum((x-m)**2 for x in d)/(n-1))/math.sqrt(n)
    return {"mean": m, "lo": m-T*se, "hi": m+T*se}
def analyse(rows):
    def con(a, b, drifts, ks=(2, 4)):
        out = []
        for r in rows:
            v = [(sum(c[a])-sum(c[b]))/30 for c in r["cells"] if c["drift"] in drifts and c["k"] in ks]; out.append(sum(v)/len(v))
        return paired(out)
    R = {"adapt_vs_scratchx": con("adapt","scratchx",(1,3)), "adapt_vs_frozen": con("adapt","frozen",(1,3)), "adapt_vs_scratchx_drift6": con("adapt","scratchx",(6,)), "prune_vs_adapt": con("prune","adapt",(1,3,6))}
    cells = {}
    for dr in (1,3,6):
        for k in (2,4):
            cs = [c for r in rows for c in r["cells"] if c["drift"] == dr and c["k"] == k]
            cells[f"drift{dr}_k{k}"] = {"rate": {a: sum(sum(c[a]) for c in cs)/(30*len(cs)) for a in ARMS}, "search": {a: sum(c["cost"][a] for c in cs)/len(cs) for a in ("adapt","prune","scratch","scratchx")},
                "adapt_vs_scratchx": con("adapt","scratchx",(dr,),(k,)), "adapt_vs_scratch": con("adapt","scratch",(dr,),(k,)), "adapt_vs_frozen": con("adapt","frozen",(dr,),(k,))}
    return {"contrasts": R, "cells": cells, "source_candidates": sum(r["source_candidates"] for r in rows)/len(rows),
            "H": {"H1": R["adapt_vs_scratchx"]["lo"] > 0, "H2": R["adapt_vs_frozen"]["lo"] > 0, "H3": R["adapt_vs_scratchx_drift6"]["lo"] > -.02, "H4": R["prune_vs_adapt"]["lo"] > -.02}}
def close(a, b):
    if isinstance(a, dict): return isinstance(b, dict) and a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
    if isinstance(a, list): return isinstance(b, list) and len(a) == len(b) and all(map(close, a, b))
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str): return a == b
    return abs(a-b) < 1e-6
try:
    man = J("E192_MANIFEST.json"); files = man["files"]
    check("no_unlisted_files", {str(p.relative_to(D)) for p in D.rglob("*") if p.is_file()} - {"E192_MANIFEST.json", "PUBLICATION.json"} == set(files))
    check("file_hashes", all(hashlib.sha256((D/f).read_bytes()).hexdigest() == h for f, h in files.items()), str(len(files)))
    check("merkle", merkle(files.values()) == man["merkle_root"])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]), json.dumps({k: v for k, v in man.items() if k != "signature"}, sort_keys=True, separators=(",", ":")).encode()); ok = True
    except Exception: ok = False
    check("signature", ok)
    pre, fz, salts, an = J("E192_PREREGISTRATION.json"), J("E192_PREREGISTRATION_FREEZE.json"), J("E192_SALTS_REVEALED.json"), J("E192_ANALYSIS.json")
    check("prereg_hash", hashlib.sha256((D/"E192_PREREGISTRATION.json").read_bytes()).hexdigest() == fz["preregistration_sha256"])
    check("salts", all(hashlib.sha256(salts[k].encode()).hexdigest() == v for k, v in pre["salt_commitments_sha256"].items()))
    res = {}
    for lab in ("main", "rep"):
        rows = [json.loads(l) for l in (D/f"raw/{lab}.jsonl").read_text().splitlines()]
        check(f"{lab}_complete", [r["d"] for r in rows] == list(range(48)) and all(sorted((c["drift"], c["k"]) for c in r["cells"]) == [(1,2),(1,4),(3,2),(3,4),(6,2),(6,4)] and all(len(c[x]) == 30 and set(c[x]) <= {0,1} for c in r["cells"] for x in ARMS) for r in rows))
        res[lab] = analyse(rows)
        check(f"{lab}_statistics", close(res[lab], an["salts"][lab]))
    v = all(res[l]["H"][h] for l in res for h in ("H1","H2"))
    check("verdict", an["verdict"] == man["verdict"] == ("RECOVERY_SUPPORTED" if v else "NOT_SUPPORTED"), an["verdict"])
    check("no_engine_source", not [p for p in D.rglob("*.py") if p.name != "verify_e192_offline.py"])
except Exception as ex: check("bundle_readable", False, repr(ex)[:150])
print(f"\n{sum(C)}/{len(C)} checks passed"); sys.exit(0 if all(C) else 1)
