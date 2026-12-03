#!/usr/bin/env python3
"""Standalone offline verifier for the KSR-5 witness-provenance audit (no CAIN imports).
Usage: python3 -I verify_ksr5_offline.py [bundle_dir]
Checks: signed manifest, file hashes, Merkle root, prereg hash, salt commitment, and recomputes
every hypothesis, the per-family table and the verdict from KSR5A_ROWS.json (record-level)."""
import hashlib, json, math, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def h(b): return hashlib.sha256(b).hexdigest()
def merkle(hs):
    L = sorted(hs)
    while len(L) > 1:
        if len(L) % 2: L.append(L[-1])
        L = [h((L[i] + L[i+1]).encode()) for i in range(0, len(L), 2)]
    return L[0] if L else h(b"")

def main():
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    res = []
    def ck(n, ok): res.append((n, bool(ok))); print(("PASS " if ok else "FAIL ") + n)
    m = json.loads((d / "MANIFEST.json").read_text())
    sig = bytes.fromhex(m.pop("signature_hex"))
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(m["public_key_hex"])).verify(sig, canon(m)); ok = True
    except Exception: ok = False
    ck("manifest signature", ok)
    present = {p.name for p in d.iterdir() if p.is_file()} - {"MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json"}
    ck("file set matches manifest", present == set(m["files"]))
    ck("file hashes", all((d / f).exists() and h((d / f).read_bytes()) == v for f, v in m["files"].items()))
    ck("merkle root", merkle(list(m["files"].values())) == m["merkle_root"] == (d / "MERKLE_ROOT.txt").read_text().strip())
    pre = json.loads((d / "PREREGISTRATION.json").read_text()); ph = pre.pop("prereg_sha256")
    ck("prereg hash", h(json.dumps(pre, sort_keys=True).encode()) == ph)
    salts = json.loads((d / "SALTS_REVEALED.json").read_text())["salts"]
    ck("salt commitment", h(json.dumps(salts).encode()) == pre["salt_commitment"])
    rows = json.loads((d / "KSR5A_ROWS.json").read_text())
    rep = json.loads((d / "KSR5A_RESULT.json").read_text())
    ck("rows hash bound in result", h((d / "KSR5A_ROWS.json").read_bytes()) == rep["rows_sha256"])
    ck("rows cover every salt", {r["salt"] for r in rows} == set(salts))
    K = [r for r in rows if r["group"] == "KNOWN"]; N = [r for r in rows if r["group"] == "NEW"]
    ck("group sizes 48/18", len(K) == 48 and len(N) == 18)
    rate = lambda A, k: sum(r[k] for r in A) / len(A)
    def dci(k):
        p1, p2 = rate(K, k), rate(N, k); se = math.sqrt(p1*(1-p1)/len(K) + p2*(1-p2)/len(N)); d_ = p1 - p2
        return round(p1, 4), round(p2, 4), round(d_, 4), [round(d_-1.96*se, 4), round(d_+1.96*se, 4)]
    H = rep["hypotheses"]
    k1, n1, d1, c1 = dci("witness_detect"); h1 = H["H1_witness_coverage_collapse"]
    ck("H1 recomputed", (h1["known"], h1["new"], h1["diff"], h1["ci95"]) == (k1, n1, d1, c1) and h1["supported"] == (d1 >= 0.40 and c1[0] > 0))
    k2, n2, d2, c2 = dci("overlap"); h2 = H["H2_hidden_literal_overlap"]
    ck("H2 recomputed", (h2["known"], h2["new"]) == (k2, n2) and h2["supported"] == (k2 >= 0.50 and n2 <= 0.20))
    ck("H3 recomputed", H["H3_static_gates_on_new_descriptive"]["new_static_detect"] == round(rate(N, "static_detect"), 4))
    ck("sanity buggy fails hidden", all(r["hidden_fails"] == 1 for r in rows) and H["SANITY_buggy_fails_hidden"]["supported"])
    g = [h1["supported"], h2["supported"]]
    v = "WITNESS_CHANNEL_IS_FAMILY_KEYED" if all(g) else "PARTIAL" if any(g) else "WITNESS_CHANNEL_GENERALIZES"
    ck("verdict recomputed", rep["verdict"] == v)
    fam = {}
    for r in rows:
        f = fam.setdefault(f"{r['group']}:{r['family']}", {"n": 0, "witness_detect": 0, "static_detect": 0, "overlap": 0})
        f["n"] += 1
        for k in ("witness_detect", "static_detect", "overlap"): f[k] += r[k]
    ck("per-family table", fam == rep["by_family"])
    ck("zero model calls", rep["model_calls"] == 0 and rep["api_usd"] == 0.0)
    npass = sum(ok for _, ok in res)
    print(f"{npass}/{len(res)} checks passed")
    return 0 if npass == len(res) else 1

if __name__ == "__main__":
    sys.exit(main())
