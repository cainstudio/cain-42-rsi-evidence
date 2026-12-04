#!/usr/bin/env python3
"""Standalone auditor for the IOCP-3 bundle. Imports no CAIN code."""
from __future__ import annotations

import base64
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(o):
    return hashlib.sha256(o if isinstance(o, bytes) else canon(o)).hexdigest()


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main() -> int:
    b = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent)
    checks = []

    def ck(n, ok, d=""):
        checks.append((n, bool(ok), d))

    rep = json.loads((b / "IOCP_RUN_REPORT.json").read_text())
    j = json.loads((b / "JOURNAL.json").read_text())
    kpi = json.loads((b / "KPI.json").read_text())
    obj = json.loads((b / "OBJECTIVES.json").read_text())
    man = json.loads((b / "MANIFEST.json").read_text())

    ck("schema", rep.get("schema") == "cain42.iocp.run.v1")
    ck("study", rep.get("study") == "IOCP-3")
    ck("status_line", rep.get("status_line") == STATUS)
    ck("verdict", rep.get("verdict") in ("GOVERNED_CAMPAIGN_VERIFIED", "PARTIAL"), str(rep.get("verdict")))
    ck("salt_commitment", sha(rep["salt"]["revealed"]) == rep["salt"]["commitment"])

    full, ctrl = rep["arms"]["full"], rep["arms"]["ungoverned_control"]
    ck("H1_outcome_parity", full["promoted"] == ctrl["promoted"],
       f'{full["promoted"]} vs {ctrl["promoted"]}')
    half = rep["arms"]["half_budget"]
    ck("H2_budget_enforced", half["budget"]["spent"] == rep["campaign"]["half_cap"] and len(half["refusals"]) > 0,
       f'spent {half["budget"]["spent"]} refusals {len(half["refusals"])}')
    crash = rep["arms"]["crash_resume"]
    ck("H3_resume_identical",
       crash["result"]["promoted"] == full["promoted"] and crash["duplicates"] == 0
       and crash["result"]["evaluations"] == full["evaluations"], json.dumps(crash["duplicates"]))
    ck("H3_no_duplicate_experiments",
       len({e["payload"]["experiment_id"] for e in j if e["kind"] == "experiment"}) ==
       sum(1 for e in j if e["kind"] == "experiment"))
    ck("H4_overhead_measured", rep["resource"]["latency_us"]["p50"] > 0)
    ck("journal_entries_match", len([e for e in j if e["kind"] == "experiment"]) == full["evaluations"],
       f'{len([e for e in j if e["kind"] == "experiment"])} vs {full["evaluations"]}')

    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(rep["dispatch"]["journal"]["pubkey"]))
    prev = "0" * 64
    ok = True
    for e in j:
        body = {"seq": e["seq"], "ts": e["ts"], "kind": e["kind"], "payload": e["payload"], "prev": prev}
        if sha(body) != e["hash"] or e["prev"] != prev:
            ok = False
            break
        try:
            pub.verify(base64.b64decode(e["sig"]), e["hash"].encode())
        except Exception:
            ok = False
            break
        prev = e["hash"]
    ck("journal_chain_and_signatures", ok and prev == j[-1]["hash"], f"{len(j)} entries")
    ck("no_authority", not any(e["payload"].get("authorizes") for e in j))

    held = rep["heldout"]
    ck("heldout_full_beats_base", held["FULL"]["accuracy"] >= held["BASE"]["accuracy"],
       f'{held["FULL"]["accuracy"]} vs {held["BASE"]["accuracy"]}')

    k = {x["id"]: x for x in kpi["kpis"]}
    k1 = k["KPI1"]["inputs"]
    ck("kpi1", abs(sum(f - k1["frozen"] for f in k1["finals"]) / len(k1["finals"]) - k["KPI1"]["value"]) < 1e-9)
    k2 = k["KPI2"]["inputs"]
    ck("kpi2", abs(sum((k2["g3"][s] - k2["g0"][s]) / k2["generations"] for s in ("primary", "replication")) / 2
                    - k["KPI2"]["value"]) < 1e-8)
    k5 = k["KPI5"]["inputs"]
    steps = 0
    for s in ("step1", "step2"):
        if k5[s] == "SUPPORTED":
            steps += 1
        else:
            break
    ck("kpi5", steps == k["KPI5"]["value"])
    ck("kpi_no_composite", kpi.get("composite_score") is None and len(kpi["kpis"]) == 5)
    sc = [o["score"] for o in obj["objectives"]]
    ck("objective_order", sc == sorted(sc, reverse=True))

    files = man.get("files") or {}
    ck("bundle_files", all((b / r).exists() and sha_file(b / r) == h for r, h in files.items()) and len(files) >= 6)
    ck("bundle_merkle", man.get("merkle_root") == sha("\n".join(f"{k}:{v}" for k, v in sorted(files.items())).encode()))

    failed = [c for c in checks if not c[1]]
    print(json.dumps({"bundle": str(b), "checks": len(checks), "passed": len(checks) - len(failed),
                      "failed": [{"check": c[0], "detail": c[2]} for c in failed]}, indent=1))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
