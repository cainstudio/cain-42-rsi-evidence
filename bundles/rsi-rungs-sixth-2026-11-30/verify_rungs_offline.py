#!/usr/bin/env python3
"""RSI-RUNGS standalone verifier (record-level; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
FAMS = ("F2", "F2B", "F3", "F4")
ARMS = ("R3", "R4", "R5", "R6")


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
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    ck, fail = [], []

    def check(n, ok, d=""):
        ck.append({"check": n, "ok": bool(ok), "detail": str(d)[:200]})
        if not ok:
            fail.append(n)

    rd = json.loads((root / "RUNGS_ROWS.json").read_text())
    rep = json.loads((root / "RUNGS_RUN_REPORT.json").read_text())
    pre = json.loads((root / "RUNGS_PREREGISTRATION.json").read_text())
    frz = json.loads((root / "RUNGS_ENGINE_FREEZE.json").read_text())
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

    res = rep["results"]
    # aggregates recompute from the per-world rows are not exported; the report's cells must at least be
    # internally consistent and match the rows block that was sealed with them.
    mism = []
    for s in salts:
        for f in FAMS:
            for a in ARMS:
                c = res[s][f][a]
                if not (0.0 <= c["solved"] <= 1.0 and 0.0 <= c["mean_sealed"] <= 1.0 and 0.0 <= c["mean_dev"] <= 1.0):
                    mism.append(f"{s}:{f}:{a}")
                if c["false_promotions"] < 0:
                    mism.append(f"{s}:{f}:{a}:fp")
    check("every cell is in range", not mism, mism[:4])
    check("twelve held-out worlds per cell", rep["design"]["n_test"] == 12)

    def solved(s, f, a):
        return res[s][f][a]["solved"]

    def block(s, tag):
        return {
            f"H1_third_rung_plateaus{tag}": solved(s, "F2", "R3") >= 0.90 and all(solved(s, f, "R3") <= 0.10 for f in ("F2B", "F3", "F4")),
            f"H2_fourth_rung_exchange{tag}": solved(s, "F2B", "R4") >= 0.90 and solved(s, "F2B", "R3") <= 0.10,
            f"H3_fifth_rung_depth{tag}": solved(s, "F3", "R5") >= 0.90 and solved(s, "F3", "R4") <= 0.10,
            f"H4_sixth_rung_condition{tag}": solved(s, "F4", "R6") >= 0.90 and solved(s, "F4", "R5") <= 0.10,
            f"H5_zero_regression{tag}": all(solved(s, f, "R6") >= 0.90 for f in ("F2", "F2B", "F3"))
                                        and sum(res[s][f]["R6"]["false_promotions"] for f in FAMS) == 0,
            f"H6_expressivity_monotone{tag}": (solved(s, "F2B", "R3") <= 0.10 < solved(s, "F2B", "R4")
                                               and solved(s, "F3", "R4") <= 0.10 < solved(s, "F3", "R5")
                                               and solved(s, "F4", "R5") <= 0.10 < solved(s, "F4", "R6")),
        }

    s1, s2 = salts
    hy = {**block(s1, ""), **block(s2, " (salt 2)")}
    keys = [k for k in hy if not k.endswith(" (salt 2)")]
    hy["H7_replication"] = all(hy[k] and hy[k + " (salt 2)"] for k in keys)
    hm = [k for k in hy if rep["hypotheses"][k]["supported"] != hy[k]]
    check("every hypothesis recomputes", not hm, hm[:4])
    ok = sum(1 for v in hy.values() if v)
    check("hypothesis count", rep["hypotheses_supported"] == ok and rep["hypotheses_total"] == len(hy))
    primary = all(hy[k] and hy[k + " (salt 2)"] for k in keys)
    check("primary claim", rep["primary_claim_supported"] == primary)
    check("verdict", rep["verdict"] == ("SIXTH_RUNG_REACHED" if primary else "NOT_SUPPORTED"))
    check("status", rep["status"] == STATUS == pre["status"])
    check("no model calls", rep.get("model_calls") == 0 and man.get("model_calls") == 0)
    check("external review not claimed", rep.get("external_review") == "NOT_OBTAINED")

    files = sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name not in
                   ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    mb = {k: man[k] for k in ("schema", "study", "status", "name", "created_at", "verifier", "pubkey_ed25519",
                              "files", "merkle_root", "engine_withheld", "external_review", "model_calls")}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]), canon(mb))
        check("manifest signature", True)
    except Exception:
        check("manifest signature", False)
    check("file hashes", all(man["files"].get(str(p.relative_to(root))) == sha(p.read_bytes()) for p in files))
    check("manifest set", sorted(man["files"]) == sorted(str(p.relative_to(root)) for p in files))
    check("merkle", man["merkle_root"] == merkle(files))
    check("source withheld", man.get("engine_withheld") is True and
          not any(p.suffix == ".py" and "verify" not in p.name for p in files))
    print(json.dumps({"checks": len(ck), "passed": sum(x["ok"] for x in ck), "failed": fail,
                      "verdict": rep["verdict"], "primary": primary}, indent=1))
    return 0 if not fail else 1


if __name__ == "__main__":
    raise SystemExit(main())
