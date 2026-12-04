#!/usr/bin/env python3
"""E358-C standalone offline verifier (stdlib + cryptography + the published QaaS verifier)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX = {"E358C_MANIFEST.json", "E358C_SIGNED_BODY.json", "E358C_VERIFICATION_RESULTS.json",
      "E358C_TAMPER_RESULTS.json", "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json",
      "E358C_OMEGA_SEAL.json"}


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


def main() -> int:
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    sys.path.insert(0, str(d))
    import verify_qaas_receipt as V
    rep = json.loads((d / "E358C_RUN_REPORT.json").read_text())
    pre = json.loads((d / "E358C_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E358C_PREREGISTRATION_FREEZE.json").read_text())
    ext = json.loads((d / "E358C_EXTERNAL_REVIEW_STATUS.json").read_text())
    dev = json.loads((d / "E358C_DEVIATIONS.json").read_text())
    man = json.loads((d / "E358C_MANIFEST.json").read_text())
    checks = []

    def ck(name, ok):
        checks.append((name, bool(ok)))

    ck("schema", rep["schema"] == "cain42.e358c.run_report.v1")
    ck("evolution", rep["evolution"] == "E358-C")
    ck("status line", rep["status"] == S)
    ck("prereg hash", sha((d / "E358C_PREREGISTRATION.json").read_bytes())
       == frz["preregistration_sha256"])
    r = rep["results"]
    A, B, B1 = r["L1"], r["L2"], r["B1"]
    ck("three anchored lifts", all(x.get("ok") and x.get("policy_hash") and x.get("anchor_sequence")
                                   for x in (A, B, B1)))
    ver = []
    for x in (A, B, B1):
        if x.get("anchor_receipt"):
            ver.append(V.verify_receipt(x["anchor_receipt"],
                                        pin=x["anchor_receipt"]["configuration_hash"],
                                        digest=x["entry_hash"])["verdict"])
    ck("receipts verify offline", len(ver) == 3 and all(v == "NOTARIZED" for v in ver))
    dg = A["entry_hash"]
    vt = V.verify_receipt(A["anchor_receipt"], pin=A["anchor_receipt"]["configuration_hash"],
                          digest=("0" if dg[0] != "0" else "1") + dg[1:])["verdict"]
    ck("tampered receipt rejected", vt == "NOT_VERIFIED")
    ck("per-epoch budget", r["SECOND"].get("reason") == "LIFT_BUDGET_EXHAUSTED")
    ck("lifetime quota", r["QUOTA"].get("reason") == "LIFT_QUOTA_EXHAUSTED")
    ck("no admin refused", str(r["NO_ADMIN"].get("reason", "")).startswith("POLICY_INVALID"))
    down_rows = [x for x in rep["ledger"] if x["principal"] == "agent:e358c:D"]
    ck("anchor down fails closed", r["DOWN"].get("ok") is False
       and str(r["DOWN"].get("reason", "")).startswith("ANCHOR_FAILED") and len(down_rows) == 0)
    prev = ""
    chain_ok = True
    for row in rep["ledger"]:
        base = "|".join([prev, row["statement_hash"], row["principal"],
                         repr(float(row["revocation_epoch"])), repr(float(row["not_after"])),
                         json.dumps(json.loads(row["approvers"])), row["reason"], row["ticket"]])
        payload = ("v2|" + base + "|" + row["policy_hash"]) if row["policy_hash"] else base
        chain_ok &= (sha(payload.encode()) == row["entry_hash"] and row["prev_hash"] == prev)
        prev = row["entry_hash"]
    ck("policy-bound anchored chain", chain_ok and len(rep["ledger"]) == 3
       and all(row["policy_hash"] and row.get("anchor_sequence") for row in rep["ledger"]))
    ck("no API key in report", "CAIN_API_KEY=" not in (d / "E358C_RUN_REPORT.json").read_text()
       and "cain_free_" not in (d / "E358C_RUN_REPORT.json").read_text())

    H = rep["hypotheses"]
    rec = {
        "H1_policy_admin_and_anchor": all(x.get("ok") and x.get("policy_hash") and x.get("anchor_sequence")
                                          for x in (A, B, B1)),
        "H2_lifetime_quota": (A.get("ok") and B.get("ok")
                              and r["QUOTA"].get("reason") == "LIFT_QUOTA_EXHAUSTED"),
        "H3_per_epoch_budget": r["SECOND"].get("reason") == "LIFT_BUDGET_EXHAUSTED",
        "H4_no_admin_refused": str(r["NO_ADMIN"].get("reason", "")).startswith("POLICY_INVALID"),
        "H5_anchor_down_fails_closed": (r["DOWN"].get("ok") is False
                                        and str(r["DOWN"].get("reason", "")).startswith("ANCHOR_FAILED")
                                        and len(down_rows) == 0),
        "H6_receipts_and_tamper": len(ver) == 3 and all(v == "NOTARIZED" for v in ver)
        and vt == "NOT_VERIFIED",
        "H7_policy_bound_chain": chain_ok and len(rep["ledger"]) == 3
        and all(row["policy_hash"] and row.get("anchor_sequence") for row in rep["ledger"]),
    }
    ck("hypotheses recomputed", all(H[k]["verdict"] == ("SUPPORTED" if v else "NOT_SUPPORTED")
                                    for k, v in rec.items()))
    ck("verdict", rep["verdict"] == "GOVERNED_RECOVERY_END_TO_END"
       and all(H[k]["verdict"] == "SUPPORTED" for k in H if not k.startswith("H8")))
    ck("external blocked", H["H8_external_review"]["verdict"] == "BLOCKED"
       and ext["status"] == "NOT_OBTAINED")
    ck("deviations", isinstance(dev.get("deviations"), list))
    ck("model calls zero", rep["resources"]["model_calls"] == 0
       and rep["resources"]["api_spend_usd"] == 0.0)
    ck("limits", len(rep["limits"]) >= 6)

    seqs = [A.get("anchor_sequence"), B.get("anchor_sequence"), B1.get("anchor_sequence")]
    ck("headline matches", man["headline"].get("sequences") == seqs
       and man["headline"]["verdict"] == rep["verdict"])
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts
                   and not p.name.endswith(("-wal", "-shm")))
    ck("manifest files", man["files"] == {str(p.relative_to(d)): sha(p.read_bytes())
                                         for p in files})
    ck("merkle root", man["merkle_root"] == merkle(files))
    try:
        from cryptography.hazmat.primitives import serialization
        pk = serialization.load_pem_public_key((d / "E358C_PUBKEY.pem").read_bytes()) \
            if (d / "E358C_PUBKEY.pem").exists() else None
        if pk is None:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
            pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
        pk.verify(bytes.fromhex(man["signature"]),
                  canon({k: v for k, v in man.items() if k != "signature"}))
        ck("manifest signature", True)
    except Exception as e:  # noqa: BLE001
        ck(f"manifest signature ({type(e).__name__})", False)
    ck("receipt verifiers shipped", (d / "verify_qaas_receipt.py").exists()
       and (d / "verify_pbft_qc_bundle.py").exists())
    ck("status in public summary", S in (d / "E358C_PUBLIC_SUMMARY.md").read_text())

    bad = [n_ for n_, ok in checks if not ok]
    for n_, ok in checks:
        print(("PASS " if ok else "FAIL ") + n_)
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
