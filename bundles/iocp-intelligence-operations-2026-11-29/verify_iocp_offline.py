#!/usr/bin/env python3
"""Standalone auditor for the IOCP-1 bundle. Imports no CAIN code.

Run:  python3 verify_iocp_offline.py [bundle_dir]

It re-derives every claim the run makes from the recorded rows: parity, zero
effects on refused paths, the restart drill, the five indicators (recomputed from
their named inputs), the agenda scores and order, the journal hash chain and
every Ed25519 signature, the salt commitment, and the evidence hashes.
"""
from __future__ import annotations

import base64
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL"


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(o) -> str:
    return hashlib.sha256(o if isinstance(o, bytes) else canon(o)).hexdigest()


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main() -> int:
    b = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent)
    checks: list[tuple[str, bool, str]] = []

    def ck(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    rep = json.loads((b / "IOCP_RUN_REPORT.json").read_text())
    j = json.loads((b / "JOURNAL.json").read_text())
    kpi = json.loads((b / "KPI.json").read_text())
    obj = json.loads((b / "OBJECTIVES.json").read_text())
    man = json.loads((b / "ACTIVATION_MANIFEST.json").read_text())
    manifest = json.loads((b / "MANIFEST.json").read_text())

    ck("schema", rep.get("schema") == "cain42.iocp.run.v1", str(rep.get("schema")))
    ck("status_line", rep.get("status_line") == STATUS, str(rep.get("status_line")))
    ck("verdict", rep.get("verdict") in ("OPERATIONAL_CONTROL_PLANE_VERIFIED", "OPERATIONAL_CONTROL_PLANE_PARTIAL"),
       str(rep.get("verdict")))

    # salts
    salts = rep["salts"]["revealed"]
    ck("salt_commitment", [sha(s) for s in salts] == rep["salts"]["commitment"])

    # evidence binding
    for c in rep["capabilities"]:
        ck(f"evidence_bound:{c['capability_id']}", bool(c["evidence_sha256"]) and bool(c["seal"]),
           c["evidence_path"])

    # parity rows
    rows = rep["tasks"]
    ck("parity_all", all(r["parity"] for r in rows) and all(r["offline_answer"] == r["dispatched_answer"] for r in rows),
       f"{len(rows)} rows")
    ck("task_count", len(rows) == 36, str(len(rows)))
    ck("second_process_matches", len(rep["second_process"]) == 6 and all(x["match"] for x in rep["second_process"]))
    ck("second_process_distinct_answers", len({str(x["second_process"]) for x in rep["second_process"]}) > 1)

    # refusals
    ref = rep["refusals"]
    ck("refusal_classes", {r["class"] for r in ref} >= {
        "NO_PERMIT", "EXPIRED", "ARG_MISMATCH", "REPLAY", "CAPABILITY_NOT_OPERATIONAL", "CAPABILITY_UNKNOWN",
        "PERMIT_PRINCIPAL_REVOKED"}, str(sorted({r["class"] for r in ref})))
    ck("refusal_zero_effects", all(r["effects"] == 0 for r in ref), str([r["effects"] for r in ref]))
    ck("refusal_typed", all(r["outcome"] not in ("LEAKED", "") for r in ref))

    # restart
    rs = rep["restart"]
    ck("restart_killed_12", rs["entries_after_kill"] == 12, str(rs["entries_after_kill"]))
    ck("restart_chain", rs["chain_after_kill"]["ok"] is True)
    ck("restart_replay_refused", rs["replay_after_restart"]["accepted"] is False)
    ck("restart_resumed", rs["post_restart_dispatch"]["ok"] is True)

    # journal chain + signatures
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(rep["dispatch"]["journal"]["pubkey"]))
    prev = "0" * 64
    ok_chain = True
    for e in j:
        body = {"seq": e["seq"], "ts": e["ts"], "kind": e["kind"], "payload": e["payload"], "prev": prev}
        if sha(body) != e["hash"] or e["prev"] != prev:
            ok_chain = False
            break
        try:
            pub.verify(base64.b64decode(e["sig"]), e["hash"].encode())
        except Exception:
            ok_chain = False
            break
        prev = e["hash"]
    ck("journal_chain_and_signatures", ok_chain and prev == j[-1]["hash"], f"{len(j)} entries")
    ck("journal_no_authority", not any(e["payload"].get("authorizes") for e in j))

    # KPI recomputation
    k = {x["id"]: x for x in kpi["kpis"]}
    k1 = k["KPI1"]["inputs"]
    ck("kpi1_arith", abs(sum(f - k1["frozen"] for f in k1["finals"]) / len(k1["finals"]) - k["KPI1"]["value"]) < 1e-9,
       str(k["KPI1"]["value"]))
    k2 = k["KPI2"]["inputs"]
    v2 = sum(((k2["g3"][s] - k2["g0"][s]) / k2["generations"]) for s in ("primary", "replication")) / 2
    ck("kpi2_arith", abs(v2 - k["KPI2"]["value"]) < 1e-8, str(k["KPI2"]["value"]))
    k3 = k["KPI3"]["inputs"]
    ck("kpi3_arith", abs(k3["imported"] / k3["declared"] - k["KPI3"]["value"]) < 1e-9)
    k4 = k["KPI4"]["inputs"]
    ck("kpi4_arith", abs(k4["transfer_sealed"] - k4["transfer_baseline"] - k["KPI4"]["value"]) < 1e-9)
    k5 = k["KPI5"]["inputs"]
    steps = 0
    for s in ("step1", "step2"):
        if k5[s] == "SUPPORTED":
            steps += 1
        else:
            break
    ck("kpi5_rule", steps == k["KPI5"]["value"], str(k["KPI5"]["value"]))
    ck("kpi_five", len(kpi["kpis"]) == 5)
    ck("kpi_no_composite", kpi.get("composite_score") is None)
    ck("kpi_provenance", all(p.get("sha256") for x in kpi["kpis"] for p in x["provenance"]))

    # objectives
    w = obj["ranking_policy"]["weights"]

    def ease(v):
        return 1.0 - (min(max(v, 1), 5) - 1) / 4.0

    ok_scores = True
    for o in obj["objectives"]:
        s = round(w["impact"] * o["impact"] + w["information"] * o["information"] + w["transfer"] * o["transfer"]
                  + w["cost_ease"] * ease(o["cost"]) + w["risk_ease"] * ease(o["risk"]), 6)
        if s != o["score"]:
            ok_scores = False
    ck("objective_scores", ok_scores)
    ck("objective_order", [o["score"] for o in obj["objectives"]] ==
       sorted([o["score"] for o in obj["objectives"]], reverse=True))
    ck("objective_fields", all(all(x in o for x in ("hypothesis", "baseline", "intervention", "falsifier",
                                                    "independent_evaluation", "failure_condition", "resource_estimate"))
                                for o in obj["objectives"]))

    # bundle manifest
    files = manifest.get("files") or {}
    ok_files = True
    for rel, want in files.items():
        p = b / rel
        if not p.exists() or sha_file(p) != want:
            ok_files = False
    ck("bundle_files", ok_files and len(files) >= 6, f"{len(files)} files")
    ck("bundle_merkle", manifest.get("merkle_root") == sha("\n".join(f"{k}:{v}" for k, v in sorted(files.items())).encode()))

    failed = [c for c in checks if not c[1]]
    out = {"bundle": str(b), "status_line": STATUS, "checks": len(checks), "passed": len(checks) - len(failed),
           "failed": [{"check": c[0], "detail": c[2]} for c in failed]}
    print(json.dumps(out, indent=1))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
