#!/usr/bin/env python3
"""LEV-E1 standalone verifier: recompute the two generations and every hypothesis."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
CAP = 4800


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


def paired(rows, salt, a, b, sesoi):
    idx = {(r["regime"], r["world"], r["arm"]): r["gen2_solved"] for r in rows if r["salt"] == salt}
    d = [float(idx[(rg, w, a)]) - float(idx[(rg, w, b)]) for (rg, w, arm) in list(idx) if arm == a]
    n = len(d)
    mu = mean(d)
    var = sum((x - mu) ** 2 for x in d) / (n - 1)
    se = (var / n) ** 0.5
    lo, hi = mu - 1.959964 * se, mu + 1.959964 * se
    mde = (1.959964 + 0.841621) * se
    out = ("CONFIRMED" if lo > 0 and mu >= sesoi else "NEGATIVE" if hi < 0
           else "INFORMATIVE_NULL" if hi < sesoi else "UNDERPOWERED" if mde > sesoi
           else "SIGNIFICANT_BELOW_SESOI")
    return {"n": n, "mean": mu, "sd": var ** 0.5, "ci95": [lo, hi], "mde80": mde,
            "sesoi": sesoi, "outcome": out}


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    ck, fail = [], []

    def check(n, ok, d=""):
        ck.append({"check": n, "ok": bool(ok), "detail": str(d)[:200]})
        if not ok:
            fail.append(n)

    rd = json.loads((root / "LEVE_ROWS.json").read_text())
    rep = json.loads((root / "LEVE_RUN_REPORT.json").read_text())
    pre = json.loads((root / "LEVE_PREREGISTRATION.json").read_text())
    frz = json.loads((root / "LEVE_ENGINE_FREEZE.json").read_text())
    rev = json.loads((root / "SALTS.revealed.json").read_text())
    man = json.loads((root / "MANIFEST.json").read_text())
    body = {k: v for k, v in pre.items() if k != "prereg_sha256"}
    check("prereg hash", sha(canon(body)) == pre["prereg_sha256"])
    check("freeze binds prereg", frz["prereg_sha256"] == pre["prereg_sha256"] == rep["prereg_sha256"])
    check("engine freeze", frz["files"] == pre["engine_files"])
    salts = rev["salts"]
    check("salt commitment", sha(json.dumps(salts).encode()) == pre["salt_commitment"])
    check("salts used", rd["design"]["salts"] == salts == rep["design"]["salts"])
    check("sealed", rep.get("sealed") is True and not rep.get("pilot"))
    if fail:
        print(json.dumps({"checks": len(ck), "passed": sum(x["ok"] for x in ck), "failed": fail}, indent=1))
        return 1

    rows = rd["rows"]
    regs = list(rd["design"]["regimes"])
    arms = list(rd["design"]["arms"])

    def cell(s, rg, a):
        rs = [r for r in rows if r["salt"] == s and r["regime"] == rg and r["arm"] == a]
        n = len(rs)
        return {"n": n,
                "gen2": sum(r["gen2_solved"] for r in rs) / n,
                "true_inherited": sum(r["true_inherited"] for r in rs) / n,
                "false_inherited": sum(r["false_inherited"] for r in rs) / n}

    m = lambda s, a, k="gen2": mean([cell(s, rg, a)[k] for rg in regs])
    mism = []
    for s in salts:
        for rg in regs:
            for a in arms:
                c = cell(s, rg, a)
                r = rep["cells"][s][rg][a]
                if any(abs(c[k] - r[k]) > 1e-9 for k in ("gen2", "true_inherited", "false_inherited")):
                    mism.append(f"{s[:6]}|{rg}|{a}")
    check("every cell recomputes", not mism, mism[:4])

    def hy(s, tag):
        d = paired(rows, s, "material_guard", "old", 0.15)
        return {
            f"H1_old_gate_inherits_no_real_component{tag}": m(s, "old", "true_inherited") <= 0.5,
            f"H2_repaired_gate_inherits_real_components{tag}": m(s, "material_guard", "true_inherited") >= 1.0,
            f"H3_better_evaluation_produces_better_next_generation{tag}": d["outcome"] == "CONFIRMED",
            f"H4_both_arms_work_under_the_same_cap{tag}": all(r["budget_used"] <= CAP for r in rows if r["salt"] == s),
            f"H5_no_generation_is_solved_by_a_false_component{tag}": all(
                r["required_component"] in r["true_components"] for r in rows),
            f"H6_the_oracle_is_an_upper_bound{tag}": m(s, "oracle") >= m(s, "material_guard") - 1e-9,
        }

    hy_ = {**hy(salts[0], ""), **hy(salts[1], " (salt 2)")}
    mismatch = [k for k, v in hy_.items() if rep["hypotheses"][k]["supported"] != v]
    check("every hypothesis recomputes", not mismatch, mismatch[:3])
    check("hypothesis count", rep["hypotheses_supported"] == sum(hy_.values())
          and rep["hypotheses_total"] == len(hy_))
    primary = ["H1_old_gate_inherits_no_real_component", "H2_repaired_gate_inherits_real_components",
               "H3_better_evaluation_produces_better_next_generation", "H4_both_arms_work_under_the_same_cap"]
    primary_ok = all(hy_[k] and hy_[k + " (salt 2)"] for k in primary)
    check("primary claim", rep.get("primary_claim_supported") == primary_ok)
    check("verdict", rep["verdict"] == ("LEVEL_E_COMPOUNDING_SUPPORTED" if primary_ok else "NOT_SUPPORTED"))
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
                      "verdict": rep["verdict"]}, indent=1))
    return 0 if not fail else 1


if __name__ == "__main__":
    raise SystemExit(main())
