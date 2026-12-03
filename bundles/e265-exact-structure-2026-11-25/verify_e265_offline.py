#!/usr/bin/env python3
"""E265 offline verifier.

Recomputes every headline number from the per-world rows in the signed bundle:
exact counts, mean accuracy, McNemar p-values, the verdict rule, the E264
forensic count, the checkpoint chain and the manifest signature.  Imports no
CAIN code.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = {"world.py", "rules.py", "run.py", "prereg.py"}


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


def binom_sf(b, n):
    if n == 0:
        return 1.0
    return sum(math.comb(n, k) for k in range(b, n + 1)) / (2 ** n)


def mcnemar(a, b):
    bb = sum(1 for x, y in zip(a, b) if x and not y)
    cc = sum(1 for x, y in zip(a, b) if y and not x)
    return {"a_only": bb, "b_only": cc, "n_discordant": bb + cc,
            "p_one_sided": binom_sf(bb, bb + cc) if bb + cc else 1.0}


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(n, ok, d=""):
        c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})

    man = json.loads((B / "E265_MANIFEST.json").read_text())
    ck("status", man.get("status") == S)
    ck("label", man.get("label") in ("EXACT_STRUCTURE_RECOVERY_SUPPORTED", "NOT_SUPPORTED"))
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("signature", True)
    except Exception as ex:
        ck("signature", False, ex)
    files = man.get("files", {})
    ck("files", all((B / k).exists() for k in files))
    ck("hashes", not [k for k, h in files.items()
                      if (B / k).exists() and sha((B / k).read_bytes()) != h])
    ck("merkle", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts}
    extra = {"E265_MANIFEST.json", "E265_SIGNED_BODY.json", "E265_VERIFICATION_RESULTS.json",
             "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E265_OMEGA_SEAL.json",
             "E265_TAMPER_RESULTS.json"}
    ck("no unlisted", not (present - set(files) - extra), sorted(present - set(files) - extra)[:5])
    ck("code withheld", not any((B / n).exists() for n in ENG))

    pre = json.loads((B / "E265_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E265_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E265_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E265_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E265_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments",
       all(sha(bytes.fromhex(rev["salts"][k])) == pre["salt_commitment_sha256"][k] for k in rev["salts"]))
    ck("external not faked",
       json.loads((B / "E265_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")

    rec = rep["checkpoint"]
    d = B / "checkpoints" / "gen0"
    ck("checkpoint chain",
       d.exists() and sha((d / "candidates.json").read_bytes()) == rec["candidates_sha256"]
       and sha((d / "scores.json").read_bytes()) == rec["scores_sha256"])
    chain = json.loads((d / "chain.json").read_text())
    cbody = {k: v for k, v in chain.items() if k != "hash"}
    ck("checkpoint hash", sha(json.dumps(cbody, sort_keys=True).encode()) == chain["hash"])
    ck("resume", rep["hypotheses"]["H7_checkpoint_resume"].get("resume") is True)

    # Recompute every arm from the raw rows.
    sets = rep["sets"]
    for name, st in sets.items():
        rows = st["rows"]
        cfg = st["config"]
        ck(f"{name} n", len(rows) == cfg["worlds"], f'{len(rows)} vs {cfg["worlds"]}')
        for arm, sm in st["summary"].items():
            ex = sum(r["exact"][arm] for r in rows)
            acc = sum(r["accuracy"][arm] for r in rows) / len(rows)
            ck(f"{name} {arm} exact", ex == sm["exact"], f"{ex} vs {sm['exact']}")
            ck(f"{name} {arm} mean", abs(acc - sm["mean_accuracy"]) < 1e-12)

    p = sets["primary_primary"]
    s = sets["primary_secondary"]
    rp = sets["replication_primary"]
    rs = sets["replication_secondary"]
    ec = [r["exact"]["exact_cover"] for r in p["rows"]]
    ag = [r["exact"]["accuracy_greedy"] for r in p["rows"]]
    cg = [r["exact"]["consistent_greedy"] for r in p["rows"]]
    mc = mcnemar(ec, ag)
    mcc = mcnemar(cg, ag)
    H = rep["hypotheses"]
    ck("H2 mcnemar", H["H2_beats_accuracy_greedy"]["mcnemar"] == mc, mc)
    ck("H5 mcnemar", H["H5_consistency_mechanism"]["mcnemar_consistent_vs_accuracy"] == mcc, mcc)

    h1 = p["summary"]["exact_cover"]["exact"] >= 44
    h2 = (mc["a_only"] > mc["b_only"] and mc["p_one_sided"] < 0.05
          and H["H2_beats_accuracy_greedy"]["accuracy_diff"]["mean"] > 0
          and H["H2_beats_accuracy_greedy"]["accuracy_diff"]["ci95"][0] > 0)
    h3 = s["summary"]["exact_cover"]["exact"] >= 40
    h4 = rp["summary"]["exact_cover"]["exact"] >= 44 and rs["summary"]["exact_cover"]["exact"] >= 40
    h5 = mcc["a_only"] > mcc["b_only"] and mcc["p_one_sided"] < 0.05
    fx = rep["forensic_e264"]
    ck("forensic rows", len(fx["rows"]) == 24)
    ck("forensic count", fx["collapsed_terms"] == sum(r["collapsed_terms"] for r in fx["rows"]))
    h6 = fx["collapsed_terms"] > 0
    h7 = rep["hypotheses"]["H7_checkpoint_resume"].get("resume") is True
    exp = {"H1_primary_exact": h1, "H2_beats_accuracy_greedy": h2, "H3_secondary_exact": h3,
           "H4_replication": h4, "H5_consistency_mechanism": h5, "H6_e264_forensic": h6,
           "H7_checkpoint_resume": h7}
    for k, ok in exp.items():
        want = "SUPPORTED" if ok else "NOT_SUPPORTED"
        ck(f"{k} verdict", H[k]["verdict"] == want, f'{H[k]["verdict"]} vs {want}')
    verdict = "EXACT_STRUCTURE_RECOVERY_SUPPORTED" if all(exp.values()) else "NOT_SUPPORTED"
    ck("verdict", verdict == rep["verdict"] == man["label"], f'{verdict} vs {rep["verdict"]}')

    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e265.verify.v1", "checks": len(c), "passed": passed,
                      "failed": [x for x in c if not x["ok"]], "verdict": verdict},
                     ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
