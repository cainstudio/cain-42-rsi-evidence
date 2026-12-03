#!/usr/bin/env python3
"""Standalone verifier for the ASCENT-1 bundle. Imports no CAIN code.
Recomputes every arm score from the rows + maps, every contrast, the process curve,
the hypotheses and the verdict; verifies the manifest, the salts and the memory chain.
"""
from __future__ import annotations

import hashlib, json, math, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

SESOI = 0.05; Z90 = 1.6448536269514722; Z80 = 0.8416212335729143
ARMS = ["FROZEN", "CM_UNIFORM", "RANDOM_PRIOR", "CARRIED"]


def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(hs):
    l = sorted(hs)
    while len(l) > 1:
        if len(l) % 2: l.append(l[-1])
        l = [sha((l[i] + l[i+1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def apply_map(mp, feats):
    for r in mp["rules"]:
        v = feats[r["feature"]]
        if (v > r["threshold"]) if r["op"] == ">" else (v < r["threshold"]):
            return r["method"]
    return mp["default"]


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
    d = Path(sys.argv[1]).resolve()
    checks = []
    def ck(n, ok, det=""):
        checks.append({"check": n, "ok": bool(ok), "detail": str(det)[:300]})
        if not ok: print("FAIL", n, det)

    man = json.loads((d/"MANIFEST.json").read_text())
    rep = json.loads((d/"ASCENT_RUN_REPORT.json").read_text())
    rows = json.loads((d/"ASCENT_ROWS.json").read_text())
    prereg = json.loads((d/"ASCENT_PREREGISTRATION.json").read_text())
    salts = json.loads((d/"ASCENT_SALT_REVEALED.json").read_text())

    files = man["files"]
    computed = {k: sha((d/k).read_bytes()) for k in files}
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

    worst = 0.0
    for salt in ("salt1", "salt2"):
        held = rows["tables"][salt]["held"]; shifted = rows["tables"][salt]["shifted"]
        for a in ARMS:
            maps = rows["arms"][salt][a]["maps"]
            for li, mp in enumerate(maps):
                vh = sum(r["methods"][apply_map(mp, r["features"])] for r in held)/len(held)
                vs = sum(r["methods"][apply_map(mp, r["features"])] for r in shifted)/len(shifted)
                worst = max(worst, abs(vh - rows["arms"][salt][a]["held_per_lineage"][li]),
                            abs(vs - rows["arms"][salt][a]["shifted_per_lineage"][li]))
    ck("arm_scores.recompute", worst <= 1e-5, f"max delta {worst:.2e}")

    ok_p = True; worst_c = 0.0
    for salt in ("salt1", "salt2"):
        for a, b, split, lab in (
            ("CARRIED", "CM_UNIFORM", "held_per_lineage", "CARRIED-CM"),
            ("CARRIED", "RANDOM_PRIOR", "held_per_lineage", "CARRIED-RANDOM_PRIOR"),
            ("CARRIED", "FROZEN", "held_per_lineage", "CARRIED-FROZEN"),
            ("CARRIED", "CM_UNIFORM", "shifted_per_lineage", "CARRIED-CM_shifted")):
            xs = [x-y for x, y in zip(rows["arms"][salt][a][split], rows["arms"][salt][b][split])]
            c = contrast(xs); r = rep["primary"][salt][lab]
            worst_c = max(worst_c, abs(c["mean"]-r["mean"]), abs(c["mde80"]-r["mde80"]))
            if c["outcome"] != r["outcome"]: ok_p = False
    ck("contrasts.recompute", ok_p)
    ck("contrasts.values", worst_c <= 2e-5, f"max delta {worst_c:.2e}")

    # process improvement (G3 - G0 on the fixed val set)
    proc_ok = True
    for salt in ("salt1", "salt2"):
        pv = rows["arms"][salt]["CARRIED"]["proc_per_lineage"]
        c = contrast([x[-1]-x[0] for x in pv])
        r = rep["process"][salt]
        if c["outcome"] != r["outcome"] or abs(c["mean"]-r["mean"]) > 2e-5: proc_ok = False
    ck("process.recompute", proc_ok)

    H = rep["hypotheses"]
    both = lambda lab: all(rep["primary"][s][lab]["outcome"] == "CONFIRMED" for s in ("salt1", "salt2"))
    ok_h = (H["H1_carried_beats_compute_matched"]["supported"] == both("CARRIED-CM") and
            H["H2_carried_beats_random_prior"]["supported"] == both("CARRIED-RANDOM_PRIOR") and
            H["H4_carried_beats_frozen"]["supported"] == both("CARRIED-FROZEN") and
            H["H5_no_negative_transfer"]["supported"] == all(rep["primary"][s]["CARRIED-CM_shifted"]["outcome"] != "CONFIRMED" for s in ("salt1", "salt2")) and
            H["H3_process_improves"]["supported"] == all(rep["process"][s]["outcome"] == "CONFIRMED" for s in ("salt1", "salt2")))
    ck("hypotheses.recompute", ok_h)

    if H["H1_carried_beats_compute_matched"]["supported"] and H["H3_process_improves"]["supported"] and H["H2_carried_beats_random_prior"]["supported"]:
        v = "LEVEL_E_SUPPORTED"
    elif H["H3_process_improves"]["supported"] and H["H4_carried_beats_frozen"]["supported"]:
        v = "LEVEL_E_PARTIAL"
    else:
        v = "LEVEL_E_NOT_SUPPORTED"
    if min(rep["primary"][s][k]["mde80"] for s in ("salt1", "salt2") for k in ("CARRIED-CM", "CARRIED-RANDOM_PRIOR")) > SESOI:
        v = "UNDERPOWERED"
    ck("verdict.recompute", v == rep["verdict"], f"{v} vs {rep['verdict']}")

    acts = rep["governance"]["actions"]; chain = rep["governance"].get("memory_chain") or []
    ck("governance.actions", len(acts) == 2*24*4 and all(a.get("authorized") for a in acts))
    links = all(e["prev_hash"] == (chain[i-1]["entry_hash"] if i else "") for i, e in enumerate(chain))
    sigs = True
    try:
        for e in chain:
            pub.verify(bytes.fromhex(e["signature"]), canon({k: v for k, v in e.items() if k != "signature"}))
    except Exception:
        sigs = False
    ck("governance.chain", links and sigs and len(chain) == 2*24)
    ck("governance.no_authority", rep["governance"].get("memory_grants_authority") is False)

    ok = sum(1 for c in checks if c["ok"]); out = {"ok": ok == len(checks), "checks_passed": ok,
                                                    "checks_total": len(checks), "checks": checks}
    print(json.dumps(out, indent=1)); return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
