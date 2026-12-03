#!/usr/bin/env python3
"""E325 standalone verifier — stdlib + cryptography, imports no CAIN code."""
import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = {"normalize.py", "run.py", "prereg.py", "attest.py"}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(paths):
    leaves = sorted(sha(p.read_bytes()) for p in paths)
    if not leaves:
        return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0]


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(n, ok, d=""):
        c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})

    man = json.loads((B / "E325_MANIFEST.json").read_text())
    ck("status", man.get("status") == S)
    ck("label", man.get("label") in ("TOP_STACK_NORMALIZED", "DEFECTS_FOUND"))
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("signature", True)
    except Exception as ex:  # noqa: BLE001
        ck("signature", False, ex)
    files = man.get("files", {})
    ck("files", all((B / k).exists() for k in files))
    ck("hashes", not [k for k, h in files.items() if (B / k).exists() and sha((B / k).read_bytes()) != h])
    ck("merkle", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts}
    extra = {"E325_MANIFEST.json", "E325_SIGNED_BODY.json", "E325_VERIFICATION_RESULTS.json", "MANIFEST.json",
             "MERKLE_ROOT.txt", "PUBLICATION.json", "E325_OMEGA_SEAL.json", "E325_TAMPER_RESULTS.json"}
    ck("no unlisted", not (present - set(files) - extra), sorted(present - set(files) - extra)[:5])
    ck("code withheld", not any((B / n).exists() for n in ENG))
    pre = json.loads((B / "E325_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E325_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E325_RUN_REPORT.json").read_text())
    ev = json.loads((B / "E325_REMEDIATION.json").read_text())
    ck("prereg hash", sha((B / "E325_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("external not faked", json.loads((B / "E325_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")
    homes = ev["homes"]
    ck("homes", len(homes) == 4 and set(homes) == {"cainstudio", "mcpgate", "clawx", "huggingface"})
    ck("run inversions zero", all(h["run_inversions"] == 0 for h in homes.values()))
    ck("pair fixed", all(h["e306_before_e307"] in (True, None) for h in homes.values()))
    ck("idempotent", all(h["idempotent"] for h in homes.values()))
    ck("injection repaired", all(h["injection_repaired"] in (True, None) for h in homes.values()))
    ck("surface intact", rep["hypotheses"]["H7_surface_intact"]["verdict"] == "SUPPORTED"
       and rep["hypotheses"]["H7_surface_intact"]["completeness"]
       and rep["hypotheses"]["H7_surface_intact"]["seals"])
    req = ["H1_defect_confirmed", "H2_pair_fixed", "H3_zero_run_inversions", "H4_idempotent",
           "H5_content_preserved", "H6_injection_repaired", "H7_surface_intact"]
    ck("hypotheses", all(rep["hypotheses"][k]["verdict"] == "SUPPORTED" for k in req))
    verdict = "TOP_STACK_NORMALIZED" if all(rep["hypotheses"][k]["verdict"] == "SUPPORTED" for k in req) else "DEFECTS_FOUND"
    ck("verdict", verdict == rep["verdict"] == ev["verdict"] == man["label"], f"{verdict} vs {rep['verdict']}")
    hd = man.get("headline", {})
    ck("headline", hd.get("homes") == 4 and hd.get("run_inversions") == 0 and hd.get("pair_fixed") is True
       and hd.get("idempotent") is True and hd.get("injection_repaired") is True)
    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e325.verify.v1", "checks": len(c), "passed": passed,
                      "failed": [x for x in c if not x["ok"]], "verdict": verdict}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
