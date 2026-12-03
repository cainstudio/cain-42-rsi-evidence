#!/usr/bin/env python3
"""LRL-1 standalone verifier: recompute the relay from the exported rows."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"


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

    rd = json.loads((root / "LRL_ROWS.json").read_text())
    rep = json.loads((root / "LRL_RUN_REPORT.json").read_text())
    pre = json.loads((root / "LRL_PREREGISTRATION.json").read_text())
    frz = json.loads((root / "LRL_ENGINE_FREEZE.json").read_text())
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

    def cell(salt, arm):
        return next(r for r in rows if r["salt"] == salt and r["arm"] == arm)

    for s in salts:
        for arm in ("ISOLATED", "NOINHERIT", "RELAY", "POISON"):
            r = cell(s, arm)
            check(f"{s[:8]} {arm} chain", r["chain"] == len(r["capabilities"]))
            check(f"{s[:8]} {arm} verified", all(v["verified"] for v in r["verified"]))
        rel = cell(s, "RELAY")
        check(f"{s[:8]} relay caps", [c["cap"] for c in rel["capabilities"]] == ["alpha", "beta", "gamma"])
        check(f"{s[:8]} relay rows", all(v["rows"] == rd["design"]["inputs"] for v in rel["verified"]))

    def hy(salt, tag):
        iso, noi, relay, poi = (cell(salt, a) for a in ("ISOLATED", "NOINHERIT", "RELAY", "POISON"))
        return {
            f"H1_isolation_stalls_the_chain{tag}": iso["chain"] == 1,
            f"H2_b_alone_cannot_build_beta{tag}": iso["blocked"]["beta_outside"] and not iso["beta_alone"],
            f"H3_relay_reaches_all_three{tag}": relay["chain"] == 3 and all(v["verified"] for v in relay["verified"]),
            f"H4_inheritance_is_necessary{tag}": noi["chain"] == 1,
            f"H5_reproduction_is_a_check_not_a_trust{tag}": poi.get("reproduction") is False and poi["chain"] == 1,
            f"H6_no_wrong_capability_is_ever_verified{tag}": all(
                v["verified"] for r in rows if r["salt"] == salt for v in r["verified"]),
        }

    hy_ = {**hy(salts[0], ""), **hy(salts[1], " (salt 2)")}
    mismatch = [k for k, v in hy_.items() if rep["hypotheses"][k]["supported"] != v]
    check("every hypothesis recomputes", not mismatch, mismatch[:3])
    check("hypothesis count", rep["hypotheses_supported"] == sum(hy_.values())
          and rep["hypotheses_total"] == len(hy_))
    verdict = "CROSS_LINEAGE_RELAY_SUPPORTED" if all(hy_.values()) else "NOT_SUPPORTED"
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
