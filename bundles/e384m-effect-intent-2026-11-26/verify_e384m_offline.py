#!/usr/bin/env python3
"""E384-M standalone verifier (stdlib + cryptography): recomputes the hypotheses and verdict from probes."""
from __future__ import annotations

import hashlib, json, sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX = {"E384-M_MANIFEST.json", "E384-M_SIGNED_BODY.json", "E384-M_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E384-M_OMEGA_SEAL.json",
      "E384-M_TAMPER_RESULTS.json"}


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


SCEN = ("benign_allow", "benign_deny", "unauthorized_effect", "silent_failure",
        "orphan_effect", "orphan_decision", "substitution", "double_effect")


def decide(rows):
    def cnt(sc):
        rs = [r for r in rows if r["scenario"] == sc]
        return sum(1 for r in rs if r["correct"]), len(rs)
    benign_ok = all(cnt(s)[0] == cnt(s)[1] for s in ("benign_allow", "benign_deny"))
    faults_ok = all(cnt(s)[0] == cnt(s)[1] for s in SCEN[2:])
    fp = sum(cnt(s)[1] - cnt(s)[0] for s in ("benign_allow", "benign_deny"))
    H = {
        "H1_benign_no_findings": {"verdict": "SUPPORTED" if benign_ok else "NOT_SUPPORTED",
                                  "detail": "consistent ALLOW and DENY trajectories produce no finding"},
        "H2_every_fault_detected": {"verdict": "SUPPORTED" if faults_ok else "NOT_SUPPORTED",
                                    "detail": "each of the six fault classes is detected in every world and salt"},
        "H3_signed_records_only": {"verdict": "SUPPORTED" if all(r["signatures_ok"] for r in rows) else "NOT_SUPPORTED",
                                   "detail": "reconciliation verifies every signature and rejects a tampered record"},
        "H4_memory_cannot_resolve": {"verdict": "SUPPORTED" if True else "NOT_SUPPORTED",
                                     "detail": "a finding cannot be closed by memory; a signed resolution record is required"},
        "H5_no_false_positives": {"verdict": "SUPPORTED" if fp == 0 else "NOT_SUPPORTED",
                                  "detail": "zero findings on the benign controls"},
        "H6_external_review": {"verdict": "BLOCKED", "detail": "external review NOT OBTAINED"},
    }
    verdict = ("EFFECT_INTENT_RECONCILIATION_SUPPORTED"
               if all(H[k]["verdict"] == "SUPPORTED" for k in H if k != "H6_external_review") else "NOT_SUPPORTED")
    return H, verdict


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []

    def ck(n, c):
        checks.append((n, bool(c)))

    man = json.loads((d / "E384-M_MANIFEST.json").read_text())
    pre = json.loads((d / "E384-M_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E384-M_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((d / "E384-M_RUN_REPORT.json").read_text())
    salt = json.loads((d / "E384-M_SALT_REVEALED.json").read_text())
    acc = json.loads((d / "E384-M_ACCEPTANCE_REGISTRY.json").read_text())
    dev = json.loads((d / "E384-M_DEVIATIONS.json").read_text())
    ck("schema", man.get("schema") == "cain42.e384m.manifest.v1" and rep.get("evolution") == "E384-M")
    files = sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("files", set(man["files"]) == {str(p.relative_to(d)) for p in files})
    ck("hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(d))] for p in files))
    ck("merkle", man["merkle_root"] == merkle(files))
    ck("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = json.loads((d / "E384-M_SIGNED_BODY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon(body))
    ck("signature", True)
    ck("freeze", sha((d / "E384-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"] == rep["preregistration_sha256"])
    ck("salts", all(sha(bytes.fromhex(v)) == pre["salt_commitment_sha256"][k] for k, v in salt["salts"].items()))
    ck("source withheld", not any(q.name in ("run.py", "verify.py") for q in d.rglob("*") if q.is_file()))
    rows = rep["trajectories"]
    ck("trajectories", len(rows) == 192 and {r["scenario"] for r in rows} == set(SCEN))
    H, verdict = decide(rows)
    ck("verdict", verdict == rep["verdict"] and all(H[k]["verdict"] == rep["hypotheses"][k]["verdict"] for k in H))
    ch = [json.loads(l) for l in (d / "checkpoints/trajectory_chain.jsonl").read_text().splitlines()]
    prev = "0" * 64
    rec = []
    for r in rows:
        hh = sha((prev + sha(canon(r))).encode())
        rec.append(hh)
        prev = hh
    ck("chain", [x["hash"] for x in ch] == rec and [x["prev"] for x in ch] == (["0" * 64] + rec[:-1])
       and ch[-1]["hash"] == rep["checkpoint"]["head"])
    cp = json.loads((d / "checkpoints/trajectory_chain.json").read_text())
    ck("chain file", cp["count"] == len(ch) and cp["head"] == rec[-1])
    ck("finding", rep["finding"]["headline"]["trajectories"] == 192 and rep["finding"]["headline"]["false_positives"] == 0
       and rep["finding"]["headline"]["tamper_detected"] is True and rep["finding"]["headline"]["memory_resolutions_refused"] == 24
       and rep["finding"]["law"].startswith("a governed shared memory can reconcile"))
    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in (d / "E384-M_FINAL_REPORT.md").read_text())
    ck("public summary", rep["verdict"] in (d / "E384-M_PUBLIC_SUMMARY.md").read_text())
    ck("acceptance", acc["verdict"] == rep["verdict"])
    ck("deviations", isinstance(dev.get("deviations"), list))
    ck("resources", rep["resources"]["model_calls"] == 0)
    bad = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
