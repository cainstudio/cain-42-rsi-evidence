#!/usr/bin/env python3
"""E246 standalone verifier (no CAIN imports): recomputes per-world means, bootstrap deltas and verdict."""
import hashlib, json, random, sys
from pathlib import Path
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENGINE = {"scm.py", "run.py", "prereg.py"}
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(paths):
    leaves = sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2: leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0]
def boot(diffs, n=2000, seed=246):
    r = random.Random(seed); m = []
    for _ in range(n): m.append(sum(diffs[r.randrange(len(diffs))] for _ in range(len(diffs))) / len(diffs))
    m.sort(); mean = sum(diffs) / len(diffs)
    return {"mean_diff": mean, "ci95": [m[int(0.025 * n)], m[int(0.975 * n) - 1]],
            "p_one_sided": (sum(1 for x in m if x >= 0) + 1) / (n + 1)}
def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else "."); checks = []
    def ck(n, ok, d=""): checks.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})
    man = json.loads((B / "E246_MANIFEST.json").read_text()); ck("status", man.get("status") == STATUS)
    ck("label", man.get("label") in ("RSI_POLICY_SUPPORTED", "NOT_SUPPORTED"))
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]), canon(body)); ck("signature", True)
    except Exception as ex: ck("signature", False, ex)
    files = man.get("files", {}); ck("files", all((B / k).exists() for k in files))
    ck("hashes", not [k for k, h in files.items() if (B / k).exists() and sha((B / k).read_bytes()) != h])
    ck("merkle", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts}
    extra = {"E246_MANIFEST.json", "E246_SIGNED_BODY.json", "E246_VERIFICATION_RESULTS.json", "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E246_OMEGA_SEAL.json", "E246_TAMPER_RESULTS.json"}
    ck("no unlisted", not (present - set(files) - extra), sorted(present - set(files) - extra)[:5])
    ck("code withheld", not any((B / n).exists() for n in ENGINE))
    pre = json.loads((B / "E246_PREREGISTRATION.json").read_text()); frz = json.loads((B / "E246_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E246_RUN_REPORT.json").read_text()); salt = json.loads((B / "E246_SALT_REVEALED.json").read_text())["salt"]
    ck("prereg hash", sha((B / "E246_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"]); ck("salt", sha(bytes.fromhex(salt)) == pre["salt_commitment_sha256"])
    arms = rep["arms"]; ck("9 arms", len(arms) == 9)
    for k, a in arms.items():
        pw = a["sealed_per_world"]; ck(f"{k} count", len(pw) == 16)
        ck(f"{k} mean", abs(sum(pw) / len(pw) - a["sealed_mean"]) < 1e-12, f"{sum(pw)/len(pw)} vs {a['sealed_mean']}")
    g3 = arms["G3"]["sealed_per_world"]; H = {}
    for name, other in (("H1_gt_predecessor", "G0"), ("H2_gt_compute_matched", "compute192"), ("H3_gt_greedy", "greedy"), ("H4_gt_random", "random"), ("H5_gt_marginal", "marginal")):
        b = boot([x - y for x, y in zip(g3, arms[other]["sealed_per_world"])]); exp = "SUPPORTED" if (b["mean_diff"] < 0 and b["ci95"][1] < 0) else "NOT_SUPPORTED"
        H[name] = exp; ck(f"{name} verdict", rep["hypotheses"][name]["verdict"] == exp and abs(rep["hypotheses"][name]["mean_diff"] - b["mean_diff"]) < 1e-9, b)
    verdict = "RSI_POLICY_SUPPORTED" if all(v == "SUPPORTED" for v in H.values()) else "NOT_SUPPORTED"
    ck("verdict", verdict == rep["verdict"] == man["label"], f"{verdict} vs {rep['verdict']}")
    passed = sum(1 for c in checks if c["ok"])
    print(json.dumps({"schema": "cain42.e246.verify.v1", "checks": len(checks), "passed": passed, "failed": [c for c in checks if not c["ok"]], "verdict": verdict}, ensure_ascii=False))
    return 0 if passed == len(checks) else 1
if __name__ == "__main__": sys.exit(main())
