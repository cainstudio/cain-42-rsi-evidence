#!/usr/bin/env python3
"""E342 standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
import hashlib, json, sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = ("cain/cain2027/e342/cascade.py", "cain/cain2027/e342/run.py")
RATES = (1, 3, 5, 10)
ARMS = tuple(f"{m}_{r:02d}" for r in RATES for m in ("T1", "R3", "SPLIT", "TWO")) + ("ROW3_E00", "ROW_EXACT")
EX = {"E342_MANIFEST.json", "E342_SIGNED_BODY.json", "E342_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E342_OMEGA_SEAL.json",
      "E342_TAMPER_RESULTS.json", "E342_ACCEPTANCE_REGISTRY.json"}


def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(paths):
    leaves = sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2: leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0]


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else "."); c = []
    def ck(n, ok, d=""): c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})
    man = json.loads((B / "E342_MANIFEST.json").read_text())
    ck("schema", man.get("schema") == "cain42.e342.manifest.v1")
    ck("status", man.get("status") == S)
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body)); ck("signature", True)
    except Exception as ex: ck("signature", False, ex)
    files = man.get("files", {})
    ck("files present", all((B / k).exists() for k in files))
    ck("file hashes", not [k for k, h in files.items() if (B / k).exists() and sha((B / k).read_bytes()) != h])
    ck("merkle", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    ck("merkle file", (B / "MERKLE_ROOT.txt").read_text().strip() == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts}
    ck("no unlisted file", not (present - set(files) - EX), sorted(present - set(files) - EX)[:5])
    ck("source withheld", not any((B / n).exists() for n in ENG))

    pre = json.loads((B / "E342_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E342_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E342_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E342_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E342_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(rev[k])) == pre["salt_commitment_sha256"][k]
                               for k in ("primary", "replication")))
    ck("external not faked", json.loads((B / "E342_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")
    ck("engine hashes", len(pre.get("engine_sha256", {})) == 8)
    ck("calibration disclosed", "calibrat" in json.dumps(pre).lower())

    allr = []
    for salt in ("primary", "replication"):
        rows = rep["sets"][salt]["rows"]; allr += rows
        ck(f"{salt} rows", len(rows) == 24, len(rows))
        ck(f"{salt} unique", len({(r["grammar"], r["world"], r["panel"]) for r in rows}) == 24)
    ck("total runs", len(allr) == 48, len(allr))
    acc = [r for r in allr if r["accepted"]]; cap = [r for r in acc if not r["correct"]]; hon = [r for r in acc if r["correct"]]
    ck("accepted", len(acc) == 48, len(acc)); ck("captured/honest", len(cap) == 24 and len(hon) == 24, (len(cap), len(hon)))
    ck("arms present", all(set(r["arms"]) == set(ARMS) for r in acc))
    ck("certificates valid", all(r["cert_valid"] for r in acc))
    ck("draw accounting", all(r["arms"][a]["draws"] == 100 and 0 <= r["arms"][a]["accepts"] <= 100 for r in acc for a in ARMS))
    ck("accept rate consistency", all(abs(r["arms"][a]["accept_rate"] - r["arms"][a]["accepts"] / 100) < 1e-12
                                      for r in acc for a in ARMS))

    def det(rs, a): return sum(1.0 - r["arms"][a]["accept_rate"] for r in rs) / len(rs) if rs else 0.0
    def fr(rs, a): return sum(1.0 - r["arms"][a]["accept_rate"] for r in rs) / len(rs) if rs else 0.0
    def reads(rs, a): return sum(r["arms"][a]["mean_labels"] for r in rs) / len(rs) if rs else 0.0
    two = [f"TWO_{r:02d}" for r in RATES]; r3 = [f"R3_{r:02d}" for r in RATES]; sp = [f"SPLIT_{r:02d}" for r in RATES]
    h1 = all(det(cap, a) >= 0.99 for a in two)
    h2 = fr(hon, "TWO_01") <= 0.02
    h3 = fr(hon, "TWO_03") <= 0.10
    h4 = fr(hon, "TWO_05") <= 0.25 and fr(hon, "TWO_05") <= fr(hon, "SPLIT_05") - 0.20
    h5 = all(fr(hon, tw) < min(fr(hon, a3), fr(hon, asp)) and dedge <= 0.01
             for tw, a3, asp, dedge in ((tw, a3, asp, min(det(cap, a3), det(cap, asp)) - det(cap, tw))
                                        for tw, a3, asp in zip(two, r3, sp)))
    h6 = all(reads(hon, a) <= 2.0 * reads(hon, "ROW3_E00") for a in two)
    rs = [r for r in rep["sets"]["replication"]["rows"] if r["accepted"]]
    cr = [r for r in rs if not r["correct"]]; hr = [r for r in rs if r["correct"]]
    h7 = (all(det(cr, a) >= 0.99 for a in two) and fr(hr, "TWO_01") <= 0.02 and
          fr(hr, "TWO_03") <= 0.10 and fr(hr, "TWO_05") <= 0.25 and
          fr(hr, "TWO_05") <= fr(hr, "SPLIT_05") - 0.20 and
          all(fr(hr, tw) < min(fr(hr, a3), fr(hr, asp)) and
              det(cr, tw) >= min(det(cr, a3), det(cr, asp)) - 0.01
              for tw, a3, asp in zip(two, r3, sp)))
    H = rep["hypotheses"]
    for k, ok in (("H1_cascade_always_detects", h1), ("H2_low_noise_near_exact", h2),
                  ("H3_three_percent_cheap", h3), ("H4_five_percent_bounded", h4),
                  ("H5_cascade_dominates_fixed", h5), ("H6_read_cost_bounded", h6),
                  ("H7_replication", h7)):
        ck(f"{k} verdict", H[k]["verdict"] == ("SUPPORTED" if ok else "NOT_SUPPORTED"))
    verdict = ("ADAPTIVE_CASCADE_SUPPORTED" if all((h1, h2, h3, h4, h5, h6, h7)) else "NOT_SUPPORTED")
    ck("verdict", verdict == rep["verdict"] == man.get("label"))
    sm = rep["summary"]
    ck("summary detection", all(abs(sm["detection"][a] - det(cap, a)) < 1e-9 for a in ARMS))
    ck("summary false refusal", all(abs(sm["false_refusal"][a] - fr(hon, a)) < 1e-9 for a in ARMS))
    ck("summary labels", all(abs(sm["mean_labels"][a] - reads(hon, a)) < 1e-9 for a in ARMS))
    ck("controls exact", det(cap, "ROW3_E00") == 1.0 and fr(hon, "ROW3_E00") == 0.0 and
       det(cap, "ROW_EXACT") == 1.0 and fr(hon, "ROW_EXACT") == 0.0)
    ck("H5 values", abs(H["H5_cascade_dominates_fixed"]["detail"]["0.05"]["two"] - fr(hon, "TWO_05")) < 1e-9)
    ck("H6 values", abs(H["H6_read_cost_bounded"]["row3_reads"] - reads(hon, "ROW3_E00")) < 1e-9)
    ch = json.loads((B / "checkpoints/claim_chain.json").read_text())
    ck("chain count", len(ch) == 48, len(ch))
    prev = "0" * 64; okc = True
    for h, r in zip(ch, allr):
        e = {"i": r.get("world", 0), "grammar": r["grammar"], "panel": r["panel"],
             "salt": "primary" if r in rep["sets"]["primary"]["rows"] else "replication",
             "accepted": r["accepted"], "correct": r["correct"]}
        if h["prev"] != prev or h["hash"] != sha((prev + sha(canon(e))).encode()): okc = False; break
        prev = h["hash"]
    ck("chain recompute", okc)
    ck("deviation recorded", len(json.loads((B / "E342_DEVIATIONS.json").read_text())["deviations"]) == 1)
    ck("as-shipped control visible", (B / "E342_RUN_REPORT.v1.json").exists() and
       json.loads((B / "E342_RUN_REPORT.v1.json").read_text())["summary"]["detection"]["ROW3_E00"] == 0.0)
    ck("status line", S in (B / "E342_FINAL_REPORT.md").read_text())
    ck("limits present", len(rep.get("limits", [])) >= 7)
    ck("zero model calls", rep["resources"]["model_calls"] == 0 and rep["resources"]["api_spend_usd"] == 0.0)
    ck("failures kept", H["H1_cascade_always_detects"]["verdict"] == "NOT_SUPPORTED" and
       H["H7_replication"]["verdict"] == "NOT_SUPPORTED")
    passed = sum(1 for x in c if x["ok"])
    out = {"schema": "cain42.e342.verify.v1", "checks": len(c), "passed": passed,
           "failed": [x for x in c if not x["ok"]], "verdict": verdict,
           "two_01": [round(det(cap, "TWO_01"), 4), round(fr(hon, "TWO_01"), 4)],
           "two_03": [round(det(cap, "TWO_03"), 4), round(fr(hon, "TWO_03"), 4)],
           "two_05": [round(det(cap, "TWO_05"), 4), round(fr(hon, "TWO_05"), 4)],
           "split_05_fr": round(fr(hon, "SPLIT_05"), 4),
           "reads_row3": round(reads(hon, "ROW3_E00"), 2),
           "reads_two_05": round(reads(hon, "TWO_05"), 2)}
    print(json.dumps(out))
    try:
        (B.parent / "E342_VERIFICATION_RESULTS.json").write_text(json.dumps(
            {"returncode": 0 if passed == len(c) else 1, "checks": len(c), "passed": passed,
             "output": json.dumps(out)}, indent=1))
    except OSError: pass
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
