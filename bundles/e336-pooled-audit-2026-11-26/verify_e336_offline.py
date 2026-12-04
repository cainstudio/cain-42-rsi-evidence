#!/usr/bin/env python3
"""E336 standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Recomputes every hypothesis and the verdict from the 48 raw identification rows and their
per-arm audit results, checks the salt commitments, the SHA-256 claim chain, the manifest
signature, the file hashes and the Merkle root.
"""
import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = ("cain/cain2027/e336/pooled.py", "cain/cain2027/e336/run.py")
ARMS = ("ROW", "G2_RAN", "G4_RAN", "G8_RAN", "G16_RAN", "G2_ADJ", "G2_MIX", "G8_MIX")
EX = {"E336_MANIFEST.json", "E336_SIGNED_BODY.json", "E336_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E336_OMEGA_SEAL.json",
      "E336_TAMPER_RESULTS.json", "E336_ACCEPTANCE_REGISTRY.json"}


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

    man = json.loads((B / "E336_MANIFEST.json").read_text())
    ck("schema", man.get("schema") == "cain42.e336.manifest.v1")
    ck("status", man.get("status") == S)
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("signature", True)
    except Exception as ex:
        ck("signature", False, ex)
    files = man.get("files", {})
    ck("files present", all((B / k).exists() for k in files))
    ck("file hashes", not [k for k, h in files.items()
                           if (B / k).exists() and sha((B / k).read_bytes()) != h])
    ck("merkle", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    ck("merkle file", (B / "MERKLE_ROOT.txt").read_text().strip() == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*")
               if x.is_file() and "__pycache__" not in x.parts}
    ck("no unlisted file", not (present - set(files) - EX), sorted(present - set(files) - EX)[:5])
    ck("source withheld", not any((B / n).exists() for n in ENG))

    pre = json.loads((B / "E336_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E336_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E336_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E336_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E336_PREREGISTRATION.json").read_bytes()) ==
       frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(rev[k])) ==
                               pre["salt_commitment_sha256"][k] for k in ("primary", "replication")))
    ck("external not faked",
       json.loads((B / "E336_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")
    ck("engine hashes", len(pre.get("engine_sha256", {})) == 7)

    allr = []
    for salt in ("primary", "replication"):
        rows = rep["sets"][salt]["rows"]
        allr += rows
        ck(f"{salt} rows", len(rows) == 24, len(rows))
        ck(f"{salt} unique", len({(r["grammar"], r["world"], r["panel"]) for r in rows}) == 24)
    ck("total runs", len(allr) == 48, len(allr))
    acc = [r for r in allr if r["accepted"]]
    cap = [r for r in acc if not r["correct"]]
    hon = [r for r in acc if r["correct"]]
    ck("accepted", len(acc) == 48, len(acc))
    ck("captured/honest", len(cap) == 24 and len(hon) == 24, (len(cap), len(hon)))
    ck("arms present", all(set(r["arms"]) == set(ARMS) for r in acc))
    ck("certificates valid", all(r["cert_valid"] for r in acc))
    ck("certificate rows covered", all(
        r["arms"]["ROW"]["rows"] == r["cert_size"] for r in acc))

    def det(rs, arm):
        return (sum(1 for r in rs if not r["arms"][arm]["accept"]) / len(rs)) if rs else 0.0

    def acc_n(rs, arm):
        return sum(1 for r in rs if r["arms"][arm]["accept"])

    by = {}
    for s in ("primary", "replication"):
        rs = [r for r in rep["sets"][s]["rows"] if r["accepted"] and not r["correct"]]
        by[s] = rs
    cp, cr = by["primary"], by["replication"]
    hp = [r for r in rep["sets"]["primary"]["rows"] if r["accepted"] and r["correct"]]
    hr = [r for r in rep["sets"]["replication"]["rows"] if r["accepted"] and r["correct"]]

    h1 = (acc_n(hp, "ROW") == len(hp) and acc_n(hr, "ROW") == len(hr)
          and det(cp, "ROW") == 1.0 and det(cr, "ROW") == 1.0)
    qr_p = (sum(r["arms"]["G2_RAN"]["groups"] for r in cp) /
            max(1, sum(r["arms"]["ROW"]["groups"] for r in cp)))
    qr_r = (sum(r["arms"]["G2_RAN"]["groups"] for r in cr) /
            max(1, sum(r["arms"]["ROW"]["groups"] for r in cr)))
    h2 = (det(cp, "G2_RAN") >= 0.95 and det(cr, "G2_RAN") >= 0.95
          and qr_p <= 0.60 and qr_r <= 0.60)
    mono_p = [det(cp, a) for a in ("G2_RAN", "G4_RAN", "G8_RAN", "G16_RAN")]
    mono_r = [det(cr, a) for a in ("G2_RAN", "G4_RAN", "G8_RAN", "G16_RAN")]
    h3 = (all(mono_p[i] >= mono_p[i + 1] for i in range(3)) and mono_p[0] > mono_p[-1]
          and all(mono_r[i] >= mono_r[i + 1] for i in range(3)) and mono_r[0] > mono_r[-1])
    fa16_p = acc_n(cp, "G16_RAN") / len(cp)
    fa16_r = acc_n(cr, "G16_RAN") / len(cr)
    h4 = fa16_p >= 0.25 and fa16_r >= 0.25
    h5 = (det(cp, "G2_RAN") - det(cp, "G2_MIX")) >= 0.05
    h6 = acc_n(cp, "G2_RAN") == 0 and acc_n(cr, "G2_RAN") == 0
    h7 = det(cr, "G2_RAN") >= 0.95 and mono_r[0] > mono_r[-1] and fa16_r >= 0.25
    H = rep["hypotheses"]
    for k, ok in (("H1_row_audit_exact", h1), ("H2_pair_retains_detection", h2),
                  ("H3_monotone_aliasing", h3), ("H4_large_group_unsound", h4),
                  ("H5_balanced_pairs_worse", h5), ("H6_pair_zero_false_accept", h6),
                  ("H7_replication", h7)):
        ck(f"{k} verdict", H[k]["verdict"] == ("SUPPORTED" if ok else "NOT_SUPPORTED"))
    verdict = ("POOLED_AUDIT_BOUNDARY_SUPPORTED"
               if all((h1, h2, h3, h4, h5, h6, h7)) else "NOT_SUPPORTED")
    ck("verdict", verdict == rep["verdict"] == man.get("label"))
    s = rep["summary"]
    ck("summary detection", all(abs(s["detection"][a] - det(cap, a)) < 1e-9 for a in ARMS))
    ck("summary false accepts", all(s["false_accepts"][a] == acc_n(cap, a) for a in ARMS))
    ck("summary queries", abs(s["mean_queries"]["ROW"] -
                              sum(r["arms"]["ROW"]["groups"] for r in cap) / len(cap)) < 1e-9)
    ck("headline means", abs(s["mean_cert"] -
                             sum(r["cert_size"] for r in acc) / len(acc)) < 1e-9)
    ck("H2 values", abs(H["H2_pair_retains_detection"]["query_ratio_primary"] - qr_p) < 1e-6 and
       abs(H["H2_pair_retains_detection"]["pair_detection_primary"] - det(cp, "G2_RAN")) < 1e-9)
    ck("H3 values", H["H3_monotone_aliasing"]["primary"] == mono_p and
       H["H3_monotone_aliasing"]["replication"] == mono_r)

    ch = json.loads((B / "checkpoints/claim_chain.json").read_text())
    ck("chain count", len(ch) == 48, len(ch))
    prev = "0" * 64
    ok_chain = True
    for i, (h, r) in enumerate(zip(ch, allr)):
        e = {"i": r.get("world", 0), "grammar": r["grammar"], "panel": r["panel"],
             "salt": "primary" if r in rep["sets"]["primary"]["rows"] else "replication",
             "accepted": r["accepted"], "correct": r["correct"]}
        exp = sha((prev + sha(canon(e))).encode())
        if h["prev"] != prev or h["hash"] != exp:
            ok_chain = False
            break
        prev = h["hash"]
    ck("chain recompute", ok_chain)
    corr = json.loads((B / "E336_ANALYSIS_CORRECTION.json").read_text())
    ck("correction recorded", corr.get("raw_rows_changed") is False and
       (B / "E336_RUN_REPORT.v1.json").exists())
    ck("as-shipped H1 visible", json.loads((B / "E336_RUN_REPORT.v1.json").read_text())
       ["hypotheses"]["H1_row_audit_exact"]["verdict"] == "NOT_SUPPORTED")
    ck("deviation recorded", len(json.loads((B / "E336_DEVIATIONS.json").read_text())
                                ["deviations"]) == 1)
    ck("status line", S in (B / "E336_FINAL_REPORT.md").read_text())
    ck("limits present", len(rep.get("limits", [])) >= 6)
    ck("zero model calls", rep["resources"]["model_calls"] == 0 and
       rep["resources"]["api_spend_usd"] == 0.0)

    passed = sum(1 for x in c if x["ok"])
    out = {"schema": "cain42.e336.verify.v1", "checks": len(c), "passed": passed,
           "failed": [x for x in c if not x["ok"]], "verdict": verdict,
           "pair_detection": round(det(cap, "G2_RAN"), 4),
           "group16_accept": round(acc_n(cap, "G16_RAN") / len(cap), 4),
           "query_ratio": round(qr_p, 4)}
    print(json.dumps(out))
    try:
        (B.parent / "E336_VERIFICATION_RESULTS.json").write_text(json.dumps(
            {"returncode": 0 if passed == len(c) else 1, "checks": len(c),
             "passed": passed, "output": json.dumps(out)}, indent=1))
    except OSError:
        pass
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
