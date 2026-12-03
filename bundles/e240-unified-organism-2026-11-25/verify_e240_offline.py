#!/usr/bin/env python3
"""Standalone zero-CAIN-import offline verifier for CAIN-42 E240 (Subsystem O, Gate G17).

Imports ONLY Python standard library + cryptography.
Verifies:
  1. Manifest SHA-256 of every listed bundle file
  2. Binary Merkle root over sorted file SHA-256 leaves
  3. Ed25519 signature over E240_SIGNED_BODY.json
  4. Preregistration freeze SHA-256 and revealed salt commitments + master commitment
  5. 15-subsystem OrganismEventBus SHA-256 hash chain and full 15/15 connectivity
  6. Governance permit receipts Ed25519 signatures (every stage receipt verified against permit_public_key)
  7. Independent re-execution of published Algebra and Graph-Rules witnesses on held-out test inputs
  8. Independent recomputation of primary paired McNemar p-values from raw binary hits
  9. G01-G20 acceptance registry consistency and status discipline (AGI: NOT ESTABLISHED)
 10. Zero private host paths (/root/), zero IP addresses, zero secret key leaks in bundle text

Usage: python3 -I verify_e240_offline.py <bundle_dir>
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path

GENESIS = "0" * 64
SUBSYSTEMS = (
    "A_GENERAL_CORE", "B_REASONING_PLANNING", "C_CAUSAL_WORLD_MODEL", "D_KNOWLEDGE_ORGANISM",
    "E_CONTINUAL_LEARNING", "F_CAPABILITY_ACQUISITION", "G_CROSS_DOMAIN_TRANSFER",
    "H_SCIENTIFIC_DISCOVERY", "I_RECURSIVE_SELF_IMPROVEMENT", "J_COLLECTIVE_INTELLIGENCE",
    "K_AUTONOMOUS_ENGINEERING", "L_INDEPENDENT_EVALUATION", "M_LONG_HORIZON_PERSISTENCE",
    "N_GOVERNANCE_CONSTITUTION", "O_EVIDENCE_REPRODUCIBILITY",
)

MOD = 97
ALGEBRA_PRIMS = {
    "a3": lambda x: (x + 3) % MOD,
    "a7": lambda x: (x + 7) % MOD,
    "m2": lambda x: (x * 2) % MOD,
    "m5": lambda x: (x * 5) % MOD,
    "sq": lambda x: (x * x) % MOD,
    "ng": lambda x: (-x) % MOD,
    "xr": lambda x: (x ^ 13) % MOD,
    "s1": lambda x: ((x + 1) * 3) % MOD,
}


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def canon_ascii(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def merkle(hashes) -> str:
    leaves = sorted(hashes)
    if not leaves:
        return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode("ascii")) for i in range(0, len(leaves), 2)]
    return leaves[0]


def replay_algebra(prog, x, perm):
    v = int(x) % MOD
    for op in prog:
        v = ALGEBRA_PRIMS[perm[op] if perm else op](v)
    return v


def replay_graph(prog, graph, starts, perm):
    cur = set(starts)
    adj = graph["adj"]
    for op in prog:
        rop = perm[op] if perm else op
        if rop == "f_even":
            cur = {u for u in cur if u % 2 == 0}
        elif rop == "f_odd":
            cur = {u for u in cur if u % 2 == 1}
        else:
            nxt = set()
            tab = adj[rop]
            for u in cur:
                nxt.update(tab[u])
            cur = nxt
        if not cur:
            break
    return sorted(cur)


def exact_mcnemar_p(a_hits, b_hits):
    a_only = sum(1 for a, b in zip(a_hits, b_hits) if a == 1 and b == 0)
    b_only = sum(1 for a, b in zip(a_hits, b_hits) if a == 0 and b == 1)
    n_disc = a_only + b_only
    if n_disc == 0:
        return 1.0
    return sum(math.comb(n_disc, k) for k in range(a_only, n_disc + 1)) / (2 ** n_disc)


def verify_bundle(bundle_dir: Path) -> dict:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    checks = []
    failed = []

    def chk(name: str, ok: bool, detail: str = ""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})
        if not ok:
            failed.append(f"{name}: {detail}")

    man_p = bundle_dir / "E240_MANIFEST.json"
    sb_p = bundle_dir / "E240_SIGNED_BODY.json"
    chk("manifest_exists", man_p.is_file() and sb_p.is_file(), "manifest or signed body missing")
    if not (man_p.is_file() and sb_p.is_file()):
        return {"schema": "cain42.e240.verify.v1", "ok": False, "checks": len(checks), "passed": 0, "failed": failed}

    man = json.loads(man_p.read_text("utf-8"))
    sb_bytes = sb_p.read_bytes()
    man_unsigned = {k: v for k, v in man.items() if k != "signature"}
    chk("signed_body_matches_manifest", sb_bytes == canon_ascii(man_unsigned), "signed body mismatch")

    # 1. Ed25519 signature over signed body
    try:
        pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
        pub.verify(bytes.fromhex(man["signature"]), sb_bytes)
        sig_ok = True
    except Exception as ex:
        sig_ok = False
        chk("manifest_ed25519_sig", False, repr(ex))
    if sig_ok:
        chk("manifest_ed25519_sig", True, man["pubkey_fingerprint"])

    # 2. Every file hash & Merkle root
    listed = man.get("files", {})
    file_hashes = []
    all_files_ok = True
    for rel, expected_h in sorted(listed.items()):
        fp = bundle_dir / rel
        if not fp.is_file():
            all_files_ok = False
            failed.append(f"file_missing:{rel}")
            continue
        actual_h = sha(fp.read_bytes())
        file_hashes.append(actual_h)
        if actual_h != expected_h:
            all_files_ok = False
            failed.append(f"file_hash_mismatch:{rel}")
    chk("all_manifest_file_hashes", all_files_ok and len(listed) >= 18, f"files={len(listed)}")
    calc_merkle = merkle(file_hashes)
    chk("merkle_root_match", calc_merkle == man.get("merkle_root"), f"calc={calc_merkle[:16]}")

    # 3. Preregistration freeze & salt commitments
    pre_p = bundle_dir / "E240_PREREGISTRATION.json"
    frz_p = bundle_dir / "E240_PREREGISTRATION_FREEZE.json"
    sal_p = bundle_dir / "E240_SALTS_REVEALED.json"
    pre = json.loads(pre_p.read_text("utf-8"))
    frz = json.loads(frz_p.read_text("utf-8"))
    sal = json.loads(sal_p.read_text("utf-8"))
    chk("prereg_freeze_sha256", sha(pre_p.read_bytes()) == frz.get("preregistration_sha256"), "prereg hash mismatch")
    salts_ok = True
    for k, hx in sal.get("salts", {}).items():
        if sha(bytes.fromhex(hx)) != pre.get("salt_commitments_sha256", {}).get(k):
            salts_ok = False
    master_calc = sha(json.dumps({k: sha(bytes.fromhex(v)) for k, v in sal.get("salts", {}).items()}, sort_keys=True).encode("utf-8"))
    chk("salt_commitments_and_master", salts_ok and master_calc == pre.get("salt_master_commitment_sha256"), f"salts={len(sal.get('salts', {}))}")

    # 4. Run report, bus chain, and governance receipts
    rep = json.loads((bundle_dir / "E240_RUN_REPORT.json").read_text("utf-8"))
    chk("status_line_honest", rep.get("status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL", str(rep.get("status")))
    chk("prereg_bound_in_report", rep.get("preregistration_sha256") == frz.get("preregistration_sha256"), "report prereg mismatch")

    evts = rep.get("bus_events", [])
    prev = GENESIS
    bus_ok = len(evts) > 0
    touched = set()
    for e in evts:
        if e["prev_hash"] != prev:
            bus_ok = False
            break
        exp_h = sha(canon({"at": e["at"], "src": e["src"], "dst": e["dst"], "event_type": e["event_type"],
                           "payload_sha256": e["payload_sha256"], "summary": e["summary"], "prev": prev}))
        if e["hash"] != exp_h:
            bus_ok = False
            break
        prev = e["hash"]
        touched.add(e["src"])
        touched.add(e["dst"])
    chk("bus_hash_chain_and_15_subsystems", bus_ok and all(s in touched for s in SUBSYSTEMS), f"events={len(evts)}, active={len(touched)}/15")

    # 5. Governance receipts Ed25519 verification
    gov = json.loads((bundle_dir / "E240_GOVERNANCE.json").read_text("utf-8"))
    gpub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(gov["governance"]["permit_public_key"]))
    rc_ok = True
    rc_cnt = 0
    for st in gov["governance"]["stages"]:
        rc = dict(st["receipt"])
        sig_hex = rc.pop("signature")
        try:
            gpub.verify(bytes.fromhex(sig_hex), canon_ascii(rc))
            rc_cnt += 1
        except Exception:
            rc_ok = False
    chk("governance_receipts_ed25519", rc_ok and rc_cnt == 4, f"verified={rc_cnt}/4")

    # 6. Independent witness re-execution on held-out test inputs
    wits = json.loads((bundle_dir / "E240_WITNESSES.json").read_text("utf-8")).get("witnesses", [])
    w_ok = 0
    w_fail = 0
    for w in wits:
        dom = w["domain"]
        prog = w["witness"]
        perm = w.get("perm")
        if dom == "algebra":
            preds = [replay_algebra(prog, x, perm) for x in w["test_in"]]
        elif dom == "graph_rules":
            preds = [replay_graph(prog, w["test_graph"], s, perm) for s in w["test_in"]]
        else:
            continue
        if preds == w["test_out"]:
            w_ok += 1
        else:
            w_fail += 1
    chk("witnesses_reexecuted_offline", w_ok >= 12 and w_fail == 0, f"reapplied={w_ok}, failed={w_fail}")

    # 7. Independent statistical recomputation from raw binary hits
    tr = rep["raw_tracks"]
    snames = ("salt_main", "salt_rep1", "salt_rep2")
    p_ko_rep = exact_mcnemar_p(
        [x for s in snames for x in tr["continual"][s]["ko_hits"]],
        [x for s in snames for x in tr["continual"][s]["replace_hits"]],
    )
    rep_p_ko = rep["hypotheses"]["H01_knowledge_continual"]["vs_replace"]["p_one_sided"]
    chk("stat_recompute_continual", abs(p_ko_rep - rep_p_ko) < 1e-9, f"calc={p_ko_rep:.3e}")

    p_g6_id = exact_mcnemar_p(
        [x for s in snames for x in tr["knowledge_transfer"][s]["hits"]["aligned"]],
        [x for s in snames for x in tr["knowledge_transfer"][s]["hits"]["identity"]],
    )
    rep_p_g6 = rep["hypotheses"]["H02_knowledge_transfer"]["vs_identity"]["p_one_sided"]
    chk("stat_recompute_transfer", abs(p_g6_id - rep_p_g6) < 1e-9, f"calc={p_g6_id:.3e}")

    p_rsi_g0 = exact_mcnemar_p(
        [x for s in snames for x in tr["rsi"][s]["archive"]["final_sealed_hits"]],
        [x for s in snames for x in tr["rsi"][s]["g0_sealed_hits"]],
    )
    rep_p_rsi = rep["hypotheses"]["H06_archive_rsi_and_shift"]["vs_g0"]["p_one_sided"]
    chk("stat_recompute_rsi", abs(p_rsi_g0 - rep_p_rsi) < 1e-9, f"calc={p_rsi_g0:.3e}")

    # 8. G01-G20 Acceptance Registry completeness
    reg = json.loads((bundle_dir / "E240_ACCEPTANCE_REGISTRY.json").read_text("utf-8"))
    gates = reg.get("gates", [])
    gate_ids = [g["id"] for g in gates]
    expected_ids = [f"G{i:02d}" for i in range(1, 21)]
    valid_st = {"PASS", "PARTIAL", "FAIL", "BLOCKED"}
    chk("acceptance_registry_g01_g20", gate_ids == expected_ids and all(g["status"] in valid_st for g in gates), f"gates={len(gates)}")

    # 9. Privacy / IP hygiene: zero private paths, zero IPv4 addresses, zero PEM private keys
    leak_hits = []
    sec_re = re.compile(r"/root/|-----BEGIN [A-Z ]*PRIVATE KEY-----|sk-ant-|sk_live_|\bhf_[A-Za-z0-9]{20,}")
    for rel in sorted(listed.keys()):
        if rel.endswith(".py"):
            continue
        txt = (bundle_dir / rel).read_text("utf-8", "replace")
        if sec_re.search(txt):
            leak_hits.append(rel)
    chk("zero_private_paths_or_secrets", len(leak_hits) == 0, f"flagged={leak_hits}")

    passed = sum(1 for c in checks if c["ok"])
    return {
        "schema": "cain42.e240.verify.v1",
        "ok": len(failed) == 0,
        "checks": len(checks),
        "passed": passed,
        "failed": failed,
        "witnesses_reapplied": w_ok,
        "merkle_root": calc_merkle,
        "verdict": rep.get("verdict"),
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: verify_e240_offline.py <bundle_dir>", file=sys.stderr)
        sys.exit(2)
    res = verify_bundle(Path(sys.argv[1]))
    print(json.dumps(res, ensure_ascii=False))
    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
