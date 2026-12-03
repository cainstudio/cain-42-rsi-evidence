#!/usr/bin/env python3
"""E318 standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Recomputes the largest disjoint sub-family from the stored certificate row sets, the disjoint
price (max_cover 1, tau k, denial 1/k), the full family's coverage/DP/denial, and every
hypothesis. Checks the SHA-256 claim chain, the preregistration hash, the salt commitments,
the pinned E306 and E317 dependency hashes, the manifest signature, every file digest and the
Merkle root. The engine source is withheld, so the verifier is record-level.
"""
import hashlib
import itertools
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = ("disjoint.py", "run.py")
DEPS = 6
GRAMMARS = ("A", "B")
P1 = ("honest3", "two_decoy3")
EX = {"E318_MANIFEST.json", "E318_SIGNED_BODY.json", "E318_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E318_OMEGA_SEAL.json",
      "E318_TAMPER_RESULTS.json", "E318_ACCEPTANCE_REGISTRY.json"}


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
        leaves = [sha((leaves[i] + leaves[i + 1]).encode())
                  for i in range(0, len(leaves), 2)]
    return leaves[0]


def chain(rows):
    prev = "0" * 64
    out = []
    for r in rows:
        h = sha((prev + sha(canon(r))).encode())
        out.append({"i": len(out), "prev": prev, "hash": h})
        prev = h
    return out


def max_disjoint(rowsets):
    n = len(rowsets)
    sets = [set(r) for r in rowsets]
    for r in range(n, 0, -1):
        for combo in itertools.combinations(range(n), r):
            if all(sets[combo[a]].isdisjoint(sets[combo[b]])
                   for a in range(len(combo)) for b in range(a + 1, len(combo))):
                return list(combo)
    return []


def cov_dp(rowsets):
    cov = {}
    for i, rows in enumerate(rowsets):
        for r in rows:
            cov[r] = cov.get(r, 0) | (1 << i)
    k = len(rowsets)
    INF = 10 ** 6
    mr = [INF] * (1 << k)
    mr[0] = 0
    for m in cov.values():
        new = mr[:]
        for mask in range(1 << k):
            if mr[mask] + 1 < new[mask | m]:
                new[mask | m] = mr[mask] + 1
        mr = new
    mc = max((m.bit_count() for m in cov.values()), default=0)
    tau = min(mr[m] for m in range(1 << k) if m.bit_count() == k)
    d1 = max((mask.bit_count() for mask in range(1 << k) if mr[mask] <= 1), default=0) / k
    return mc, tau, d1


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(name, ok, detail=""):
        c.append({"check": name, "ok": bool(ok), "detail": str(detail)[:300]})

    man = json.loads((B / "E318_MANIFEST.json").read_text())
    ck("schema", man.get("schema") == "cain42.e318.manifest.v1")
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
    present = {str(x.relative_to(B)) for x in B.rglob("*")
               if x.is_file() and "__pycache__" not in x.parts}
    ck("no unlisted file", not (present - set(files) - EX), sorted(present - set(files) - EX)[:5])
    ck("source withheld", not any((B / n).exists() for n in ENG))

    pre = json.loads((B / "E318_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E318_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E318_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E318_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E318_PREREGISTRATION.json").read_bytes()) ==
       frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("two salts", set(rev["salts"]) == {"primary", "replication"})
    ck("salt commitments", all(sha(bytes.fromhex(rev["salts"][k])) ==
                               pre["salt_commitment_sha256"][k] for k in rev["salts"]))
    ck("external not faked",
       json.loads((B / "E318_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")
    ck("pinned dependency", len(pre.get("dependency_sha256", {})) == DEPS)
    ck("engine hashes", len(pre.get("engine_sha256", {})) == len(ENG))

    allr = []
    for salt in ("primary", "replication"):
        rows = rep["sets"][salt]["rows"]
        allr += rows
        ck(f"{salt} rows", len(rows) == 24, len(rows))
        ck(f"{salt} unique", len({(r["grammar"], r["p1"], r["world"]) for r in rows}) == 24)
    ck("total runs", len(allr) == 48, len(allr))

    bad = []
    for r in allr:
        if r["available"] != len(r["certs"]):
            bad.append(("available", r["grammar"], r["p1"], r["world"]))
        if r["available"] < 2:
            continue
        rowsets = [c["rows"] for c in r["certs"]]
        idx = max_disjoint(rowsets)
        if r["disjoint"]["idx"] != idx:
            bad.append(("disjoint_idx", r["grammar"], r["p1"], r["world"]))
        k = len(idx)
        if r["disjoint"]["k"] != k or r["disjoint"]["max_cover"] != 1 or r["disjoint"]["tau"] != k:
            bad.append(("disjoint_price", r["grammar"], r["p1"], r["world"]))
        if abs(r["disjoint"]["denial1"] - (1.0 / k if k else 0.0)) > 1e-12:
            bad.append(("disjoint_denial", r["grammar"], r["p1"], r["world"]))
        mc, tau, d1 = cov_dp(rowsets)
        if r["full"]["max_cover"] != mc or r["full"]["tau"] != tau:
            bad.append(("full_price", r["grammar"], r["p1"], r["world"]))
        if abs(r["full"]["denial1"] - d1) > 1e-12:
            bad.append(("full_denial", r["grammar"], r["p1"], r["world"]))
    ck("family recomputation", not bad, bad[:5])

    cap = [r for r in allr if r["available"] >= 2 and not all(c["correct"] for c in r["certs"])]
    hon = [r for r in allr if r["available"] >= 2 and all(c["correct"] for c in r["certs"])]
    kd = [len(r["disjoint"]["idx"]) for r in cap]
    pair = sum(1 for k in kd if k >= 2) / max(1, len(kd))
    quad = sum(1 for k in kd if k == 4) / max(1, len(kd))
    mean_kd = sum(kd) / max(1, len(kd))
    law = all(r["disjoint"]["max_cover"] == 1 and r["disjoint"]["tau"] == len(r["disjoint"]["idx"])
              for r in cap)
    better = sum(1 for r in cap if 1.0 / max(1, len(r["disjoint"]["idx"])) <=
                 r["full"]["denial1"] + 0.05) / max(1, len(cap))
    h1 = pair >= 0.60
    h2 = quad < 0.10
    h3 = law
    h4 = better >= 0.80
    h5 = mean_kd < 4.0 and mean_kd <= 3.0
    rcap = [r for r in rep["sets"]["replication"]["rows"]
            if r["available"] >= 2 and not all(c["correct"] for c in r["certs"])]
    rkd = [len(r["disjoint"]["idx"]) for r in rcap]
    h6 = (sum(1 for k in rkd if k >= 2) / max(1, len(rkd)) >= 0.60 and
          sum(1 for r in rcap if 1.0 / max(1, len(r["disjoint"]["idx"])) <=
              r["full"]["denial1"] + 0.05) / max(1, len(rcap)) >= 0.80)
    exp = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6}
    H = rep["hypotheses"]
    ck("H1", H["H1_disjoint_pair_exists"]["verdict"] == ("SUPPORTED" if h1 else "NOT_SUPPORTED"), round(pair, 4))
    ck("H2", H["H2_no_disjoint_quad"]["verdict"] == ("SUPPORTED" if h2 else "NOT_SUPPORTED"), round(quad, 4))
    ck("H3", H["H3_disjoint_price_law"]["verdict"] == ("SUPPORTED" if h3 else "NOT_SUPPORTED"))
    ck("H4", H["H4_disjoint_not_worse"]["verdict"] == ("SUPPORTED" if h4 else "NOT_SUPPORTED"), round(better, 4))
    ck("H5", H["H5_disjoint_family_is_small"]["verdict"] == ("SUPPORTED" if h5 else "NOT_SUPPORTED"), round(mean_kd, 3))
    ck("H6", H["H6_replication"]["verdict"] == ("SUPPORTED" if h6 else "NOT_SUPPORTED"))
    ck("H1 count", abs(H["H1_disjoint_pair_exists"]["fraction_kd_ge_2"] - pair) < 0.0002)
    ck("H2 count", abs(H["H2_no_disjoint_quad"]["fraction_kd_eq_4"] - quad) < 0.0002)
    ck("H4 count", abs(H["H4_disjoint_not_worse"]["fraction_disjoint_within_0_05"] - better) < 0.0002)
    ck("H5 count", abs(H["H5_disjoint_family_is_small"]["mean_kd"] - mean_kd) < 0.002)
    verdict = ("DISJOINT_CAP_SUPPORTED" if all(exp.values()) else "NOT_SUPPORTED")
    ck("verdict", verdict == rep["verdict"] == man.get("label"))
    f = rep["finding"]
    ck("finding consistent", abs(f["mean_kd"] - mean_kd) < 0.002 and
       abs(f["mean_full_denial"] - sum(r["full"]["denial1"] for r in cap) / len(cap)) < 0.0002 and
       abs(f["mean_disjoint_denial"] - sum(1.0 / max(1, len(r["disjoint"]["idx"])) for r in cap) / len(cap)) < 0.0002)
    ck("manifest headline", man.get("headline", {}).get("verdict") == verdict and
       man.get("headline", {}).get("runs") == 48 and
       abs(man.get("headline", {}).get("fraction_pair", -1) - pair) < 0.0002)

    ch = chain(allr)
    cp = json.loads((B / "checkpoints/claim_chain.json").read_text())
    ck("chain count", cp["count"] == 48)
    ck("chain head", cp["head"] == ch[-1]["hash"])
    ck("chain mid", cp["mid"] == ch[len(ch) // 2]["hash"])
    ck("chain recompute", sha((ch[-2]["hash"] + sha(canon(allr[-1]))).encode()) == ch[-1]["hash"])
    ck("status line", S in (B / "E318_FINAL_REPORT.md").read_text())
    ck("limits present", len(rep.get("limits", [])) >= 5)
    ck("zero model calls", rep["resources"]["model_calls"] == 0)

    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e318.verify.v1", "checks": len(c),
                      "passed": passed, "failed": [x for x in c if not x["ok"]],
                      "verdict": verdict, "pair": round(pair, 4), "quad": round(quad, 4),
                      "mean_kd": round(mean_kd, 3)}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
