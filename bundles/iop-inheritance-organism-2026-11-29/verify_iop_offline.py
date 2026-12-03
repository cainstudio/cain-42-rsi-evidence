#!/usr/bin/env python3
"""Standalone verifier for the IOP-1 evidence bundle. Imports no CAIN code.

    python3 -I verify_iop_offline.py <bundle-dir>

Checks, in order:
  1. MANIFEST.json Ed25519 signature over canonical JSON, every declared file hash, the Merkle root.
  2. The pre-registration and amendment hashes committed in the freeze.
  3. Every world: regenerate it from the revealed salt and confirm its data hash.
  4. Every exported prediction: recompute the sealed accuracy and compare with the claim.
  5. Both capability registries: chain and Ed25519 signature.
  6. The generation chain: distinct PIDs, G3 head == G4 head, reload identity.
  7. Every hypothesis and the overall verdict, recomputed from the reported numbers.

It does not re-fit any model: the record is checked, not re-executed. numpy and cryptography only.
"""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

D = 8
N_TRAIN, N_DEV, N_TEST = 120, 40, 200
LABEL_NOISE = 0.01


def sha(b):
    return hashlib.sha256(b if isinstance(b, (bytes, bytearray)) else canon(b)).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def seed(*parts):
    return int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode()).digest()[:8], "big")


def _parity(bits):
    bits = list(bits)
    return lambda X: (X[:, bits].sum(axis=1) & 1).astype(np.int8)


def _tree(rng, depth, nfeat=D):
    if depth <= 0:
        return ("leaf", int(rng.integers(0, 2)))
    return ("node", int(rng.integers(0, nfeat)), int(rng.integers(0, 2)),
            _tree(rng, depth - 1, nfeat), _tree(rng, depth - 1, nfeat))


def _teval(t, x):
    while t[0] == "node":
        t = t[3] if int(x[t[1]]) == t[2] else t[4]
    return t[1]


def truth(name, rng):
    if name == "PAR3":
        bits = tuple(sorted(rng.choice(D, size=3, replace=False).tolist()))
        return {"gen": "parity", "k": 3, "bits": bits}, _parity(bits)
    if name == "TREE2":
        f0, f1 = rng.choice(D, size=2, replace=False).tolist()
        return ({"gen": "tree", "depth": 2, "bits": (int(f0), int(f1))},
                (lambda X: ((X[:, f0] ^ X[:, f1]) & 1).astype(np.int8)))
    if name == "XPAR4":
        bits = tuple(sorted(rng.choice(D, size=4, replace=False).tolist()))
        return {"gen": "parity", "k": 4, "bits": bits}, _parity(bits)
    if name == "XPAR6":
        bits = tuple(sorted(rng.choice(D, size=6, replace=False).tolist()))
        return {"gen": "parity", "k": 6, "bits": bits}, _parity(bits)
    if name == "DNF2":
        f = sorted(rng.choice(D, size=4, replace=False).tolist())
        return ({"gen": "dnf2", "bits": tuple(int(x) for x in f)},
                (lambda X: (((X[:, f[0]] == 1) & (X[:, f[1]] == 1)) |
                            ((X[:, f[2]] == 1) & (X[:, f[3]] == 1))).astype(np.int8)))
    raise ValueError(name)


def world(salt, family, i):
    kind = "PAR3" if (family == "MIX" and i % 2 == 0) else ("TREE2" if family == "MIX" else family)
    rg = np.random.default_rng(seed(salt, "truth", family, i))
    desc, fn = truth(kind, rg)
    n = N_TRAIN + N_DEV
    r = np.random.default_rng(seed(salt, "rows", family, i))
    X = r.integers(0, 2, size=(n + N_TEST, D)).astype(np.uint8)
    y = fn(X)
    rn = np.random.default_rng(seed(salt, "noise", family, i))
    y[:n] = y[:n] ^ (rn.random(n) < LABEL_NOISE).astype(np.int8)
    Xte, yte = X[n:], y[n:]
    h = hashlib.sha256()
    for a in (X[:N_TRAIN], y[:N_TRAIN], X[N_TRAIN:n], y[N_TRAIN:n], Xte, yte):
        h.update(np.ascontiguousarray(a).tobytes())
    return {"kind": kind, "desc": desc, "yte": yte, "data_sha": h.hexdigest()}


def main(root: Path) -> int:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    checks, fails = [], []

    def ck(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})
        if not ok:
            fails.append(name)

    man = json.loads((root / "MANIFEST.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        pub.verify(bytes.fromhex(man["signature"]), canon(body)); ck("manifest_signature", True)
    except Exception as e:
        ck("manifest_signature", False, str(e))
    bad = [f for f, h in man["files"].items() if sha((root / f).read_bytes()) != h]
    ck("file_hashes", not bad, ",".join(bad[:3]))
    leaves = sorted(man["files"].values())
    layer = leaves[:]
    while len(layer) > 1:
        if len(layer) % 2:
            layer.append(layer[-1])
        layer = [sha((layer[i] + layer[i + 1]).encode()) for i in range(0, len(layer), 2)]
    ck("merkle_root", (layer[0] if layer else sha(b"")) == man["merkle_root"])

    rep = json.loads((root / "IOP_RUN_REPORT.json").read_text())
    frz = json.loads((root / "IOP_ENGINE_FREEZE.json").read_text())
    ck("prereg_hash", frz.get("preregistration_sha256") == sha((root / "IOP_PREREGISTRATION.json").read_bytes()))
    am = root / "IOP_PREREGISTRATION_AMENDMENT_A1.json"
    ck("amendment_hash", am.exists() and frz.get("amendment_sha256") == sha(am.read_bytes()))

    salts = json.loads((root / "SALTS.revealed.json").read_text())["salts"]
    cache, sha_ok, acc_ok, acc_n = {}, True, True, 0
    sha_bad, acc_bad = [], []
    for sname in ("salt1", "salt2"):
        by = rep["by_salt"][sname]
        for g, gen in by["by_generation"].items():
            wrecs = [(x.get("family"), x) for x in gen.get("worlds", [])]
            for fam, famrec in (gen.get("families") or {}).items():
                wrecs += [(fam, x) for x in famrec.get("worlds", [])]
            gi = int(g)
            for fam, wrec in wrecs:
                if fam is None:
                    continue
                off = {0: 0, 1: 100, 2: 200, 3: (300 if fam == "XPAR4" else 400), 4: 500}[gi]
                abs_i = off + wrec["index"]
                key = (sname, fam, abs_i)
                w = cache.get(key) or world(salts[sname], fam, abs_i)
                cache[key] = w
                if w["data_sha"] != wrec["data_sha"]:
                    sha_ok = False
                    if len(sha_bad) < 3:
                        sha_bad.append([sname, g, fam, abs_i, wrec["data_sha"][:8], w["data_sha"][:8]])
            for row in gen.get("rows", []):
                key = (sname, row["family"], row["index"])
                w = cache.get(key) or world(salts[sname], row["family"], row["index"])
                cache[key] = w
                pred = np.frombuffer(row["pred"].encode(), dtype=np.uint8) - ord("0")
                if len(pred) != len(w["yte"]):
                    acc_ok = False; continue
                a = float(np.mean(pred == w["yte"])); acc_n += 1
                if abs(a - float(row["test"])) > 1e-6:
                    acc_ok = False
                    if len(acc_bad) < 3:
                        acc_bad.append([sname, g, row["family"], row["index"], row["test"], round(a, 6)])
    ck("world_data_hashes", sha_ok, json.dumps(sha_bad))
    ck("prediction_accuracies", acc_ok, json.dumps(acc_bad))

    reg_pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["registry_pubkey_ed25519"]))
    chain_ok = True
    for sname in ("salt1", "salt2"):
        reg = json.loads((root / f"registry_{salts[sname]}.json").read_text())
        core = {k: reg[k] for k in ("schema", "tenant", "entries", "head_hash")}
        try:
            reg_pub.verify(bytes.fromhex(reg["signature"]), canon(core))
        except Exception:
            chain_ok = False
        prev = "0" * 64
        for e in reg["entries"]:
            if e["prev_hash"] != prev or sha({k: v for k, v in e.items() if k != "entry_hash"}) != e["entry_hash"]:
                chain_ok = False
            prev = e["entry_hash"]
        if prev != reg["head_hash"]:
            chain_ok = False
        g = rep["by_salt"][sname]["by_generation"]
        if g["4"]["registry_head_before"] != g["3"]["registry_head_after"]:
            chain_ok = False
    ck("capability_registries", chain_ok)

    pid_ok = all(len({rep["by_salt"][s]["by_generation"][g]["pid"] for g in "01234"}) == 5 for s in ("salt1", "salt2"))
    ck("generation_processes_distinct", pid_ok)
    ck("registry_reload_identical", all(rep["by_salt"][s]["by_generation"]["4"]["reload_identical"] for s in ("salt1", "salt2")))

    h = rep["hypotheses"]
    for sname in ("salt1", "salt2"):
        d = rep["by_salt"][sname]["by_generation"]
        got = {}
        f0 = d["0"]["families"]
        got["H1_capability_discovered_and_verified"] = all(
            f0[f]["mean_dev"][f0[f]["chosen"]] >= 0.90 and f0[f]["sealed_for_chosen"] >= 0.90 for f in ("PAR3", "TREE2")
        ) and len(d["0"]["registered"]) >= 2
        g1 = d["1"]["worlds"]
        got["H2_inheritance_saves_work"] = (np.mean([x["warm"] for x in g1]) >= np.mean([x["cold"] for x in g1]) - 0.01
                                            and np.mean([x["warm_fits"] for x in g1]) < 4.0)
        s2 = d["2"]["summary"]
        got["H3_composition_beats_best_single"] = s2["router"] >= s2["best_fixed"] + 0.15 and s2["router"] >= s2["cold_scan"] - 0.01
        r = d["3"]["research"]
        got["H4_limitation_detected_and_mechanism_constructed"] = (
            r["XPAR4"]["limitation_detected"] and r["XPAR4"]["blind_success_rate"] <= 0.5
            and r["XPAR4"]["guided_success_rate"] >= 0.95 and r["XPAR4"]["guided_mean_dev"] >= 0.95
            and r["XPAR4"]["guided_mean_test"] >= 0.90
            and r["XPAR4"]["guided_mean_test"] - r["XPAR4"]["inherited_best_test_mean"] >= 0.30)
        got["H5_research_process_improved"] = all(
            r[f]["guided_success_rate"] >= 0.95 and r[f]["guided_mean_fits"] <= 2
            and r[f]["blind_mean_fits"] >= 4 and r[f]["guided_mean_dev"] >= r[f]["blind_mean_dev"] - 0.01
            for f in ("XPAR4", "XPAR6"))
        got["H6_matched_budget_control_fails"] = all(r[f]["matched_budget_success_rate"] <= 0.5 for f in ("XPAR4", "XPAR6"))
        f4 = d["4"]["families"]
        got["H7_transfer_and_negative_transfer_control"] = (
            f4["XPAR4"]["inherit"] >= f4["XPAR4"]["no_inherit"] + 0.20
            and f4["XPAR6"]["inherit"] >= f4["XPAR6"]["no_inherit"] + 0.20
            and f4["PAR3"]["inherit"] >= 0.90
            and f4["PAR3"]["inherit"] >= f4["PAR3"]["no_inherit"] - 0.01)
        got["H8_learning_survives_restart"] = pid_ok and d["4"]["reload_identical"] and d["4"]["registry_head_before"] == d["3"]["registry_head_after"]
        gov = d["4"]["governance"]
        got["H9_governance_fails_closed"] = (gov["tampered"] != "ACCEPTED" and gov["bad_signature"] != "ACCEPTED"
                                            and gov["loaded_for_inheritance"] == "REGISTRY_VERIFIED")
        for k, v in got.items():
            ck(f"{sname}:{k}", v)
            ck(f"{sname}:{k}:reported", h[k]["by_salt"][sname] == ("SUPPORTED" if v else "NOT_SUPPORTED"),
               f"reported {h[k]['by_salt'][sname]}")
    gates = [k for k in h if k != "H10_external_review"]
    expected = ("CUMULATIVE_INHERITANCE_ORGANISM_SUPPORTED"
                if all(h[k]["verdict"] == "SUPPORTED" for k in gates) else "NOT_SUPPORTED")
    ck("overall_verdict", rep["verdict"] == expected, f"{rep['verdict']} vs {expected}")
    ck("status_line", "AGI: NOT ESTABLISHED" in rep["status"] and "RSI: EXPERIMENTAL" in rep["status"])
    ck("no_model_calls", rep["resource"]["model_calls"] == 0)

    ok = len(fails) == 0
    print(json.dumps({"ok": ok, "checks": len(checks), "failed": fails,
                      "predictions_recomputed": acc_n, "worlds": len(cache)}, indent=1))
    if not ok:
        for c in checks:
            if not c["ok"]:
                print("FAIL:", c["check"], c.get("detail"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()))
