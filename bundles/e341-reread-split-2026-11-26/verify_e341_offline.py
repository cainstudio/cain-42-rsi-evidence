#!/usr/bin/env python3
"""E341 standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Recomputes every hypothesis and the verdict from the 48 raw identification rows and their
per-arm Monte Carlo accept rates and label reads, checks the salt commitments, the SHA-256
claim chain, the manifest signature, the file hashes and the Merkle root.
"""
import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = ("cain/cain2027/e341/reread.py", "cain/cain2027/e341/run.py")
ARMS = ("G8_T0_E01", "G8_T1_E01", "G8_R3_E01", "G8_SEL_E01", "G8_SPLIT_E01",
        "G8_T0_E05", "G8_T1_E05", "G8_R3_E05", "G8_SEL_E05", "G8_SPLIT_E05", "ROW_EXACT")
EX = {"E341_MANIFEST.json", "E341_SIGNED_BODY.json", "E341_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E341_OMEGA_SEAL.json",
      "E341_TAMPER_RESULTS.json", "E341_ACCEPTANCE_REGISTRY.json"}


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

    man = json.loads((B / "E341_MANIFEST.json").read_text())
    ck("schema", man.get("schema") == "cain42.e341.manifest.v1")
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

    pre = json.loads((B / "E341_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E341_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E341_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E341_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E341_PREREGISTRATION.json").read_bytes()) ==
       frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(rev[k])) ==
                               pre["salt_commitment_sha256"][k] for k in ("primary", "replication")))
    ck("external not faked",
       json.loads((B / "E341_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")
    ck("engine hashes", len(pre.get("engine_sha256", {})) == 8)
    ck("calibration disclosed", "calibrat" in json.dumps(pre).lower())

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
    ck("draw accounting", all(r["arms"][a]["draws"] == 100 and 0 <= r["arms"][a]["accepts"] <= 100
                              for r in acc for a in ARMS))
    ck("accept rate consistency", all(abs(r["arms"][a]["accept_rate"] -
                                          r["arms"][a]["accepts"] / r["arms"][a]["draws"]) < 1e-12
                                      for r in acc for a in ARMS))

    def det(rs, a):
        return sum(1.0 - r["arms"][a]["accept_rate"] for r in rs) / len(rs) if rs else 0.0

    def fr(rs, a):
        return sum(1.0 - r["arms"][a]["accept_rate"] for r in rs) / len(rs) if rs else 0.0

    def reads(rs, a):
        return sum(r["arms"][a]["mean_labels"] for r in rs) / len(rs) if rs else 0.0

    def by_salt(s):
        rs = rep["sets"][s]["rows"]
        return ([r for r in rs if r["accepted"] and not r["correct"]],
                [r for r in rs if r["accepted"] and r["correct"]])

    cp, hp = by_salt("primary")
    cr, hr = by_salt("replication")
    h1 = fr(hon, "G8_T1_E05") <= 0.20 and det(cap, "G8_T1_E05") <= 0.85
    h2 = det(cap, "G8_R3_E05") >= 0.99 and fr(hon, "G8_R3_E05") >= 0.40
    h3 = det(cap, "G8_R3_E01") >= 0.99 and fr(hon, "G8_R3_E01") <= 0.10
    h4 = (abs(det(cap, "G8_SEL_E01") - det(cap, "G8_R3_E01")) <= 0.02
          and reads(hon, "G8_SEL_E01") <= 0.70 * reads(hon, "G8_R3_E01"))
    h5 = det(cap, "G8_T1_E01") <= 0.85 and fr(hon, "G8_T1_E01") <= 0.05
    h6 = (fr(hon, "G8_SPLIT_E05") <= fr(hon, "G8_R3_E05") - 0.08
          and det(cap, "G8_SPLIT_E05") >= 0.99)
    h7 = (fr(hr, "G8_T1_E05") <= 0.20 and det(cr, "G8_T1_E05") <= 0.85
          and det(cr, "G8_R3_E05") >= 0.99 and fr(hr, "G8_R3_E05") >= 0.40
          and det(cr, "G8_R3_E01") >= 0.99 and fr(hr, "G8_R3_E01") <= 0.10
          and abs(det(cr, "G8_SEL_E01") - det(cr, "G8_R3_E01")) <= 0.02
          and reads(hr, "G8_SEL_E01") <= 0.70 * reads(hr, "G8_R3_E01")
          and det(cr, "G8_T1_E01") <= 0.85 and fr(hr, "G8_T1_E01") <= 0.05
          and fr(hr, "G8_SPLIT_E05") <= fr(hr, "G8_R3_E05") - 0.08
          and det(cr, "G8_SPLIT_E05") >= 0.99)
    H = rep["hypotheses"]
    for k, ok in (("H1_static_tolerance_tradeoff_replicates", h1),
                  ("H2_reread_restores_detection_not_liveness", h2),
                  ("H3_low_noise_reread_wins", h3), ("H4_selective_re_read_is_cheap", h4),
                  ("H5_tolerance_hides_at_low_noise", h5),
                  ("H6_split_beats_reread_at_high_noise", h6), ("H7_replication", h7)):
        ck(f"{k} verdict", H[k]["verdict"] == ("SUPPORTED" if ok else "NOT_SUPPORTED"))
    verdict = ("REREAD_BOUNDARY_SUPPORTED"
               if all((h1, h2, h3, h4, h5, h6, h7)) else "NOT_SUPPORTED")
    ck("verdict", verdict == rep["verdict"] == man.get("label"))
    sm = rep["summary"]
    ck("summary detection", all(abs(sm["detection"][a] - det(cap, a)) < 1e-9 for a in ARMS))
    ck("summary false refusal", all(abs(sm["false_refusal"][a] - fr(hon, a)) < 1e-9 for a in ARMS))
    ck("summary labels", all(abs(sm["mean_labels"][a] - reads(hon, a)) < 1e-9 for a in ARMS))
    ck("H4 values", abs(H["H4_selective_re_read_is_cheap"]["ratio"] -
                        reads(hon, "G8_SEL_E01") / reads(hon, "G8_R3_E01")) < 1e-9)
    ck("H4 arm values", abs(H["H4_selective_re_read_is_cheap"]["detection_full"] -
                            det(cap, "G8_R3_E01")) < 1e-9 and
       abs(H["H4_selective_re_read_is_cheap"]["detection_sel"] -
           det(cap, "G8_SEL_E01")) < 1e-9 and
       abs(H["H4_selective_re_read_is_cheap"]["reads_full"] -
           reads(hon, "G8_R3_E01")) < 1e-9 and
       abs(H["H4_selective_re_read_is_cheap"]["reads_sel"] -
           reads(hon, "G8_SEL_E01")) < 1e-9)
    ck("H1 values", abs(H["H1_static_tolerance_tradeoff_replicates"]["false_refusal"] -
                        fr(hon, "G8_T1_E05")) < 1e-9 and
       abs(H["H1_static_tolerance_tradeoff_replicates"]["detection"] -
           det(cap, "G8_T1_E05")) < 1e-9)
    ck("H2 values", abs(H["H2_reread_restores_detection_not_liveness"]["false_refusal"] -
                        fr(hon, "G8_R3_E05")) < 1e-9 and
       abs(H["H2_reread_restores_detection_not_liveness"]["detection"] -
           det(cap, "G8_R3_E05")) < 1e-9)
    ck("H3 values", abs(H["H3_low_noise_reread_wins"]["false_refusal"] -
                        fr(hon, "G8_R3_E01")) < 1e-9 and
       abs(H["H3_low_noise_reread_wins"]["detection"] -
           det(cap, "G8_R3_E01")) < 1e-9)
    ck("H5 values", abs(H["H5_tolerance_hides_at_low_noise"]["detection"] -
                        det(cap, "G8_T1_E01")) < 1e-9 and
       abs(H["H5_tolerance_hides_at_low_noise"]["false_refusal"] -
           fr(hon, "G8_T1_E01")) < 1e-9)
    ck("H6 values", abs(H["H6_split_beats_reread_at_high_noise"]["split_false_refusal"] -
                        fr(hon, "G8_SPLIT_E05")) < 1e-9 and
       abs(H["H6_split_beats_reread_at_high_noise"]["reread_false_refusal"] -
           fr(hon, "G8_R3_E05")) < 1e-9 and
       abs(H["H6_split_beats_reread_at_high_noise"]["split_detection"] -
           det(cap, "G8_SPLIT_E05")) < 1e-9)
    ck("mean cert", abs(sm["mean_cert"] - sum(r["cert_size"] for r in acc) / len(acc)) < 1e-9)

    ch = json.loads((B / "checkpoints/claim_chain.json").read_text())
    ck("chain count", len(ch) == 48, len(ch))
    prev = "0" * 64
    okc = True
    for h, r in zip(ch, allr):
        e = {"i": r.get("world", 0), "grammar": r["grammar"], "panel": r["panel"],
             "salt": "primary" if r in rep["sets"]["primary"]["rows"] else "replication",
             "accepted": r["accepted"], "correct": r["correct"]}
        if h["prev"] != prev or h["hash"] != sha((prev + sha(canon(e))).encode()):
            okc = False
            break
        prev = h["hash"]
    ck("chain recompute", okc)
    ck("deviation recorded", len(json.loads((B / "E341_DEVIATIONS.json").read_text())
                                 ["deviations"]) == 0)
    ck("status line", S in (B / "E341_FINAL_REPORT.md").read_text())
    ck("limits present", len(rep.get("limits", [])) >= 7)
    ck("zero model calls", rep["resources"]["model_calls"] == 0 and
       rep["resources"]["api_spend_usd"] == 0.0)

    passed = sum(1 for x in c if x["ok"])
    out = {"schema": "cain42.e341.verify.v1", "checks": len(c), "passed": passed,
           "failed": [x for x in c if not x["ok"]], "verdict": verdict,
           "e01_r3_det": round(det(cap, "G8_R3_E01"), 4),
           "e01_r3_fr": round(fr(hon, "G8_R3_E01"), 4),
           "e01_sel_det": round(det(cap, "G8_SEL_E01"), 4),
           "e01_sel_fr": round(fr(hon, "G8_SEL_E01"), 4),
           "e05_r3_fr": round(fr(hon, "G8_R3_E05"), 4),
           "e05_split_fr": round(fr(hon, "G8_SPLIT_E05"), 4),
           "e05_split_det": round(det(cap, "G8_SPLIT_E05"), 4)}
    print(json.dumps(out))
    try:
        (B.parent / "E341_VERIFICATION_RESULTS.json").write_text(json.dumps(
            {"returncode": 0 if passed == len(c) else 1, "checks": len(c),
             "passed": passed, "output": json.dumps(out)}, indent=1))
    except OSError:
        pass
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
