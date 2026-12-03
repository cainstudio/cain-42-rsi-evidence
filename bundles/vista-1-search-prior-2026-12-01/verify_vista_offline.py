#!/usr/bin/env python3
"""Standalone verifier for VISTA-1. Imports no CAIN code."""
from __future__ import annotations
import hashlib, json, math, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

SESOI = 0.05; Z90 = 1.6448536269514722; Z80 = 0.8416212335729143
ARMS = ["COLD", "COLD_BIG", "PRIOR", "PRIOR_RESET", "ORACLE"]


def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(hs):
    l = sorted(hs)
    while len(l) > 1:
        if len(l) % 2: l.append(l[-1])
        l = [sha((l[i]+l[i+1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def pred(rule, X):
    v = [1]*len(X)
    for f, s in rule:
        for i, row in enumerate(X):
            v[i] &= 1 if row[f] == s else 0
    return v


def contrast(xs):
    n = len(xs); m = sum(xs)/n
    s = math.sqrt(sum((x-m)**2 for x in xs)/(n-1)) if n > 1 else 0.0
    se = s/math.sqrt(n) if n else 0.0
    z = m/se if se > 0 else (math.inf if m > 0 else -math.inf if m < 0 else 0.0)
    p = 0.5*math.erfc(z/math.sqrt(2.0)); mde = (Z90+Z80)*se; lb = m-Z90*se
    ci = [m-1.96*se, m+1.96*se]
    if m >= SESOI and lb > 0 and p < 0.05: out = "CONFIRMED"
    elif ci[1] < 0: out = "NEGATIVE"
    elif ci[1] < SESOI: out = "INFORMATIVE_NULL"
    else: out = "UNDERPOWERED"
    return {"mean": round(m, 6), "mde80": round(mde, 6), "outcome": out}


def main():
    d = Path(sys.argv[1]).resolve(); checks = []
    def ck(n, ok, det=""):
        checks.append({"check": n, "ok": bool(ok), "detail": str(det)[:300]})
        if not ok: print("FAIL", n, det)

    man = json.loads((d/"MANIFEST.json").read_text())
    rep = json.loads((d/"VISTA_RUN_REPORT.json").read_text())
    rows = json.loads((d/"VISTA_ROWS.json").read_text())
    prereg = json.loads((d/"VISTA_PREREGISTRATION.json").read_text())
    salts = json.loads((d/"VISTA_SALT_REVEALED.json").read_text())

    files = man["files"]; computed = {k: sha((d/k).read_bytes()) for k in files}
    ck("manifest.files_match", computed == files)
    ck("manifest.merkle", merkle(list(computed.values())) == man["merkle_root"])
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    try:
        pub.verify(bytes.fromhex(man["signature"]), canon({k: v for k, v in man.items() if k != "signature"}))
        ck("manifest.signature", True)
    except Exception:
        ck("manifest.signature", False)
    ck("prereg.hash", sha(canon(prereg)) == rep["prereg_sha256"])
    ck("salts.commitment", {k: sha(v.encode()) for k, v in salts.items()} == prereg["salt_commitment"])
    ck("status_line", rep["status_line"] == "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL")
    ck("no_model_calls", rep["model_calls"] == 0 and rep["api_usd"] == 0.0)

    # spot-check lineage 0 against the shipped test set
    ok_sp = True
    for salt in ("salt1", "salt2"):
        h = rows["heldout"][salt]; X = h["X"]; y = h["y"]
        for a in ARMS:
            rule = h["rules"][a][-1]
            acc = sum(1 for p, t in zip(pred(rule, X), y) if p == t)/len(y)
            if abs(acc - h["final_acc"][a]) > 1e-9:
                ok_sp = False
    ck("heldout.spot_check", ok_sp)

    # recompute means/contrasts/hypotheses from per-lineage final accuracies
    ok_c = True; worst = 0.0
    for salt in ("salt1", "salt2"):
        st = rows["arms"][salt]["standard"]; rv = rows["arms"][salt]["reversed"]
        def d(a, b, fam=st): return [x["final_acc"][a]-x["final_acc"][b] for x in fam]
        pairs = {"PRIOR-COLD": d("PRIOR", "COLD"), "PRIOR-COLD_BIG": d("PRIOR", "COLD_BIG"),
                 "PRIOR-PRIOR_RESET": d("PRIOR", "PRIOR_RESET"),
                 "PRIOR-COLD_rev": d("PRIOR", "COLD", rv)}
        for lab, xs in pairs.items():
            c = contrast(xs); r = rep["primary"][salt][lab]
            worst = max(worst, abs(c["mean"]-r["mean"]), abs(c["mde80"]-r["mde80"]))
            if c["outcome"] != r["outcome"]: ok_c = False
        xs = [float(x["exact"]["PRIOR"][-1]) - float(x["exact"]["PRIOR"][0]) for x in st]
        c = contrast(xs); r = rep["primary"][salt]["PROCESS"]
        worst = max(worst, abs(c["mean"]-r["mean"]))
        if c["outcome"] != r["outcome"]: ok_c = False
    ck("contrasts.recompute", ok_c); ck("contrasts.values", worst <= 2e-5, f"max {worst:.2e}")

    H = rep["hypotheses"]
    both = lambda lab: all(rep["primary"][s][lab]["outcome"] == "CONFIRMED" for s in ("salt1", "salt2"))
    ok_h = (H["H1_prior_beats_cold"]["supported"] == both("PRIOR-COLD") and
            H["H2_prior_beats_concentrated_compute"]["supported"] == both("PRIOR-COLD_BIG") and
            H["H3_process_improves"]["supported"] == both("PROCESS") and
            H["H4_carry_matters"]["supported"] == both("PRIOR-PRIOR_RESET") and
            H["H5_no_negative_transfer"]["supported"] == all(rep["primary"][s]["PRIOR-COLD_rev"]["outcome"] != "CONFIRMED" for s in ("salt1", "salt2")))
    ck("hypotheses.recompute", ok_h)

    if H["H1_prior_beats_cold"]["supported"] and H["H4_carry_matters"]["supported"] and H["H3_process_improves"]["supported"]:
        v = "SEARCH_PRIOR_TRANSFER_SUPPORTED"
    elif H["H1_prior_beats_cold"]["supported"]:
        v = "SEARCH_PRIOR_TRANSFER_PARTIAL"
    else:
        v = "SEARCH_PRIOR_TRANSFER_NOT_SUPPORTED"
    if min(rep["primary"][s][k]["mde80"] for s in ("salt1", "salt2") for k in ("PRIOR-COLD", "PRIOR-PRIOR_RESET")) > SESOI:
        v = "UNDERPOWERED"
    ck("verdict.recompute", v == rep["verdict"], f"{v} vs {rep['verdict']}")

    acts = rep["governance"]["actions"]; chain = rep["governance"].get("memory_chain") or []
    ck("governance.actions", len(acts) == 192 and all(a.get("authorized") for a in acts))
    links = all(e["prev_hash"] == (chain[i-1]["entry_hash"] if i else "") for i, e in enumerate(chain))
    sigs = True
    try:
        for e in chain:
            pub.verify(bytes.fromhex(e["signature"]), canon({k: v for k, v in e.items() if k != "signature"}))
    except Exception:
        sigs = False
    ck("governance.chain", links and sigs and len(chain) == 48)
    ck("governance.no_authority", rep["governance"].get("memory_grants_authority") is False)

    ok = sum(1 for c in checks if c["ok"])
    out = {"ok": ok == len(checks), "checks_passed": ok, "checks_total": len(checks), "checks": checks}
    print(json.dumps(out, indent=1)); return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
