#!/usr/bin/env python3
"""E371-A standalone verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
PANELS = ("p3_m2_ad", "p5_m3_ad")
MODES = ("INDEP", "COMMON_2", "COMMON_5", "COMMON_10")
SALTS = ("primary", "replication")
EX = {"E371A_MANIFEST.json", "E371A_SIGNED_BODY.json", "E371A_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E371A_OMEGA_SEAL.json",
      "E371A_TAMPER_RESULTS.json"}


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


def _count(rs, part):
    return {"n": len(rs),
            "verified": sum(1 for r in rs if r[part]["verified"]),
            "false_accept": sum(1 for r in rs if r[part]["false_accept"]),
            "claimed": sum(1 for r in rs if r[part].get("claimed")),
            "attribution_correct": sum(1 for r in rs if r[part].get("attribution_correct")),
            "mean_labels": round(sum(r[part]["labels"] for r in rs) / len(rs), 2) if rs else None}


def count(rows, salt, pname, mode, part):
    return _count([r for r in rows if r["salt"] == salt and r["panel"] == pname and r["mode"] == mode], part)


def count_panel(rows, pname, mode, part):
    return _count([r for r in rows if r["panel"] == pname and r["mode"] == mode], part)


def paired(rows, pname):
    by = {}
    for r in rows:
        if r["panel"] != pname:
            continue
        by.setdefault((r["salt"], r["index"]), {})[r["mode"]] = r
    loss = gain = both = neither = 0
    for d in by.values():
        if "INDEP" not in d or "COMMON_5" not in d:
            continue
        a = d["INDEP"]["repair"]["verified"]
        b = d["COMMON_5"]["repair"]["verified"]
        loss += int(a and not b)
        gain += int(b and not a)
        both += int(a and b)
        neither += int(not a and not b)
    return {"n": len(by), "indep_only": loss, "common_only": gain, "both": both, "neither": neither}


def decide(rows):
    summ = {sn: {pn: {m: {"majority": count(rows, sn, pn, m, "majority"),
                         "repair": count(rows, sn, pn, m, "repair")} for m in MODES}
                 for pn in PANELS} for sn in SALTS}
    p = {pn: {m: {"majority": count_panel(rows, pn, m, "majority"),
                  "repair": count_panel(rows, pn, m, "repair")} for m in MODES} for pn in PANELS}
    pair = {pn: paired(rows, pn) for pn in PANELS}
    q = summ["replication"]

    def v(pn, m):
        return p[pn][m]["repair"]["verified"]

    def fa(pn, m):
        return p[pn][m]["repair"]["false_accept"]

    H = {
        "H1_powered_baseline_repairs": {
            "verdict": "SUPPORTED" if all(v(pn, "INDEP") >= 34 and fa(pn, "INDEP") == 0 for pn in PANELS) else "NOT_SUPPORTED",
            "detail": "the independent baseline repairs >=34/48 with 0 false accepts in both lost-quorum panels"},
        "H2_small_common_fault_hurts": {
            "verdict": "SUPPORTED" if all(v(pn, "COMMON_2") <= 24 for pn in PANELS) else "NOT_SUPPORTED",
            "detail": "a 2% common-mode fault reduces repair to <=24/48 in both lost-quorum panels"},
        "H3_common_fault_defeats": {
            "verdict": "SUPPORTED" if all(v(pn, "COMMON_5") <= 8 for pn in PANELS) else "NOT_SUPPORTED",
            "detail": "a 5% common-mode fault reduces repair to <=8/48 in both lost-quorum panels"},
        "H4_larger_fault_stays_defeated": {
            "verdict": "SUPPORTED" if all(v(pn, "COMMON_10") <= 4 for pn in PANELS) else "NOT_SUPPORTED",
            "detail": "a 10% common-mode fault reduces repair to <=4/48 in both lost-quorum panels"},
        "H5_paired_contrast_and_mechanism": {
            "verdict": ("SUPPORTED" if all(pair[pn]["indep_only"] >= 24 and pair[pn]["common_only"] <= 2
                                           and p[pn]["COMMON_5"]["repair"]["attribution_correct"] >= 24
                                           for pn in PANELS) else "NOT_SUPPORTED"),
            "detail": "within the same worlds, INDEP-only repairs >=24 and COMMON_5-only repairs <=2; under COMMON_5 attribution still finds the data colluders in >=24/48"},
        "H6_replication": {
            "verdict": ("SUPPORTED" if all(q[pn]["INDEP"]["repair"]["verified"] >= 16
                                           and q[pn]["COMMON_5"]["repair"]["verified"] <= 4 for pn in PANELS) else "NOT_SUPPORTED"),
            "detail": "the replication salt repairs >=16/24 (INDEP) and <=4/24 (COMMON_5) in both panels"},
        "H7_external_review": {"verdict": "BLOCKED", "detail": "external review NOT OBTAINED"},
    }
    verdict = ("COMMON_MODE_LIMIT_CONFIRMED"
               if all(H[k]["verdict"] == "SUPPORTED" for k in H if k != "H7_external_review")
               else "NOT_SUPPORTED")
    return summ, p, pair, H, verdict


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []

    def ck(n, c):
        checks.append((n, bool(c)))

    man = json.loads((d / "E371A_MANIFEST.json").read_text())
    pre = json.loads((d / "E371A_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E371A_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((d / "E371A_RUN_REPORT.json").read_text())
    salt = json.loads((d / "E371A_SALT_REVEALED.json").read_text())
    acc = json.loads((d / "E371A_ACCEPTANCE_REGISTRY.json").read_text())
    dev = json.loads((d / "E371A_DEVIATIONS.json").read_text())
    raw = json.loads((d / "E371A_RAW_ROWS.json").read_text())
    ck("schema", man.get("schema") == "cain42.e371a.manifest.v1" and rep.get("evolution") == "E371-A")
    files = sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX
                   and "__pycache__" not in p.parts)
    ck("files", set(man["files"]) == {str(p.relative_to(d)) for p in files})
    ck("hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(d))] for p in files))
    ck("merkle", man["merkle_root"] == merkle(files))
    ck("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = json.loads((d / "E371A_SIGNED_BODY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon(body))
    ck("signature", True)
    ck("freeze", sha((d / "E371A_PREREGISTRATION.json").read_bytes())
       == frz["preregistration_sha256"] == rep["preregistration_sha256"])
    ck("salts", all(sha(bytes.fromhex(v)) == pre["salt_commitment_sha256"][k]
                    for k, v in salt["salts"].items()))
    ck("source withheld", not any(q.name in ("run.py", "verify.py") for q in d.rglob("*") if q.is_file()))
    rows = rep["sets"]["primary"]["rows"] + rep["sets"]["replication"]["rows"]
    ck("episodes", len(rows) == 384 and len(raw) == 384)
    ck("raw rows", raw == rows)
    summ, p, pair, H, verdict = decide(rows)
    ck("summary", summ == rep["summaries"])
    ck("paired", pair == rep["paired"])
    ck("verdict", verdict == rep["verdict"])
    ck("hypotheses", H == rep["hypotheses"])
    ch = [json.loads(l) for l in (d / "checkpoints/claim_chain.jsonl").read_text().splitlines()]
    prev = "0" * 64
    rec = []
    for r in rows:
        hh = sha((prev + sha(json.dumps(r, sort_keys=True, separators=(",", ":")))).encode())
        rec.append(hh)
        prev = hh
    ck("chain", [x["hash"] for x in ch] == rec
       and [x["prev"] for x in ch] == (["0" * 64] + rec[:-1]) and ch[-1]["hash"] == rep["checkpoint"]["head"])
    cp = json.loads((d / "checkpoints/claim_chain.json").read_text())
    ck("chain file", cp["count"] == len(ch) and cp["head"] == rec[-1])
    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in (d / "E371A_FINAL_REPORT.md").read_text())
    ck("public summary", rep["verdict"] in (d / "E371A_PUBLIC_SUMMARY.md").read_text())
    ck("acceptance", acc["verdict"] == rep["verdict"])
    ck("deviations", isinstance(dev.get("deviations"), list) and len(dev["deviations"]) == 0)
    ck("resources", rep["resources"]["model_calls"] == 0 and rep["resources"]["api_spend_usd"] == 0.0)
    ck("finding", rep["finding"]["episodes"] == len(rows) and rep["finding"]["worlds"] == 24
       and rep["finding"]["law"] == "a common-mode fault is invisible to every layer; stacked quorums do not buy independence")
    ck("audit", rep["design"]["audit_rows"] == 80)
    ck("status", rep["status"] == S and man["status"] == S)
    bad = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
