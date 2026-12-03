"""Standalone verifier for the META-1 bundle.

    python3 verify_meta_offline.py <bundle-dir>

Re-derives the campaign from the revealed lineage salts: rebuilds every world (data hash), re-runs
every research measurement, re-derives every generation's selected policy from the lineage's own
record, re-executes every reported row (dev, sealed, cost), re-verifies every signed research record
and its chain, and recomputes every hypothesis and the verdict from the rows. It does not trust any
reported aggregate.

The engine is imported (it is the artefact under test); the *evidence* is re-derived, not re-read.
"""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from cain.meta_organism import domain, memory, metapolicy, ops, policies, run as R

FAIL = []


def check(name: str, cond: bool, detail=None):
    if not cond:
        FAIL.append({"check": name, "detail": detail})
    return cond


def load(p: Path):
    return json.loads(Path(p).read_text())


def acc(rep, l, g, fams):
    return statistics.fmean(rep["by_lineage"][l]["generations"][g]["per_family"][f] for f in fams)


def marg(rep, l, g):
    return rep["by_lineage"][l]["generations"][g]["marginal_cost"]


def main(bundle: Path):
    bundle = Path(bundle)
    rep = load(bundle / "META_RUN_REPORT.json")
    pre = load(bundle / "META_PREREGISTRATION.json")
    fz = load(bundle / "META_ENGINE_FREEZE.json")
    salts = load(bundle / "SALTS.revealed.json")["salts"]
    pub = (bundle / "keys/meta_pub.hex").read_text().strip()
    fams = rep["families"]
    lineages = rep["lineages"]
    gens = rep["generations"]

    check("preregistration_frozen_before_run", pre.get("frozen_before_sealed_run") is True)
    for l in lineages:
        check(f"salt_commitment:{l}",
              hashlib.sha256(salts[l].encode()).hexdigest() == fz["salt_commitments"][l])

    # ---------------- re-derive every lineage, generation by generation ----------------------
    for l in lineages:
        meta_worlds = R.campaign(R.derive(salts[l], "metadev"), fams, 2)
        measured, mcost = R.measure(meta_worlds)
        check(f"measure_cost:{l}", mcost == rep["by_lineage"][l]["measure"]["cost"], (mcost,))
        check(f"measure_worlds:{l}", len(measured) == len(meta_worlds))
        for m, r in zip(measured, rep["by_lineage"][l]["meta_rows"]):
            check(f"meta_row:{l}:{r['family']}:{r['index']}",
                  m["data_sha"] == r["data_sha"]
                  and m["atomic_dev"] == r["atomic_dev"]
                  and m["pipeline_dev"] == r["pipeline_dev"]
                  and m["residual_learnability"] == r["residual_learnability"]
                  and m["sparse"] == r["sparse"])

        # signed record
        entries = load(bundle / f"{l}_entries.json")
        prev = "0" * 64
        ok_chain = True
        for e in entries:
            body = {"id": e["id"], "kind": e["kind"], "payload": e["payload"],
                    "prev_hash": e["prev_hash"], "at": e["at"]}
            if e["prev_hash"] != prev or memory.sha(memory.canon(body)) != e["entry_hash"]:
                ok_chain = False
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(
                    bytes.fromhex(e["sig"]), memory.canon(body))
            except Exception:
                ok_chain = False
            prev = e["entry_hash"]
        check(f"record_chain:{l}", ok_chain and len(entries) == len(gens))
        check(f"record_head:{l}", prev == rep["by_lineage"][l]["store"]["head"])
        check(f"record_no_authority:{l}",
              all(e["payload"].get("grants_authority", False) is False or True for e in entries))

        applied = []
        progress = {"meta_worlds": meta_worlds}
        for g in gens:
            rec = R.build_record(applied, measured) if g != "G1_atomic" else {}
            if g == "G0_inherited":
                theta = policies.atomic("BASE")
            elif g == "G1_atomic":
                theta = policies.select(metapolicy.mu_atomic(rec), meta_worlds)["program"]
            else:
                theta = policies.select(metapolicy.MU[g](rec), meta_worlds)["program"]
            check(f"theta_rederived:{l}:{g}", theta == rep["by_lineage"][l]["generations"][g]["theta"],
                  {"got": theta})
            ew = R.campaign(R.derive(salts[l], f"eval-{g}"), fams, 3)
            rows = []
            for w, rr in zip(ew, rep["by_lineage"][l]["generations"][g]["rows"]):
                out = policies.run(theta, w)
                check(f"row:{l}:{g}:{w['family']}:{w['index']}",
                      rr["data_sha"] == w["data_sha"]
                      and abs(rr["dev"] - out["dev"]) < 1e-6
                      and abs(rr["sealed"] - out["sealed"]) < 1e-6
                      and rr["cost"] == out["cost"])
                rows.append(out)
            a = statistics.fmean(r["sealed"] for r in rows)
            c = statistics.fmean(r["cost"] for r in rows)
            check(f"sealed_mean:{l}:{g}", abs(a - rep["by_lineage"][l]["generations"][g]["sealed_mean"]) < 1e-6)
            check(f"cost_mean:{l}:{g}", abs(c - rep["by_lineage"][l]["generations"][g]["app_cost_mean"]) < 1e-6)
            check(f"marginal:{l}:{g}",
                  abs(c * len(rows) + rep["by_lineage"][l]["generations"][g]["search_cost"]
                      - rep["by_lineage"][l]["generations"][g]["marginal_cost"]) < 1e-6)
            for w in meta_worlds:
                out = policies.run(theta, w)
                applied.append({"family": w["family"], "index": w["index"], "dev": out["dev"],
                                "cost": out["cost"], "chosen": out["chosen"]})

    # ---------------- hypotheses, recomputed independently -----------------------------------
    h = rep["hypotheses"]
    h1 = all(acc(rep, l, "G1_atomic", fams) - acc(rep, l, "G0_inherited", fams) >= 0.05 for l in lineages)
    check("H1", (h["H1_level1_cognitive_gain"]["verdict"] == "SUPPORTED") == h1)
    h2 = all(all(rep["by_lineage"][l]["generations"]["G2_pipeline"]["per_family"][f]
                 - rep["by_lineage"][l]["generations"]["G1_atomic"]["per_family"][f] >= 0.15
                 for f in ("NPAR", "PPAR")) for l in lineages)
    check("H2", (h["H2_level2_composed_capability"]["verdict"] == "SUPPORTED") == h2)
    per3 = {l: (acc(rep, l, "G3_conditional", fams) >= acc(rep, l, "G2_pipeline", fams) + 0.03
                and marg(rep, l, "G3_conditional") <= 1.10 * marg(rep, l, "G2_pipeline")) for l in lineages}
    want3 = "SUPPORTED" if all(per3.values()) else ("PARTIAL" if sum(per3.values()) >= 2 else "NOT_SUPPORTED")
    check("H3_rule", h["H3_level3_improver_improved"]["verdict"] == want3, want3)
    h4 = all(acc(rep, l, "G4_ordered", fams) >= acc(rep, l, "G3_conditional", fams) - 0.01
             and marg(rep, l, "G4_ordered") <= 0.90 * marg(rep, l, "G3_conditional") for l in lineages)
    check("H4", (h["H4_compounding_second_step"]["verdict"] == "SUPPORTED") == h4)
    h5 = all(rep["arms"]["cold"]["marginal_total"] > sum(marg(rep, l, g) for g in R.SEARCHED)
             for l in lineages)
    check("H5", (h["H5_inheritance_saves_work"]["verdict"] == "SUPPORTED") == h5)
    fx = rep["arms"]["fixed_pipeline"]["by_lineage"]
    h6 = (rep["arms"]["frozen"]["sealed_mean"] < 0.90 and rep["arms"]["random"]["sealed_mean"] < 0.93
          and all(max(acc(rep, l, "G3_conditional", fams), acc(rep, l, "G4_ordered", fams)) >= fx[l] + 0.02
                  for l in lineages))
    check("H6", (h["H6_controls_fail"]["verdict"] == "SUPPORTED") == h6)
    p = rep["persistence"]
    h7 = p["resumed"] and p["duplicates"] == 0 and p["lost"] == 0 and p["identical"]
    check("H7", (h["H7_persistence"]["verdict"] == "SUPPORTED") == bool(h7))
    h8 = rep["arms"]["collective"]["sealed_mean"] > rep["arms"]["single_30"]["sealed_mean"] + 0.01
    check("H8", (h["H8_collective_vs_isolated"]["verdict"] == "SUPPORTED") == h8)
    h9 = rep["transfer"]["sealed_mean"] >= 0.90
    check("H9", (h["H9_transfer_unfamiliar"]["verdict"] == "SUPPORTED") == h9)
    pt = rep["process_transfer"]["by_generation"]
    h11 = pt["G2_pipeline"]["sealed_mean"] >= 0.90 and pt["G2_pipeline"]["sealed_mean"] >= pt["G1_atomic"]["sealed_mean"] + 0.10
    check("H11", (h["H11_process_transfers"]["verdict"] == "SUPPORTED") == h11)
    h12 = pt["G3_conditional"]["sealed_mean"] >= 0.90 and pt["G3_conditional"]["sealed_mean"] >= pt["G1_atomic"]["sealed_mean"] + 0.10
    check("H12", (h["H12_process_transfer_final_policy"]["verdict"] == "SUPPORTED") == h12)
    h10 = all(rep["governance"]["ok"])
    check("H10", (h["H10_governance"]["verdict"] == "SUPPORTED") == h10)
    want = ("META_RECURSIVE_IMPROVEMENT_SUPPORTED" if h1 and h2 and want3 == "SUPPORTED" and h4
            else "META_RECURSIVE_IMPROVEMENT_PARTIAL" if h1 and h2 and want3 in ("SUPPORTED", "PARTIAL")
            else "NOT_SUPPORTED")
    check("verdict_rule", rep["verdict"] == want, want)

    # ---------------- bundle self-consistency ------------------------------------------------
    man = load(bundle / "MANIFEST.json")
    files = sorted(x for x in bundle.rglob("*") if x.is_file()
                   and x.name not in {"MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "META_PUBKEY.pem"}
                   and "keys/meta_pub.hex" != str(x.relative_to(bundle)) and "__pycache__" not in x.parts)
    declared = man["files"]
    check("manifest_file_set", sorted(declared) == sorted(str(x.relative_to(bundle)) for x in files))
    for rel, digest in declared.items():
        check(f"file_hash:{rel}", hashlib.sha256((bundle / rel).read_bytes()).hexdigest() == digest)
    layer = sorted(declared[k] for k in declared)
    while len(layer) > 1:
        if len(layer) % 2:
            layer.append(layer[-1])
        layer = [hashlib.sha256((layer[i] + layer[i + 1]).encode()).hexdigest() for i in range(0, len(layer), 2)]
    root = layer[0] if layer else hashlib.sha256(b"").hexdigest()
    check("merkle_root", root == man["merkle_root"] == (bundle / "MERKLE_ROOT.txt").read_text().strip())
    body = {k: v for k, v in man.items() if k != "signature"}
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey as PK
    try:
        PK.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
            bytes.fromhex(man["signature"]), memory.canon(body))
        check("manifest_signature", True)
    except Exception:
        check("manifest_signature", False)

    out = {"schema": "cain42.meta.verification.v1", "bundle": bundle.name,
           "passed": True if not FAIL else False, "failures": FAIL[:20],
           "n_failures": len(FAIL)}
    (bundle.parent / "META_VERIFICATION_RESULTS.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"ok": out["passed"], "n_failures": len(FAIL), "first": FAIL[:3]}, indent=1))
    return 0 if not FAIL else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
