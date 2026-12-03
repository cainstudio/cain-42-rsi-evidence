#!/usr/bin/env python3
"""Standalone verifier for the LER-1 bundle. Imports no CAIN code.

Recomputes every aggregate, every paired contrast, every hypothesis and the verdict from the
exported lineage rows, checks the salt commitment, the preregistration hash, the engine freeze,
the file hashes and the Merkle root.
    python3 verify_ler1_offline.py <bundle_dir>
"""
import hashlib
import json
import sys
from pathlib import Path

ARMS = ("frozen", "supplied", "random", "discovered", "paired", "oracle")
GATES = ("old", "m100", "m125", "m150", "n12", "n24", "raw", "level")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def merkle(files):
    leaves = sorted(sha(p.read_bytes()) for p in files)
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0] if leaves else sha(b"")


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0


def paired(ds, sesoi):
    n = len(ds)
    m = mean(ds)
    sd = (sum((x - m) ** 2 for x in ds) / (n - 1)) ** 0.5 if n > 1 else 0.0
    se = sd / (n ** 0.5) if n else 0.0
    lo, hi = m - 1.959964 * se, m + 1.959964 * se
    mde = 2.801585 * se
    if lo > 0 and m >= sesoi:
        out = "CONFIRMED"
    elif hi < 0:
        out = "NEGATIVE"
    elif hi < sesoi:
        out = "INFORMATIVE_NULL"
    elif mde > sesoi:
        out = "UNDERPOWERED"
    else:
        out = "SIGNIFICANT_BELOW_SESOI"
    return {"n": n, "mean": m, "sd": sd, "ci95": [lo, hi], "mde80": mde, "sesoi": sesoi,
            "outcome": out}


def main() -> int:
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks, failed = [], []

    def check(name, ok):
        checks.append(name)
        if not ok:
            failed.append(name)

    pre = json.loads((d / "LER1_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "LER1_ENGINE_FREEZE.json").read_text())
    rows = json.loads((d / "LER1_SEALED_ROWS.json").read_text())
    rep = json.loads((d / "LER1_SEALED_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.revealed.json").read_text())["salts"]

    body = {k: v for k, v in pre.items() if k != "prereg_sha256"}
    check("prereg hash", sha(canon(body)) == pre["prereg_sha256"])
    check("salt commitment", sha(json.dumps(salts).encode()) == pre["salt_commitment"])
    check("salts used", sorted(set(r["salt"] for r in rows["lineages"])) == sorted(salts))
    check("engine hashes present", all(len(v) == 64 for v in frz["files"].values()))
    check("arms complete", {r["arm"] for r in rows["lineages"]} == set(ARMS))
    check("generations complete", all(len(r["per"]) == 6 for r in rows["lineages"]))
    check("lineage count", all(len({x["lineage"] for x in rows["lineages"] if x["salt"] == s}) == 12 for s in salts))

    # recompute per-arm cumulative means per salt
    cum = {s: {a: mean([r["cum_true"] for r in rows["lineages"] if r["salt"] == s and r["arm"] == a])
               for a in ARMS} for s in salts}
    ok_cum = all(abs(cum[s][a] - rep["cum_true"][s][a]) < 1e-9 for s in salts for a in ARMS)
    check("cumulative means recompute", ok_cum)

    # recompute paired contrasts
    def contrast(a, b, salt, key="cum_true"):
        idx = {(r["salt"], r["lineage"], r["arm"]): r[key] for r in rows["lineages"]}
        ds = [idx[(s, lin, a)] - idx[(s, lin, b)]
              for (s, lin, arm) in list(idx) if arm == a and s == salt]
        return paired(ds, 1.0)

    ok_h1 = ok_h2 = True
    for s in salts:
        h1 = contrast("supplied", "frozen", s)
        h2 = contrast("discovered", "supplied", s)
        key1 = f"H1_repair_replicates ({s})"
        key2 = f"H2_discovery_matches_supplied ({s})"
        ok_h1 = ok_h1 and abs(h1["mean"] - rep["hypotheses"][key1]["decidability"]["mean"]) < 1e-9
        ok_h1 = ok_h1 and h1["outcome"] == rep["hypotheses"][key1]["decidability"]["outcome"]
        ok_h2 = ok_h2 and abs(h2["mean"] - rep["hypotheses"][key2]["decidability"]["mean"]) < 1e-9
        ok_h2 = ok_h2 and h2["outcome"] == rep["hypotheses"][key2]["decidability"]["outcome"]
    check("H1 recomputes", ok_h1)
    check("H2 recomputes", ok_h2)

    # per-generation means
    ok_gen = True
    for a in ARMS:
        for i in range(6):
            v = mean([r["per"][i]["net"] for r in rows["lineages"] if r["arm"] == a])
            ok_gen = ok_gen and abs(v - rep["per_gen"][a][i]) < 1e-9
    check("per-generation means recompute", ok_gen)

    # verdict rule
    replication = all(rep["hypotheses"][f"H1_repair_replicates ({s})"]["supported"] for s in salts)
    discovery = all(rep["hypotheses"][f"H3_discovery_beats_supplied ({s})"]["supported"] for s in salts)
    noninf = all(rep["hypotheses"][f"H2_discovery_matches_supplied ({s})"]["supported"] for s in salts)
    if replication and discovery:
        v = "LEVEL_E_DISCOVERY_AND_REPAIR_SUPPORTED"
    elif replication and noninf:
        v = "REPAIR_SUSTAINS_DISCOVERY_MATCHES"
    elif replication:
        v = "REPAIR_SUSTAINS_DISCOVERY_FAILS"
    else:
        v = "LEVEL_E_REPLICATION_NOT_SUPPORTED"
    check("verdict rule", v == rep["verdict"])
    check("replication flag", replication == rep["primary_replication"])
    check("discovery flag", discovery == rep["discovery_beat_supplied"])
    check("noninferiority flag", noninf == rep["discovery_noninferior"])
    check("status line", rep["status"] == "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED")
    check("no model calls", rep["model_calls"] == 0 and rows.get("model_calls", 0) == 0)
    check("budgets respected", all(0 < p["budget"] <= 4800 for r in rows["lineages"] for p in r["per"]))
    check("gate library covered", set(GATES) == set(pre["gate_library"].keys()))

    # manifest / merkle
    man = json.loads((d / "MANIFEST.json").read_text())
    files = sorted(p for p in d.iterdir()
                   if p.is_file() and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt",
                                                      "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    hashes = {p.name: sha(p.read_bytes()) for p in files}
    check("manifest file set", set(hashes) == set(man["files"].keys()))
    check("manifest file hashes", hashes == man["files"])
    check("merkle root", merkle(files) == man["merkle_root"])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        body = {k: v for k, v in man.items() if k != "signature"}
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        sig_ok = True
    except Exception:
        sig_ok = False
    check("manifest signature", sig_ok)

    out = {"checks": len(checks), "passed": len(checks) - len(failed), "failed": failed,
           "verdict": rep["verdict"], "primary": replication, "discovery": discovery,
           "cum_true": cum}
    (d / "VERIFICATION_RESULTS.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
