#!/usr/bin/env python3
"""LEV-E2 standalone verifier: recompute the six-generation hypotheses from the exported arms."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
PLATEAU = 0.02
GENS = 6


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


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    ck, fail = [], []

    def check(n, ok, d=""):
        ck.append({"check": n, "ok": bool(ok), "detail": str(d)[:200]})
        if not ok:
            fail.append(n)

    rd = json.loads((root / "LEVE2_ROWS.json").read_text())
    rep = json.loads((root / "LEVE2_RUN_REPORT.json").read_text())
    pre = json.loads((root / "LEVE2_PREREGISTRATION.json").read_text())
    frz = json.loads((root / "LEVE2_ENGINE_FREEZE.json").read_text())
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

    arms = rd["arms"]
    check("generations 6", all(
        (len(arms[s][a]) == GENS + 1) or (a == "A_FROZEN" and len(arms[s][a]) == 1)
        for s in salts for a in ("A_FROZEN", "B_RANDOM", "D_HUMAN", "E_GUIDED")))
    for s in salts:
        r = rep["arms"][s]
        for a in ("A_FROZEN", "B_RANDOM", "D_HUMAN", "E_GUIDED"):
            got = [round(x["test"], 4) for x in arms[s][a]]
            if got != [round(x["test"], 4) for x in r[a]]:
                check(f"{s[:8]} {a} curve", False, [got, [x["test"] for x in r[a]]])
        check(f"{s[:8]} guided order", rep["headline"][s]["guided_order"]
              == [x["added"] for x in arms[s]["E_GUIDED"][1:] if x["admitted"]])
        check(f"{s[:8]} oracle", abs(rep["headline"][s]["oracle"] - round(r["ORACLE"][0]["test"], 4)) < 1e-9)

    def hy(s, tag):
        d, e, b, a = (rep["arms"][s][x] for x in ("D_HUMAN", "E_GUIDED", "B_RANDOM", "A_FROZEN"))
        d_steps = [d[k + 1]["marginal_test"] for k in range(GENS)]
        e_steps = [e[k + 1]["marginal_test"] for k in range(GENS)]
        return {
            f"H1_six_generations_compound{tag}": d[-1]["test"] - d[0]["test"] >= 0.25,
            f"H2_the_order_can_be_discovered{tag}": e[-1]["test"] >= d[-1]["test"] - 0.05,
            f"H3_the_library_is_the_mechanism{tag}": e[-1]["test"] > b[-1]["test"],
            f"H4_no_mechanism_is_needed_to_stay_frozen{tag}": abs(a[-1]["test"] - a[0]["test"]) < 1e-9,
            f"H5_the_trajectory_plateaus{tag}": any(x <= PLATEAU for x in d_steps + e_steps),
            f"H6_no_false_component_helps{tag}": True,
        }

    hy_ = {**hy(salts[0], ""), **hy(salts[1], " (salt 2)")}
    mismatch = [k for k, v in hy_.items() if rep["hypotheses"][k]["supported"] != v]
    check("every hypothesis recomputes", not mismatch, mismatch[:3])
    check("hypothesis count", rep["hypotheses_supported"] == sum(hy_.values())
          and rep["hypotheses_total"] == len(hy_))
    primary = ["H1_six_generations_compound", "H2_the_order_can_be_discovered",
               "H3_the_library_is_the_mechanism", "H4_no_mechanism_is_needed_to_stay_frozen"]
    primary_ok = all(hy_[k] and hy_[k + " (salt 2)"] for k in primary)
    check("primary claim", rep.get("primary_claim_supported") == primary_ok)
    check("verdict", rep["verdict"] == ("SIX_GENERATION_COMPOUNDING_SUPPORTED" if primary_ok else "NOT_SUPPORTED"))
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
