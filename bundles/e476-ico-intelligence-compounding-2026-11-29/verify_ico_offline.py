#!/usr/bin/env python3
"""Standalone verifier for the ICO record. Imports nothing from CAIN.

Record level: it does NOT re-execute the research. It re-checks the signed
manifest, the salt commitments, every arm mean, every hypothesis, the verdict,
the gate traces and the Ed25519 hash chain, then rejects tampering.
"""
import json, sys, hashlib
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":")).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
D = Path(__file__).resolve().parent
man = json.loads((D / "MANIFEST.json").read_text())
rep = json.loads((D / "ICO_RUN_REPORT.json").read_text())
pre = json.loads((D / "ICO_PREREGISTRATION.json").read_text())
mem = json.loads((D / "ICO_MEMORY.json").read_text())
fails = []
def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + detail if detail else ""))
    if not ok: fails.append(name)

body = {k: v for k, v in man.items() if k != "signature"}
Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
    bytes.fromhex(man["signature"]), canon(body))
ck("manifest_signature", True)
for f, want in man["files"].items():
    ck("file:" + f, sha((D / f).read_bytes()) == want)
ck("merkle_root_file", (D / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])

for i, c in enumerate(pre["design"]["salts_committed_before_run"]):
    ck(f"salt_commit_{i}", sha(bytes.fromhex(rep["salts_revealed"][i])) == c)

for key, res in rep["results"].items():
    for arm, agg in res["aggregate"].items():
        for k in ("A", "B", "C", "AB"):
            vals = [l["arms"][arm][k] for l in res["lineages"]]
            ck(f"{key}:{arm}:{k}", abs(sum(vals) / len(vals) - agg[k]) < 1e-6)
    ag = res["aggregate"]
    hh = {
        "H1": ag["GATED_LADDER"]["AB"] - ag["FROZEN"]["AB"],
        "H2": ag["GATED_LADDER"]["B"] - (ag["UNGATED"]["B"] - 0.005),
        "H3": ag["GATED_TOP1"]["AB"] - ag["FROZEN"]["AB"],
        "H4": ag["GATED_LADDER"]["C"] - ag["FROZEN"]["C"],
        "H5": ag["GATED_LADDER"]["AB"] - ag["GATED_TOP1"]["AB"],
    }
    for k, v in hh.items():
        ck(f"{key}:{k}", abs(v - res["hypotheses"][k]) < 1e-6, f"{v:.6f}")
    ck(f"{key}:H6", res["hypotheses"]["H6_median_cost"] <= 10)
    for l in res["lineages"]:
        base = l["protected_parent"]; ba = l["protected_parent_A"]; bb = l["protected_parent_B"]
        probes = l["probes"]

        def passes(p):
            return (p["A"] >= ba - 0.01 and p["B"] >= bb - 0.01
                    and (p["A"] + p["B"]) / 2 >= base + 0.005)

        chosen = l["arms"]["GATED_LADDER"]["policy"]
        if chosen != "P0_balanced":
            ck(f"{key}:gate:{l['lineage']}", chosen in [p["policy"] for p in probes])
            idx = [p["policy"] for p in probes].index(chosen)
            ck(f"{key}:gate_margin:{l['lineage']}", passes(probes[idx]))
            ck(f"{key}:gate_earlier:{l['lineage']}", all(not passes(p) for p in probes[:idx]))
        top1 = l["ranking"][0]
        if l["arms"]["GATED_TOP1"]["policy"] == top1:
            ck(f"{key}:top1_{l['lineage']}", (probes[0]["A"] + probes[0]["B"]) / 2 >= base - 0.01)

s = [rep["results"][k]["hypotheses"] for k in rep["results"]]
expected = {
    "H1": all(x["H1"] >= 0.02 for x in s),
    "H2": all(x["H2"] >= 0 for x in s),
    "H4": all(x["H4"] >= 0.02 for x in s),
    "H6": all(x["H6_median_cost"] <= 10 for x in s),
    "H7": all(x["H1"] >= 0.02 and x["H4"] >= 0.02 for x in s),
}
verdict = "SUPPORTED" if all(expected.values()) else ("PARTIAL" if sum(expected.values()) >= 3 else "NOT_SUPPORTED")
ck("verdict_recomputed", verdict == rep["verdict"], verdict)

prev = "0" * 64
pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(mem["public_key"]))
for e in mem["entries"]:
    b = {k: v for k, v in e.items() if k not in ("entry_hash", "sig")}
    ck(f"mem_hash:{e['seq']}", sha(canon(b)) == e["entry_hash"] and e["prev"] == prev)
    pk.verify(bytes.fromhex(e["sig"]), canon({k: v for k, v in e.items() if k != "sig"}))
    prev = e["entry_hash"]
ck("mem_head", mem["head"] == prev)
ck("status_line", rep["status"] == "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL")
ck("no_model_calls", rep["governance"]["model_calls"] == 0)
print(f"\n{'OK' if not fails else 'FAILED'}: {len(fails)} failure(s)")
sys.exit(0 if not fails else 1)
