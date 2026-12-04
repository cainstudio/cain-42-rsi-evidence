#!/usr/bin/env python3
"""MGT-1 standalone verifier (record level; imports no CAIN code).

Recomputes every cell, every paired contrast and every hypothesis from the exported rows,
then checks the preregistration/freeze/salt bindings and the signed manifest.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
POL = ("old", "material", "material_guard", "material_level", "material_naive", "oracle")
CAP = 4800
SESOI = 0.10
Z = 1.959964
Z80 = 0.841621


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(fs):
    l = sorted(sha(p.read_bytes()) for p in fs)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    ck, fail = [], []

    def check(n, ok, d=""):
        ck.append({"check": n, "ok": bool(ok), "detail": str(d)[:200]})
        if not ok:
            fail.append(n)

    rd = json.loads((root / "MGT_ROWS.json").read_text())
    rep = json.loads((root / "MGT_RUN_REPORT.json").read_text())
    pre = json.loads((root / "MGT_PREREGISTRATION.json").read_text())
    frz = json.loads((root / "MGT_ENGINE_FREEZE.json").read_text())
    rev = json.loads((root / "SALTS.revealed.json").read_text())
    man = json.loads((root / "MANIFEST.json").read_text())

    body = {k: v for k, v in pre.items() if k != "prereg_sha256"}
    check("prereg hash", sha(canon(body)) == pre["prereg_sha256"])
    check("freeze binds prereg", frz["prereg_sha256"] == pre["prereg_sha256"] == rep["prereg_sha256"])
    check("engine freeze", frz["files"] == pre["engine_files"])
    salts = rev["salts"]
    check("salt commitment", sha(json.dumps(salts).encode()) == pre["salt_commitment"])
    check("salts used", rd["design"]["salts"] == salts == rep["design"]["salts"])
    check("sealed", rep.get("sealed") is True and rd.get("sealed") is True and not rep.get("pilot"))
    if fail:
        print(json.dumps({"checks": len(ck), "passed": sum(x["ok"] for x in ck), "failed": fail}, indent=1))
        return 1

    regs = list(rd["design"]["regimes"])
    rows = rd["rows"]
    s1, s2 = salts
    cells = {}
    for s in salts:
        for rg in regs:
            for p in POL:
                rs = [r for r in rows if r["salt"] == s and r["regime"] == rg and r["policy"] == p]
                cells[f"{s}|{rg}|{p}"] = {
                    "n": len(rs),
                    "mean_true": mean([r["true_found"] for r in rs]),
                    "mean_false": mean([r["false_found"] for r in rs]),
                    "mean_budget": mean([r["budget_used"] for r in rs]),
                    "max_budget": max(r["budget_used"] for r in rs),
                }
    check("world count", all(c["n"] == rd["design"]["worlds_per_cell"] for c in cells.values()))
    mism = [k for k, v in cells.items() if k not in rep["cells"]
            or any(abs(v[f] - rep["cells"][k][f]) > 1e-9 for f in ("mean_true", "mean_false", "mean_budget"))]
    check("every cell recomputes", not mism, mism[:4])

    m = lambda rg, p, s, k="mean_true": cells[f"{s}|{rg}|{p}"][k]
    avg = lambda p, s, rs, k="mean_true": mean([m(r, p, s, k) for r in rs])
    ses = ["contrast|d0.10", "common|d0.10"]
    below = ["contrast|d0.05", "common|d0.05"]
    above = ["contrast|d0.15", "common|d0.15", "contrast|d0.20", "common|d0.20"]
    nulls = ["null|contrast", "null|common"]

    def paired(s, a, b, regs_, sesoi):
        idx = {(r["regime"], r["world"], r["policy"]): r["true_found"] for r in rows if r["salt"] == s}
        d = [idx[(rg, w, a)] - idx[(rg, w, b)] for (rg, w, p) in idx if p == a and rg in regs_]
        n = len(d)
        mu = mean(d)
        sd = math.sqrt(sum((x - mu) ** 2 for x in d) / (n - 1))
        se = sd / math.sqrt(n)
        lo, hi = mu - Z * se, mu + Z * se
        mde = (Z + Z80) * se
        out = ("CONFIRMED" if lo > 0 and mu >= sesoi else "NEGATIVE" if hi < 0
               else "INFORMATIVE_NULL" if hi < sesoi else "UNDERPOWERED" if mde > sesoi
               else "SIGNIFICANT_BELOW_SESOI")
        return {"n": n, "mean": mu, "sd": sd, "ci95": [lo, hi], "mde80": mde, "sesoi": sesoi, "outcome": out}

    def hyps(s, tag):
        d_rep = paired(s, "material_guard", "old", ses, 0.75)
        d_gate = paired(s, "material_level", "old", ses, 0.75)
        return {
            f"H1_boundary_is_an_artifact{tag}": avg("old", s, ses) <= 0.5,
            f"H2_gate_repair_restores_power{tag}": d_rep["outcome"] == "CONFIRMED",
            f"H3_repair_is_sound{tag}": (all(m(r, "material_guard", s, "mean_false") <= 0.10 for r in nulls)
                                         and all(m(r, "material_guard", s, "mean_false") <= 0.15 for r in ses)),
            f"H4_gate_rejects_sub_sesoi{tag}": avg("material_guard", s, below) <= 0.5,
            f"H5_gate_not_estimator{tag}": d_gate["outcome"] == "CONFIRMED",
            f"H6_no_regression_above_sesoi{tag}": all(m(r, "material_guard", s) >= m(r, "old", s) - 0.25 for r in above),
            f"H7_repair_is_budget_neutral{tag}": (avg("material_guard", s, ses, "mean_budget")
                                                 <= avg("old", s, ses, "mean_budget") + 0.05 * CAP),
            f"H8_budget_respected{tag}": all(c["max_budget"] <= CAP for k, c in cells.items() if not k.endswith("|oracle")),
            f"H9_naive_sequential_is_anti_conservative{tag}": m("null|contrast", "material_naive", s, "mean_false") >= 0.30,
            f"H10_guard_keeps_power{tag}": avg("material_guard", s, ses) >= 0.75,
        }, {"d_rep": d_rep, "d_gate": d_gate}

    h1, d1 = hyps(s1, "")
    h2, d2 = hyps(s2, " (salt 2)")
    hy = {**h1, **h2}
    hm = [k for k in hy if rep["hypotheses"][k]["supported"] != hy[k]]
    check("every hypothesis recomputes", not hm, hm[:3])
    check("hypothesis count", rep["hypotheses_supported"] == sum(hy.values()) and rep["hypotheses_total"] == len(hy))
    primary_keys = ["H1_boundary_is_an_artifact", "H2_gate_repair_restores_power", "H3_repair_is_sound",
                    "H4_gate_rejects_sub_sesoi", "H5_gate_not_estimator", "H6_no_regression_above_sesoi",
                    "H10_guard_keeps_power"]
    primary = all(hy[k] and hy[k + " (salt 2)"] for k in primary_keys)
    check("primary claim", rep.get("primary_claim_supported") == primary)
    check("verdict", rep["verdict"] == ("MATERIALITY_GATE_REPAIRED" if primary else "NOT_SUPPORTED"))
    dm = []
    for s, dd in ((s1, d1), (s2, d2)):
        k = "H2_gate_repair_restores_power" + ("" if s == s1 else " (salt 2)")
        if abs(rep["hypotheses"][k]["decidability"]["mean"] - dd["d_rep"]["mean"]) > 1e-9:
            dm.append(k)
    check("decidability recomputes", not dm, dm)
    check("status", rep["status"] == STATUS == pre["status"])
    check("no model calls", rep.get("model_calls") == 0 and man.get("model_calls") == 0)
    check("external review not claimed", rep.get("external_review") == "NOT_OBTAINED")

    files = sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name not in
                   ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    mb = {k: man[k] for k in ("schema", "study", "status", "name", "created_at", "verifier", "pubkey_ed25519",
                              "files", "merkle_root", "engine_withheld", "external_review", "model_calls")}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(mb))
        check("manifest signature", True)
    except Exception:
        check("manifest signature", False)
    check("file hashes", all(man["files"].get(str(p.relative_to(root))) == sha(p.read_bytes()) for p in files))
    check("manifest set", sorted(man["files"]) == sorted(str(p.relative_to(root)) for p in files))
    check("merkle", man["merkle_root"] == merkle(files))
    check("source withheld", man.get("engine_withheld") is True
          and not any(p.suffix == ".py" and "verify" not in p.name for p in files))

    print(json.dumps({"checks": len(ck), "passed": sum(x["ok"] for x in ck), "failed": fail,
                      "verdict": rep["verdict"], "primary": primary}, indent=1))
    return 0 if not fail else 1


if __name__ == "__main__":
    raise SystemExit(main())
