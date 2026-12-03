#!/usr/bin/env python3
"""E242 standalone verifier (imports no CAIN code).

Re-checks the signed record, budget ledger, selector commitments, sealed
witnesses, McNemar contrasts and the verdict. Selector code is withheld; the
published macro libraries and witnesses are re-applied locally.

Usage: python3 -I verify_e242_offline.py <bundle-dir>
"""
import hashlib, json, math, sys
from pathlib import Path

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENGINE = {"sandbox.py", "selector.py", "model.py", "run.py", "prereg.py", "engine.py"}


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


def _rot(s, k):
    out = []
    for ch in s:
        if "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + k) % 26 + 97))
        elif "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + k) % 26 + 65))
        else:
            out.append(ch)
    return "".join(out)


PRIMS = {"upper": str.upper, "lower": str.lower, "rev": lambda s: s[::-1], "sort": lambda s: "".join(sorted(s)),
         "dedup": lambda s: "".join(dict.fromkeys(s)), "swap": str.swapcase, "take2": lambda s: s[:2],
         "drop2": lambda s: s[2:], "rep2": lambda s: s + s, "rot1": lambda s: _rot(s, 1),
         "rot2": lambda s: _rot(s, 2), "rot3": lambda s: _rot(s, 3)}


def apply_seq(seq, s):
    for op in seq:
        s = PRIMS[op](s)
    return s


def mc(child, parent):
    A, B = set(child), set(parent)
    b, c = len(A - B), len(B - A); n = b + c
    p = sum(math.comb(n, k) for k in range(b, n + 1)) / (2 ** n) if n else 1.0
    return {"child_only": b, "parent_only": c, "n": n, "p_one_sided": p}


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []

    def ck(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": str(detail)[:300]})

    man = json.loads((B / "E242_MANIFEST.json").read_text())
    ck("status", man.get("status") == STATUS)
    ck("label set", man.get("label") in ("OOD_SELECTOR_SUPPORTED", "NOT_SUPPORTED"))
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]), canon(body))
        ck("manifest signature", True)
    except Exception as ex:
        ck("manifest signature", False, ex)
    files = man.get("files", {})
    ck("files exist", all((B / k).exists() for k in files))
    bad = [k for k, h in files.items() if (B / k).exists() and sha((B / k).read_bytes()) != h]
    ck("file hashes", not bad, bad[:3])
    ck("merkle root", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts}
    extra = {"E242_MANIFEST.json", "E242_SIGNED_BODY.json", "E242_VERIFICATION_RESULTS.json", "MANIFEST.json",
             "MERKLE_ROOT.txt", "PUBLICATION.json", "E242_OMEGA_SEAL.json", "E242_TAMPER_RESULTS.json"}
    ck("no unlisted files", not (present - set(files) - extra), sorted(present - set(files) - extra)[:5])
    ck("selector code withheld", not any((B / n).exists() for n in ENGINE))
    ck("no secrets", not any(x.endswith((".pem", ".key", ".env", ".db", ".sqlite")) for x in present))

    pre = json.loads((B / "E242_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E242_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E242_RUN_REPORT.json").read_text())
    com = json.loads((B / "E242_MODEL_OUTPUTS_COMMITMENT.json").read_text())
    sel = json.loads((B / "E242_SELECTOR_COMMITMENTS.json").read_text())
    salts = json.loads((B / "E242_SALTS_REVEALED.json").read_text())["salts"]
    ck("prereg hash", sha((B / "E242_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    ck("freeze precedes run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", {k: sha(bytes.fromhex(v)) for k, v in salts.items()} == pre["salt_commitments_sha256"])
    ck("salt master", sha(json.dumps({k: sha(bytes.fromhex(v)) for k, v in salts.items()}, sort_keys=True).encode()) == pre["salt_master_commitment_sha256"])
    ck("selector commitments hash", com["selector_commitments_sha256"] == sha((B / "E242_SELECTOR_COMMITMENTS.json").read_bytes()) == rep["selector_commitments_sha256"])
    ck("commitment before sealed", com["generated_at"] <= rep["generated_at"] and rep["sealed_after_model_commit"] is True)
    ck("24 selector commitments", len(sel["selectors"]) == 24 and rep["proposals"]["requested"] == 24)

    spent = calls = 0
    for line in (B / "E242_API_LEDGER.jsonl").read_text().splitlines():
        x = json.loads(line)
        if x["event"] == "settle":
            spent += x["usd"]; calls += 1
    ck("ledger within cap", spent <= rep["model"]["budget_usd"], f"{spent} <= {rep['model']['budget_usd']}")
    ck("ledger calls match", calls == rep["model"]["calls"], f"{calls} vs {rep['model']['calls']}")
    ck("ledger spend match", abs(round(spent, 6) - rep["model"]["spent_usd"]) < 1e-9)
    ck("budget disclosed", rep["model"]["budget_usd"] == 5.40)

    arms = rep["sealed"]; wit = 0
    for key, arm in arms.items():
        for fam, v in arm["families"].items():
            s = v
            good = True
            for w in s["witnesses"]:
                seq = w["seq"]
                if not seq or any(op not in PRIMS for op in seq) or len(seq) > 32:
                    good = False; break
                if any(apply_seq(seq, x) != y for x, y in zip(w["inputs"], w["outputs"])):
                    good = False; break
                if any(apply_seq(seq, x) != y for x, y in zip(w["probe_inputs"], w["probe_outputs"])):
                    good = False; break
                wit += 1
            ck(f"{key}/{fam} witnesses", good and s["solved_count"] == len(s["witnesses"]) == len(s["solved_uids"]),
               f"{len(s['witnesses'])}/{s['solved_count']}")
        pooled = sum(v["solved_count"] for v in arm["families"].values())
        ck(f"{key} pooled", pooled == arm["pooled_solved"], f"{pooled} vs {arm['pooled_solved']}")
    ck("witnesses re-applied", wit > 0, wit)

    primary = rep["primary_arm"]
    for h, other in (("H1_ood_gt_reference", "reference"), ("H2_ood_gt_primitives", "primitives_d4"), ("H3_ood_gt_compute_max", "primitives_d6_60k")):
        c = mc(arms[primary]["solved_keys"], arms[other]["solved_keys"])
        ck(f"{h} recomputed", c == rep["hypotheses"][h]["contrast"], c)
        exp = "SUPPORTED" if (c["child_only"] > c["parent_only"] and c["p_one_sided"] < 0.05) else "NOT_SUPPORTED"
        ck(f"{h} verdict", rep["hypotheses"][h]["verdict"] == exp, exp)
    if "e241_selector" in arms and rep["hypotheses"]["H5_ood_gt_e241"]["verdict"] != "NOT_TESTABLE":
        c = mc(arms[primary]["solved_keys"], arms["e241_selector"]["solved_keys"])
        ck("H5 recomputed", c == rep["hypotheses"]["H5_ood_gt_e241"]["contrast"], c)
    valid = sum(1 for s in sel["selectors"] if s.get("screen", {}).get("ok"))
    ck("H4 validity", rep["hypotheses"]["H4_selector_validity"]["valid"] == valid and valid >= 24 * 0.9, f"{valid}/24")
    primary_ok = all(rep["hypotheses"][k]["verdict"] == "SUPPORTED" for k in ("H1_ood_gt_reference", "H2_ood_gt_primitives", "H3_ood_gt_compute_max", "H4_selector_validity"))
    verdict = "OOD_SELECTOR_SUPPORTED" if primary_ok else "NOT_SUPPORTED"
    ck("verdict recomputed", verdict == rep["verdict"] == man["label"], f"{verdict} vs {rep['verdict']}")

    passed = sum(1 for c in checks if c["ok"])
    print(json.dumps({"schema": "cain42.e242.verify.v1", "checks": len(checks), "passed": passed,
                      "failed": [c for c in checks if not c["ok"]], "witnesses_reapplied": wit,
                      "verdict": verdict, "spend_usd": spent}, ensure_ascii=False))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
