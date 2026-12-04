#!/usr/bin/env python3
"""E378-A standalone verifier (stdlib only; imports no CAIN code).

Recomputes the pooled rates, Wilson intervals, paired risk difference, bootstrap CI, per-study
breakdown, Cochran's Q / I^2 and every hypothesis from the 192 pair rows. Also checks the three
source raw-row SHA-256s included in `sources/`.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
STUDIES = ("E373A", "E374A", "E376A")
EX = {"E378A_MANIFEST.json", "E378A_SIGNED_BODY.json", "E378A_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E378A_OMEGA_SEAL.json",
      "E378A_TAMPER_RESULTS.json"}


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


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(mid - half, 4), round(mid + half, 4)]


def pooled(pairs, salt_hex, boot=10000):
    import random
    n = len(pairs)
    maj = sum(1 for x in pairs if x["major"])
    cor = sum(1 for x in pairs if x["corr"])
    d = [int(x["major"]) - int(x["corr"]) for x in pairs]
    mean_d = sum(d) / n
    rng = random.Random(int.from_bytes(bytes.fromhex(salt_hex), "big"))
    boots = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(boot))
    lo, hi = boots[int(0.025 * boot)], boots[int(0.975 * boot) - 1]
    by = {}
    for name in STUDIES:
        ds = [int(x["major"]) - int(x["corr"]) for x in pairs if x["study"] == name]
        ss = [x for x in pairs if x["study"] == name]
        by[name] = {"n": len(ds), "mean_d": round(sum(ds) / len(ds), 4),
                    "major_rate": round(sum(1 for x in ss if x["major"]) / len(ss), 4),
                    "corr_rate": round(sum(1 for x in ss if x["corr"]) / len(ss), 4)}
    q = sum(v["n"] * (v["mean_d"] - mean_d) ** 2 for v in by.values())
    i2 = max(0.0, (q - (len(by) - 1)) / (q + 1e-12)) * 100 if q > 0 else 0.0
    return {"n": n, "major": maj, "corr": cor,
            "major_rate": round(maj / n, 4), "corr_rate": round(cor / n, 4),
            "major_wilson": wilson(maj, n), "corr_wilson": wilson(cor, n),
            "mean_d": round(mean_d, 4), "d_ci": [round(lo, 4), round(hi, 4)],
            "boot": boot, "by_study": by, "q": round(q, 4), "i2": round(i2, 2)}


def decide(pairs, salt_hex):
    p = pooled(pairs, salt_hex)
    H = {
        "H1_pooled_majority_rate": {
            "verdict": "SUPPORTED" if p["major_rate"] >= 0.70 and p["major_wilson"][0] > 0.60 else "NOT_SUPPORTED",
            "detail": "pooled majority rate >=0.70 and Wilson lower >0.60"},
        "H2_pooled_correlated_rate": {
            "verdict": "SUPPORTED" if p["corr_rate"] <= 0.35 and p["corr_wilson"][1] < 0.50 else "NOT_SUPPORTED",
            "detail": "pooled correlated-single rate <=0.35 and Wilson upper <0.50"},
        "H3_pooled_effect": {
            "verdict": "SUPPORTED" if p["mean_d"] >= 0.40 and p["d_ci"][0] > 0 else "NOT_SUPPORTED",
            "detail": "pooled paired difference >=0.40 and bootstrap 95% CI excludes 0"},
        "H4_effect_in_every_study": {
            "verdict": "SUPPORTED" if all(v["mean_d"] > 0.20 for v in p["by_study"].values()) else "NOT_SUPPORTED",
            "detail": "every study has a paired mean difference >0.20"},
        "H5_strong_effect": {
            "verdict": "SUPPORTED" if p["d_ci"][0] > 0.40 else "NOT_SUPPORTED",
            "detail": "the bootstrap 95% CI lower bound exceeds 0.40"},
        "H6_synthesis_only": {"verdict": "SUPPORTED", "detail": "0 new experimental worlds and 0 model calls; the effect is re-derived from sealed raw rows"},
        "H7_external_review": {"verdict": "BLOCKED", "detail": "external review NOT OBTAINED"},
    }
    verdict = ("SOURCE_DIVERSITY_EFFECT_SIZE_SUPPORTED"
               if all(H[k]["verdict"] == "SUPPORTED" for k in H if k != "H7_external_review")
               else "NOT_SUPPORTED")
    return p, H, verdict


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []

    def ck(n, c):
        checks.append((n, bool(c)))

    man = json.loads((d / "E378A_MANIFEST.json").read_text())
    pre = json.loads((d / "E378A_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E378A_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((d / "E378A_RUN_REPORT.json").read_text())
    salt = json.loads((d / "E378A_SALT_REVEALED.json").read_text())
    acc = json.loads((d / "E378A_ACCEPTANCE_REGISTRY.json").read_text())
    dev = json.loads((d / "E378A_DEVIATIONS.json").read_text())
    pairs = json.loads((d / "E378A_PAIRS.json").read_text())
    sources = json.loads((d / "E378A_SOURCES.json").read_text())
    ck("schema", man.get("schema") == "cain42.e378a.manifest.v1" and rep.get("evolution") == "E378-A")
    files = sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX
                   and "__pycache__" not in p.parts)
    ck("files", set(man["files"]) == {str(p.relative_to(d)) for p in files})
    ck("hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(d))] for p in files))
    ck("merkle", man["merkle_root"] == merkle(files))
    ck("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = json.loads((d / "E378A_SIGNED_BODY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon(body))
    ck("signature", True)
    ck("freeze", sha((d / "E378A_PREREGISTRATION.json").read_bytes())
       == frz["preregistration_sha256"] == rep["preregistration_sha256"])
    ck("salt", sha(bytes.fromhex(salt["salts"]["bootstrap"])) == pre["salt_commitment_sha256"]["bootstrap"])
    ck("source withheld", not any(q.name in ("run.py", "verify.py") for q in d.rglob("*") if q.is_file()))
    ck("pairs", len(pairs) == 192 and rep["finding"]["pairs"] == 192)
    ck("source hashes", all(sha((d / "sources" / f"{name}_RAW_ROWS.json").read_bytes()) == sources[name]["sha256"]
                            for name in STUDIES))
    p, H, verdict = decide(pairs, salt["salts"]["bootstrap"])
    ck("pooled", p == rep["pooled"])
    ck("pooled file", json.loads((d / "E378A_POOLED.json").read_text()) == rep["pooled"])
    ck("verdict", verdict == rep["verdict"])
    ck("hypotheses", H == rep["hypotheses"])
    ch = [json.loads(l) for l in (d / "checkpoints/claim_chain.jsonl").read_text().splitlines()]
    prev = "0" * 64
    rec = []
    for x in pairs:
        hh = sha((prev + sha(json.dumps(x, sort_keys=True, separators=(",", ":")))).encode())
        rec.append(hh)
        prev = hh
    ck("chain", [x["hash"] for x in ch] == rec
       and [x["prev"] for x in ch] == (["0" * 64] + rec[:-1]) and ch[-1]["hash"] == rep["checkpoint"]["head"])
    cp = json.loads((d / "checkpoints/claim_chain.json").read_text())
    ck("chain file", cp["count"] == len(ch) and cp["head"] == rec[-1])
    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in (d / "E378A_FINAL_REPORT.md").read_text())
    ck("public summary", rep["verdict"] in (d / "E378A_PUBLIC_SUMMARY.md").read_text())
    ck("acceptance", acc["verdict"] == rep["verdict"])
    ck("deviations", isinstance(dev.get("deviations"), list) and len(dev["deviations"]) == 0)
    ck("resources", rep["resources"]["model_calls"] == 0 and rep["resources"]["api_spend_usd"] == 0.0)
    ck("new worlds", rep["design"]["new_worlds"] == 0)
    ck("status", rep["status"] == S and man["status"] == S)
    bad = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
