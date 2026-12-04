#!/usr/bin/env python3
"""E355-A standalone offline verifier (stdlib + cryptography + the published QaaS verifier).

Re-verifies the live QaaS receipts from the bundle, recomputes the hypotheses and verdict, and
checks the manifest. It imports no CAIN engine code; the receipt verifier is the published
standalone verifier shipped in the bundle.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX = {"E355A_MANIFEST.json", "E355A_SIGNED_BODY.json", "E355A_VERIFICATION_RESULTS.json",
      "E355A_TAMPER_RESULTS.json", "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json",
      "E355A_OMEGA_SEAL.json"}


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
    rep = json.loads((d / "E355A_RUN_REPORT.json").read_text())
    pre = json.loads((d / "E355A_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E355A_PREREGISTRATION_FREEZE.json").read_text())
    ext = json.loads((d / "E355A_EXTERNAL_REVIEW_STATUS.json").read_text())
    dev = json.loads((d / "E355A_DEVIATIONS.json").read_text())
    man = json.loads((d / "E355A_MANIFEST.json").read_text())
    checks = []

    def ck(name, ok):
        checks.append((name, bool(ok)))

    ck("schema", rep["schema"] == "cain42.e355a.run_report.v1")
    ck("evolution", rep["evolution"] == "E355-A")
    ck("status line", rep["status"] == S)
    ck("prereg hash", sha((d / "E355A_PREREGISTRATION.json").read_bytes())
       == frz["preregistration_sha256"])
    ck("heads match freeze", rep["results"]["heads"] == frz["heads"])
    res = rep["results"]
    A = res["notarizations"].get("A", {})
    B = res["notarizations"].get("B", {})
    R = res["notarizations"].get("A_replay", {})

    def offline(rec, digest):
        if not rec.get("receipt") or not rec.get("pin"):
            return {"verdict": "MISSING", "checks": []}
        return V.verify_receipt(rec["receipt"], pin=rec["pin"], digest=digest)

    va = offline(A, A.get("digest"))
    vb = offline(B, B.get("digest"))
    vr = offline(R, R.get("digest"))
    tampered = res.get("tampered_digest")
    vt = (V.verify_receipt(A["receipt"], pin=A["pin"], digest=tampered)
          if A.get("receipt") and A.get("pin") and tampered else {"verdict": "MISSING"})
    vrt = (V.verify_receipt(R["receipt"], pin=R["pin"], digest=tampered)
           if R.get("receipt") and R.get("pin") and tampered else {"verdict": "MISSING"})

    ck("A NOTARIZED", A.get("http") == 200 and A.get("response", {}).get("verdict") == "NOTARIZED")
    ck("B NOTARIZED", B.get("http") == 200 and B.get("response", {}).get("verdict") == "NOTARIZED")
    ck("offline A NOTARIZED", va.get("verdict") == "NOTARIZED")
    ck("offline B NOTARIZED", vb.get("verdict") == "NOTARIZED")
    ck("COMMIT_QC quorum", all(c["ok"] for c in va.get("checks", []) if "COMMIT_QC" in c["check"])
       and all(c["ok"] for c in vb.get("checks", []) if "COMMIT_QC" in c["check"]))
    ck("tampered rejected", vt.get("verdict") != "NOTARIZED")
    ck("distinct heads", A.get("digest") != B.get("digest") and A.get("sequence") != B.get("sequence"))
    ck("replay NOTARIZED", vr.get("verdict") == "NOTARIZED")
    ck("replay rejects tampered", vrt.get("verdict") != "NOTARIZED")
    ck("cluster recorded", res.get("cluster") == "cain-mr-03")
    _txt = (d / "E355A_RUN_REPORT.json").read_text()
    ck("no API key in report", "CAIN_API_KEY=" not in _txt and "cain_free_" not in _txt)

    rec = {
        "H1_live_anchor_accepted": (A.get("http") == 200 and
                                    A.get("response", {}).get("verdict") == "NOTARIZED" and
                                    B.get("http") == 200 and
                                    B.get("response", {}).get("verdict") == "NOTARIZED"),
        "H2_quorum_receipt": all(c["ok"] for c in va.get("checks", []) if "COMMIT_QC" in c["check"])
        and all(c["ok"] for c in vb.get("checks", []) if "COMMIT_QC" in c["check"]),
        "H3_offline_verification": va.get("verdict") == "NOTARIZED" and vb.get("verdict") == "NOTARIZED",
        "H4_tampered_head_rejected": vt.get("verdict") != "NOTARIZED",
        "H5_distinct_heads": A.get("digest") != B.get("digest") and A.get("sequence") != B.get("sequence"),
        "H6_replay_binds_a": vr.get("verdict") == "NOTARIZED" and vrt.get("verdict") != "NOTARIZED",
    }
    H = rep["hypotheses"]
    ck("hypotheses recomputed", all(H[k]["verdict"] == ("SUPPORTED" if v else "NOT_SUPPORTED")
                                    for k, v in rec.items()))
    ck("recorded receipts match recompute", A.get("verify", {}).get("verdict") == va.get("verdict")
       and B.get("verify", {}).get("verdict") == vb.get("verdict")
       and R.get("verify", {}).get("verdict") == vr.get("verdict")
       and res.get("tampered_verify", {}).get("verdict") == vt.get("verdict")
       and res.get("replay_verify_tampered", {}).get("verdict") == vrt.get("verdict"))
    ck("H1", H["H1_live_anchor_accepted"]["verdict"] == "SUPPORTED")
    ck("H2", H["H2_quorum_receipt"]["verdict"] == "SUPPORTED")
    ck("H3", H["H3_offline_verification"]["verdict"] == "SUPPORTED")
    ck("H4", H["H4_tampered_head_rejected"]["verdict"] == "SUPPORTED")
    ck("H5", H["H5_distinct_heads"]["verdict"] == "SUPPORTED")
    ck("H6", H["H6_replay_binds_a"]["verdict"] == "SUPPORTED")
    expected = "LIVE_LEDGER_ANCHORED"
    ck("verdict", rep["verdict"] == expected
       and all(H[k]["verdict"] == "SUPPORTED" for k in H if not k.startswith("H7")))
    ck("external blocked", H["H7_external_review"]["verdict"] == "BLOCKED"
       and ext["status"] == "NOT_OBTAINED")
    ck("deviations", isinstance(dev.get("deviations"), list))
    ck("model calls zero", rep["resources"]["model_calls"] == 0
       and rep["resources"]["api_spend_usd"] == 0.0)
    ck("limits", len(rep["limits"]) >= 6)

    HEAD = ("heads", "cluster", "tampered_digest")
    ck("headline matches", all(man["headline"][k] == res[k] for k in HEAD)
       and man["headline"]["verdict"] == rep["verdict"])
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts
                   and not p.name.endswith(("-wal", "-shm")))
    ck("manifest files", man["files"] == {str(p.relative_to(d)): sha(p.read_bytes())
                                         for p in files})
    ck("merkle root", man["merkle_root"] == merkle(files))
    try:
        from cryptography.hazmat.primitives import serialization
        pk = serialization.load_pem_public_key((d / "E355A_PUBKEY.pem").read_bytes()) \
            if (d / "E355A_PUBKEY.pem").exists() else None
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
    ck("status in public summary", S in (d / "E355A_PUBLIC_SUMMARY.md").read_text())

    bad = [n_ for n_, ok in checks if not ok]
    for n_, ok in checks:
        print(("PASS " if ok else "FAIL ") + n_)
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
