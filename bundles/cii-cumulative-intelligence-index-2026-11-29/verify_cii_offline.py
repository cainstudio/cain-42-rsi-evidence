#!/usr/bin/env python3
"""CII — standalone verifier (imports no CAIN code).

Usage:  python3 verify_cii_offline.py [bundle_dir]

Verifies, from the shipped record only:
  * the bundle manifest signature against a pinned Ed25519 key, and every declared file hash
  * the Merkle root, recomputed from those hashes
  * the preregistration signature and the freeze hashes
  * every frozen hypothesis, re-derived from the shipped rows (not read from the report)
  * the verdict, re-derived from the frozen rule
  * the capability-registry state of every capability, re-derived from the frozen state rule
  * the composition arithmetic and the reconciliation counts
  * that the status line is present and that no model was called

It is record-level: it does not re-run the sixteen cited study auditors. Use
`--recheck SOME/artifacts/dir` (repo-side) to additionally re-run those auditors.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from itertools import combinations
from pathlib import Path

PINNED_PUBKEY = "4f72e676f10fdd96dc6900eb9254e293a3fcb8acb8562f9e9fae0e370b75bf1c"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
STATE_ORDER = ["PROPOSED", "EXPERIMENTAL", "VERIFIED", "REUSABLE", "COMPOSABLE", "TRANSFER_TESTED"]

checks = []


def ck(name, ok, detail=""):
    checks.append((name, bool(ok), detail))


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def merkle(hashes):
    l = sorted(hashes)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def verify_sig(pubhex, msg, sighex):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubhex)).verify(bytes.fromhex(sighex), msg)
        return True
    except Exception:
        return False


def recompute_transfer(registry):
    out = []
    inst = registry["instantiations"]
    for c in registry["capabilities"]:
        if c["state"] in ("PROPOSED", "EXPERIMENTAL"):
            continue
        if any(e.get("supported") and e.get("transfer_tested") and e["study"] in c["supported_studies"] for e in inst):
            out.append(c["id"])
    return out


def recompute_states(registry):
    inst = registry["instantiations"]
    states = {}
    for c in registry["capabilities"]:
        cid = c["id"]
        hits = [e for e in inst if e.get("resolved") and (e["primary"] == cid or cid in (e.get("secondary") or []))]
        sup = [e for e in hits if e["supported"]]
        sup_primary = [e for e in sup if e["primary"] == cid]
        st = "PROPOSED"
        if sup:
            st = "EXPERIMENTAL"
        if sup_primary:
            st = "VERIFIED"
        if st == "VERIFIED" and len({e["study"] for e in sup}) >= 2:
            st = "REUSABLE"
        if st in ("VERIFIED", "REUSABLE"):
            for e in sup:
                if not e.get("composition_arm") or not (e.get("controls") or {}).get("equal_resource"):
                    continue
                others = [e["primary"]] + list(e.get("secondary") or [])
                if any(o != cid for o in others):
                    st = "COMPOSABLE"
                    break
        if st in ("VERIFIED", "REUSABLE", "COMPOSABLE") and any(e.get("transfer_tested") for e in sup):
            st = "TRANSFER_TESTED"
        states[cid] = st
    return states


def main(argv):
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent
    j = lambda n: json.loads((root / n).read_text())
    man = j("MANIFEST.json")
    report = j("CII_RUN_REPORT.json")
    index = j("CANONICAL_EVIDENCE_INDEX.json")
    baseline = j("PROTECTED_BASELINE.json")
    registry = j("CAPABILITY_REGISTRY.json")
    comp = j("COMPOSITION_MATRIX.json")
    rec = j("SURFACE_RECONCILIATION.json")
    prereg = j("CII_PREREGISTRATION.json")
    freeze = j("CII_PREREGISTRATION_FREEZE.json")
    cmap = j("CAPABILITY_MAP.json")
    rows = index["rows"]

    # --- integrity -------------------------------------------------------
    body = {k: man[k] for k in man if k != "signature"}
    ck("manifest.pubkey pinned", man.get("pubkey_ed25519") == PINNED_PUBKEY, man.get("pubkey_ed25519", ""))
    ck("manifest signature", verify_sig(PINNED_PUBKEY, canon(body), man.get("signature", "")), "")
    declared = man["files"]
    missing = [n for n in declared if not (root / n).exists()]
    ck("declared files present", not missing, f"missing={missing}")
    actual = sorted(p.name for p in root.iterdir() if p.is_file())
    meta = {"MERKLE_ROOT.txt", "MANIFEST.json", "CII_SIGNED_BODY.json", "PUBLICATION.json",
            "CII_OMEGA_SEAL.json"}
    undeclared = [n for n in actual if n not in declared and n not in meta]
    ck("no undeclared files", not undeclared, f"undeclared={undeclared}")
    bad = [n for n in declared if (root / n).exists() and sha((root / n).read_bytes()) != declared[n]]
    ck("every declared hash", not bad, f"bad={bad}")
    recomputed = merkle([declared[n] for n in declared])
    ck("merkle root recomputed", recomputed == man.get("merkle_root") ==
       (root / "MERKLE_ROOT.txt").read_text().strip(), recomputed[:16])

    # --- preregistration -------------------------------------------------
    pbody = {k: prereg[k] for k in prereg if k not in ("signature", "pubkey_ed25519")}
    ck("prereg signature", verify_sig(PINNED_PUBKEY, canon(pbody), prereg.get("signature", "")), "")
    ck("freeze binds prereg", freeze["preregistration_sha256"] == sha((root / "CII_PREREGISTRATION.json").read_bytes()), "")
    ck("freeze binds map", freeze["capability_map_sha256"] == sha((root / "CAPABILITY_MAP.json").read_bytes()), "")
    ck("freeze engine hashes recorded", len(freeze.get("engine", {})) == 7, str(len(freeze.get("engine", {}))))

    # --- H1 --------------------------------------------------------------
    ids = [r["canonical_id"] for r in rows]
    h1 = len(ids) == len(set(ids)) and all(any(r["sources"].values()) for r in rows)
    ck("H1 index complete", h1 and len(ids) == report["headline"]["canonical_rows"],
       f"{len(ids)} rows / {len(set(ids))} unique")

    # --- H2 --------------------------------------------------------------
    seal_rows = [r for r in rows if r["sources"]["seal"]]
    numbered = [r for r in seal_rows if (r.get("seal") or {}).get("number") is not None]
    resolved = [r for r in numbered if r.get("seal_index_present") and r.get("seal_root_matches_index")]
    mism = [r for r in numbered if r.get("seal_root_matches_index") is False]
    pct = 100.0 * len(resolved) / len(numbered) if numbered else 0.0
    h2 = pct >= 95.0 and not mism
    ck("H2 seal integrity", h2, f"{len(resolved)}/{len(numbered)} = {pct:.2f}%, mismatches={len(mism)}")

    # --- H3 --------------------------------------------------------------
    shared = max(1, rec["counts"]["keys_on_multiple_surfaces"])
    dis = rec["counts"]["verdict_or_seal_disagreements"]
    vdis = rec["counts"].get("verdict_disagreements", 0)
    comps = j("CII_SURFACE_COMPARISONS.json")["comparisons"]
    c_shared = len(comps)
    c_dis = sum(1 for c in comps if not (c["verdict_agreement"] and c["seal_agreement"]))
    c_vdis = sum(1 for c in comps if not c["verdict_agreement"])
    ck("reconciliation counts re-derived", (c_shared, c_dis, c_vdis) == (shared, dis, vdis),
       f"record {(shared, dis, vdis)} vs derived {(c_shared, c_dis, c_vdis)}")
    stale = [c["id"] for c in comps if c["id"] == "e204" and not c["seal_agreement"]]
    ck("stale mirror preserved", bool(stale), str(stale))
    h3 = vdis == 0 and 100.0 * dis / shared <= 1.0
    ck("H3 surface convergence", h3 and (c_shared, c_dis) == (shared, dis),
       f"{dis}/{shared} ({100.0*dis/shared:.2f}%), verdict disagreements={vdis}")

    # --- H4 --------------------------------------------------------------
    core = baseline["core"]
    ok = [s for s, r in core.items() if r.get("recertified") and r.get("merkle_matches_seal") is not False]
    h4 = len(ok) >= 12 and baseline["recertified_count"] == len(ok)
    ck("H4 baseline reproduces", h4, f"{len(ok)}/{len(core)}")
    ck("H4 clean copies", all(r.get("clean_copy") for r in core.values()), "")

    # --- H5 --------------------------------------------------------------
    states = recompute_states(registry)
    v = sum(1 for s in states.values() if s not in ("PROPOSED", "EXPERIMENTAL"))
    h5 = v >= 8 and v == registry["verified_or_better"]
    ck("H5 capability verified", h5, f"{v}/16")
    ck("registry states derive from rule", states == {c["id"]: c["state"] for c in registry["capabilities"]}, "")

    # --- H6 --------------------------------------------------------------
    verified = [cid for cid, s in states.items() if s not in ("PROPOSED", "EXPERIMENTAL")]
    possible = len(list(combinations(sorted(verified), 2)))
    mc = comp["measured_coverage_pct"] or 0.0
    measured_pairs = [p for p in comp["pairs"] if p["equal_resource_measured"]]
    h6 = (possible == comp["possible_pairs"] and mc >= 25.0
          and len(measured_pairs) == comp["measured_pairs"])
    ck("H6 composition coverage", h6, f"{comp['measured_pairs']}/{possible} = {mc}%")

    # --- H7 --------------------------------------------------------------
    tr = recompute_transfer(registry)
    rate = 100.0 * len(tr) / max(1, v)
    h7 = rate >= 25.0
    ck("H7 transfer coverage", h7, f"{len(tr)}/{v} = {rate:.1f}% {tr}")

    # --- H8 --------------------------------------------------------------
    second = [e for e in registry["instantiations"] if e.get("supported") and e.get("generation") == "second_order"]
    h8 = bool(second)
    ck("H8 second-order count", len(second) == report["headline"]["second_order_studies"],
       f"{len(second)} second-order studies -> " + ("SUPPORTED" if h8 else "NOT_SUPPORTED"))

    # --- verdict ---------------------------------------------------------
    preds = {
        "H1_canonical_index_complete": h1,
        "H2_seal_index_integrity": h2,
        "H3_surface_convergence": h3,
        "H4_protected_baseline_reproduces": h4,
        "H5_capability_verified": h5,
        "H6_composition_coverage": h6,
        "H7_transfer_coverage": h7,
        "H8_second_order_compounding": h8,
    }
    infra = all(preds[k] for k in prereg["verdict_rule"]["infrastructure"])
    sci = all(preds[k] for k in prereg["verdict_rule"]["science"])
    expect = ("CUMULATIVE_ARCHITECTURE_VERIFIED" if infra and sci else
              "CUMULATIVE_INFRASTRUCTURE_VERIFIED_SCIENCE_PARTIAL" if infra else "NOT_SUPPORTED")
    ck("verdict re-derived", report["verdict"] == expect, f"{report['verdict']} vs {expect}")
    for k, okv in preds.items():
        ck(f"{k} matches record", report["hypotheses"][k]["verdict"] == ("SUPPORTED" if okv else "NOT_SUPPORTED"),
           report["hypotheses"][k]["verdict"])

    # --- consistency -----------------------------------------------------
    ck("reconciliation arithmetic", rec["counts"]["seal_rows_with_number"] == len(numbered) and
       round(100.0 * len(resolved) / len(numbered), 2) == rec["seal_index_resolution_pct"], "")
    ck("no model calls", report["headline"].get("model_calls") == 0 and
       baseline["environment"].get("model_calls") == 0 and prereg["design"].get("model_calls") == 0, "")
    ck("status line", report["status"] == STATUS and index["status"] == STATUS, "")
    ck("map scope recorded", len(cmap["core"]) == 16 and len(cmap["extended"]) == 19,
       f"{len(cmap['core'])} core / {len(cmap['extended'])} extended")
    corr = j("CII_ANALYSIS_CORRECTION.json")
    ck("prereg typo corrected", corr.get("prereg_typo_actual_extended") == 19, "")

    failed = [c for c in checks if not c[1]]
    for name, okv, detail in checks:
        print(("PASS " if okv else "FAIL ") + name + (f" · {detail}" if detail else ""))
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed")
    if failed:
        print("FAILED: " + ", ".join(n for n, _, _ in failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
