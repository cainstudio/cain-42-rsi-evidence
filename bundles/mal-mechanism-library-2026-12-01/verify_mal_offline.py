#!/usr/bin/env python3
"""MAL-1 standalone verifier: recompute the greedy mechanism ladder and every hypothesis."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
LIBRARY = ("cv", "material", "guard", "tq", "shrink", "abandon")
MAXD = 6
CLAIMED = 100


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

    rd = json.loads((root / "MAL_ROWS.json").read_text())
    rep = json.loads((root / "MAL_RUN_REPORT.json").read_text())
    pre = json.loads((root / "MAL_PREREGISTRATION.json").read_text())
    frz = json.loads((root / "MAL_ENGINE_FREEZE.json").read_text())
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

    rows = {r["salt"]: r for r in rd["rows"]}
    for s in salts:
        dev = rows[s]["dev"]
        arms = rep["arms"][s]
        cur = []
        for k in range(MAXD):
            a = arms[f"d{k}"]["dev_true"]
            b = arms[f"d{k+1}"]["dev_take"]
            admitted = b > a
            check(f"{s[:8]} d{k+1} decision", bool(admitted) == bool(arms[f"d{k+1}"]["admitted"]),
                  [b, a, arms[f"d{k+1}"]["admitted"]])
            if admitted:
                cur = sorted(set(cur) | {LIBRARY[k]})
            check(f"{s[:8]} d{k+1} state", cur == arms[f"d{k+1}"]["state"], [cur, arms[f"d{k+1}"]["state"]])
            check(f"{s[:8]} d{k+1} dev", abs(arms[f"d{k+1}"]["dev_true"] - float(dev[f"d{k+1}"])) < 1e-9)
            check(f"{s[:8]} d{k+1} test", abs(arms[f"d{k+1}"]["test_true"]
                                             - mean(list(rows[s]["test"][f"d{k+1}"].values()))) < 1e-9)
        for d in range(MAXD + 1, CLAIMED + 1):
            check(f"{s[:8]} d{d} identity", abs(arms[f"d{d}"]["test_true"] - arms[f"d{MAXD}"]["test_true"]) < 1e-12)

    def hy(salt, tag):
        a = rep["arms"][salt]
        steps = [a[f"d{d+1}"]["test_true"] - a[f"d{d}"]["test_true"] for d in range(MAXD)]
        functional = 1 + sum(1 for x in steps if x > 0.02)
        return {
            f"H1_growing_the_library_raises_depth_above_three{tag}": functional >= 4,
            f"H2_value_is_monotone{tag}": all(x >= -1e-9 for x in steps),
            f"H3_dev_admission_produces_redundancy{tag}": any(x <= 0.02 for x in steps),
            f"H4_a_hundred_levels_is_still_not_a_hundred_capabilities{tag}":
                len({tuple(a[f"d{d}"]["state"]) for d in range(CLAIMED + 1)}) <= MAXD + 1,
            f"H5_hundred_wrappers_are_identical{tag}": all(
                abs(a[f"d{d}"]["test_true"] - a[f"d{MAXD}"]["test_true"]) < 1e-12 for d in range(MAXD, CLAIMED + 1)),
        }

    hy_ = {**hy(salts[0], ""), **hy(salts[1], " (salt 2)")}
    same = rep["arms"][salts[0]][f"d{MAXD}"]["state"] == rep["arms"][salts[1]][f"d{MAXD}"]["state"]
    mismatch = [k for k, v in hy_.items() if rep["hypotheses"][k]["supported"] != v]
    check("every hypothesis recomputes", not mismatch, mismatch[:3])
    check("hypothesis count", rep["hypotheses_supported"] == sum(hy_.values()) + int(same)
          and rep["hypotheses_total"] == len(hy_) + 1)
    check("H6 stable", rep["hypotheses"]["H6_library_outcome_is_stable_across_salts"]["supported"] == same)
    verdict = "MECHANISM_LIBRARY_RAISES_FUNCTIONAL_DEPTH" if (same and all(hy_.values())) else "NOT_SUPPORTED"
    check("verdict", rep["verdict"] == verdict)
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
                      "verdict": verdict}, indent=1))
    return 0 if not fail else 1


if __name__ == "__main__":
    raise SystemExit(main())
