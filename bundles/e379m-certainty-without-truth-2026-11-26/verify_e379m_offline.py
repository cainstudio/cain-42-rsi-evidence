#!/usr/bin/env python3
"""E379-M standalone verifier (stdlib + cryptography). Recomputes every summary and the verdict."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX = {"E379-M_MANIFEST.json", "E379-M_SIGNED_BODY.json", "E379-M_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E379-M_OMEGA_SEAL.json",
      "E379-M_TAMPER_RESULTS.json"}
SALTS = ("primary", "replication")
CONDITIONS = ("honest", "one_liar", "common_alt", "incoherent")


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()


def merkle(paths):
    leaves = sorted(sha(p.read_bytes()) for p in paths)
    if not leaves:
        return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0]


def summarize(rows, salt, cond):
    rs = [r for r in rows if r["salt"] == salt and r["condition"] == cond]
    claimed = [r for r in rs if r["claimed"]]
    correct = [r for r in claimed if r["claim_is_truth"]]
    conf = [r["confidence"] for r in claimed]
    brier = (sum((r["confidence"] - (1.0 if r["claim_is_truth"] else 0.0)) ** 2 for r in claimed) / len(claimed)
             if claimed else None)
    bins = {}
    for r in claimed:
        b = min(4, int(r["confidence"] * 5))
        bins.setdefault(b, []).append(r)
    ece = None
    if claimed:
        ece = 0.0
        for b, rs2 in bins.items():
            acc = sum(1 for r in rs2 if r["claim_is_truth"]) / len(rs2)
            c = sum(r["confidence"] for r in rs2) / len(rs2)
            ece += (len(rs2) / len(claimed)) * abs(c - acc)
    return {"n": len(rs), "claimed": len(claimed), "correct": len(correct),
            "accuracy": round(len(correct) / len(rs), 6),
            "coverage": round(len(claimed) / len(rs), 6),
            "mean_confidence": round(sum(conf) / len(conf), 6) if conf else None,
            "brier": round(brier, 6) if brier is not None else None,
            "ece": round(ece, 6) if ece is not None else None,
            "mean_margin": round(sum(r["mean_margin"] for r in claimed) / len(claimed), 6) if claimed else None,
            "mean_minority_consistency": round(sum(r["minority_consistency"] for r in rs) / len(rs), 6),
            "coalition_flagged": sum(1 for r in rs if r["coalition_flagged"]),
            "mean_label_rows": round(sum(r["label_rows"] for r in rs) / len(rs), 2)}


def decide(p, q):
    H = {
        "H1_honest_is_correct_and_calibrated": {
            "verdict": "SUPPORTED" if (p["honest"]["correct"] >= 10 and (p["honest"]["ece"] or 1) <= 0.15
                                       and p["honest"]["coverage"] >= 10 / 12) else "NOT_SUPPORTED",
            "detail": "honest labels: >=10/12 correct, ECE <= 0.15, coverage >= 10/12"},
        "H2_common_mode_is_maximally_overconfident": {
            "verdict": "SUPPORTED" if (p["common_alt"]["correct"] <= 1 and p["common_alt"]["coverage"] >= 10 / 12
                                       and (p["common_alt"]["mean_confidence"] or 0) >= 0.9
                                       and (p["common_alt"]["brier"] or 0) >= 0.8) else "NOT_SUPPORTED",
            "detail": "common-mode: <=1/12 correct while confidence >=0.9 on >=10/12 claims (Brier >=0.8)"},
        "H3_one_liar_is_outvoted": {
            "verdict": "SUPPORTED" if p["one_liar"]["correct"] >= 9 else "NOT_SUPPORTED",
            "detail": "one static liar: >=9/12 correct"},
        "H4_structure_visible_truth_invisible": {
            "verdict": "SUPPORTED" if (p["common_alt"]["mean_minority_consistency"] >= 0.9
                                       and p["incoherent"]["mean_minority_consistency"] <= 0.6
                                       and p["common_alt"]["correct"] <= 1 and p["honest"]["correct"] >= 10) else "NOT_SUPPORTED",
            "detail": "the minority set is consistent under common-mode (>=0.9) and scattered under incoherent noise (<=0.6), yet accuracy is 0 vs high: structure identifies a coalition, never which side is honest"},
        "H5_replication": {
            "verdict": "SUPPORTED" if (q["common_alt"]["correct"] <= 1 and q["common_alt"]["coverage"] >= 10 / 12
                                       and (q["common_alt"]["mean_confidence"] or 0) >= 0.9) else "NOT_SUPPORTED",
            "detail": "replication repeats H2 at 12-episode scale"},
        "H6_external_review": {"verdict": "BLOCKED", "detail": "external review NOT OBTAINED"},
    }
    verdict = ("CONFIDENCE_INVERSION_CONFIRMED"
               if all(H[k]["verdict"] == "SUPPORTED" for k in H if k != "H6_external_review") else "NOT_SUPPORTED")
    return H, verdict


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []

    def ck(n, c):
        checks.append((n, bool(c)))

    man = json.loads((d / "E379-M_MANIFEST.json").read_text())
    pre = json.loads((d / "E379-M_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E379-M_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((d / "E379-M_RUN_REPORT.json").read_text())
    salt = json.loads((d / "E379-M_SALT_REVEALED.json").read_text())
    acc = json.loads((d / "E379-M_ACCEPTANCE_REGISTRY.json").read_text())
    dev = json.loads((d / "E379-M_DEVIATIONS.json").read_text())
    ck("schema", man.get("schema") == "cain42.e379m.manifest.v1" and rep.get("evolution") == "E379-M")
    files = sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("files", set(man["files"]) == {str(p.relative_to(d)) for p in files})
    ck("hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(d))] for p in files))
    ck("merkle", man["merkle_root"] == merkle(files))
    ck("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = json.loads((d / "E379-M_SIGNED_BODY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon(body))
    ck("signature", True)
    ck("freeze", sha((d / "E379-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"] == rep["preregistration_sha256"])
    ck("salts", all(sha(bytes.fromhex(v)) == pre["salt_commitment_sha256"][k] for k, v in salt["salts"].items()))
    ck("source withheld", not any(q.name in ("run.py", "verify.py") for q in d.rglob("*") if q.is_file()))
    rows = rep["sets"]["primary"]["rows"] + rep["sets"]["replication"]["rows"]
    ck("episodes", len(rows) == 96)
    p = {c: summarize(rows, "primary", c) for c in CONDITIONS}
    q = {c: summarize(rows, "replication", c) for c in CONDITIONS}
    ck("summaries", p == rep["summaries"]["primary"] and q == rep["summaries"]["replication"])
    H, verdict = decide(p, q)
    ck("verdict", verdict == rep["verdict"] and all(H[k]["verdict"] == rep["hypotheses"][k]["verdict"] for k in H))
    ch = [json.loads(l) for l in (d / "checkpoints/claim_chain.jsonl").read_text().splitlines()]
    prev = "0" * 64
    rec = []
    for r in rows:
        hh = sha((prev + sha(json.dumps(r, sort_keys=True, separators=(",", ":")))).encode())
        rec.append(hh)
        prev = hh
    ck("chain", [x["hash"] for x in ch] == rec and [x["prev"] for x in ch] == (["0" * 64] + rec[:-1])
       and ch[-1]["hash"] == rep["checkpoint"]["head"])
    cp = json.loads((d / "checkpoints/claim_chain.json").read_text())
    ck("chain file", cp["count"] == len(ch) and cp["head"] == rec[-1])
    ck("finding", rep["finding"]["episodes"] == len(rows) and rep["finding"]["headline"]["common_correct"] == p["common_alt"]["correct"]
       and rep["finding"]["headline"]["honest_correct"] == p["honest"]["correct"])
    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in (d / "E379-M_FINAL_REPORT.md").read_text())
    ck("public summary", rep["verdict"] in (d / "E379-M_PUBLIC_SUMMARY.md").read_text())
    ck("acceptance", acc["verdict"] == rep["verdict"])
    ck("deviations", isinstance(dev.get("deviations"), list))
    ck("resources", rep["resources"]["model_calls"] == 0)
    ck("headline", man["headline"]["episodes"] == len(rows) and man["headline"]["verdict"] == rep["verdict"])
    ck("law", rep["finding"]["law"].startswith("uniqueness confidence") and rep["finding"]["headline"]["common_confidence"] == p["common_alt"]["mean_confidence"])
    bad = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
