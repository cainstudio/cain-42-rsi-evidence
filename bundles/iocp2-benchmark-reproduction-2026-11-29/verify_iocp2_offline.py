#!/usr/bin/env python3
"""Standalone auditor for the IOCP-2 bundle. Imports no CAIN code."""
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
    ck("study", rep.get("study") == "IOCP-2")
    ck("status_line", rep.get("status_line") == STATUS)
    ck("verdict", rep.get("verdict") in ("OPERATIONAL_BENCHMARK_REPRODUCTION_VERIFIED", "PARTIAL"))

    salts = rep["salts"]["revealed"]
    ck("salt_commitment", [sha(s) for s in salts] == rep["salts"]["commitment"])

    caps = rep["capabilities"]
    ck("four_operational", len(caps) == 4)
    ck("evidence_bound", all(c.get("evidence_sha256") and c.get("seal") for c in caps))

    rows = rep["tasks"]
    ck("parity_all", all(r["parity"] for r in rows) and all(r["offline_answer"] == r["dispatched_answer"] for r in rows),
       f"{len(rows)} rows")
    acx = [r for r in rows if r["capability_id"] == "acx.surface_invariant"]
    ck("benchmark_rows", len(acx) == 2040, str(len(acx)))
    acc = sum(1 for r in acx if r["correct"]) / len(acx)
    ck("benchmark_reproduced", abs(round(acc, 6) - round(rep["benchmark"]["sealed_acx"], 6)) < 1e-9,
       f"{acc:.6f} vs {rep['benchmark']['sealed_acx']}")
    iop = [r for r in rows if r["capability_id"] == "iop.parity_support"]
    ck("fourth_capability", len(iop) == 18 and all(r["correct"] for r in iop), f"{len(iop)} tasks")

    inj = rep["injected"]
    ck("injections", len(inj) == 15 and all(x["effects"] == 0 and x["outcome"] != "LEAKED" for x in inj),
       str(sorted({x["outcome"] for x in inj})))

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
    ck("journal_reopen", rep["journal"]["reopen"]["ok"] is True and
       rep["journal"]["reopen"]["entries"] == rep["journal"]["entries"] and len(j) >= rep["journal"]["entries"])
    ck("no_authority", not any(e["payload"].get("authorizes") for e in j))

    k = {x["id"]: x for x in kpi["kpis"]}
    k1 = k["KPI1"]["inputs"]
    ck("kpi1", abs(sum(f - k1["frozen"] for f in k1["finals"]) / len(k1["finals"]) - k["KPI1"]["value"]) < 1e-9)
    k2 = k["KPI2"]["inputs"]
    ck("kpi2", abs(sum((k2["g3"][s] - k2["g0"][s]) / k2["generations"] for s in ("primary", "replication")) / 2
                    - k["KPI2"]["value"]) < 1e-8)
    k3 = k["KPI3"]["inputs"]
    ck("kpi3", abs(k3["imported"] / k3["declared"] - k["KPI3"]["value"]) < 1e-9)
    k4 = k["KPI4"]["inputs"]
    ck("kpi4", abs(k4["transfer_sealed"] - k4["transfer_baseline"] - k["KPI4"]["value"]) < 1e-9)
    k5 = k["KPI5"]["inputs"]
    steps = 0
    for s in ("step1", "step2"):
        if k5[s] == "SUPPORTED":
            steps += 1
        else:
            break
    ck("kpi5", steps == k["KPI5"]["value"])
    ck("kpi_five", len(kpi["kpis"]) == 5 and kpi.get("composite_score") is None)
    ck("kpi_provenance", all(p.get("sha256") for x in kpi["kpis"] for p in x["provenance"]))

    w = obj["ranking_policy"]["weights"]

    def ease(v):
        return 1.0 - (min(max(v, 1), 5) - 1) / 4.0

    ok_scores = all(
        round(w["impact"] * o["impact"] + w["information"] * o["information"] + w["transfer"] * o["transfer"]
              + w["cost_ease"] * ease(o["cost"]) + w["risk_ease"] * ease(o["risk"]), 6) == o["score"]
        for o in obj["objectives"])
    ck("objective_scores", ok_scores)
    sc = [o["score"] for o in obj["objectives"]]
    ck("objective_order", sc == sorted(sc, reverse=True))

    files = man.get("files") or {}
    ck("bundle_files", all((b / r).exists() and sha_file(b / r) == h for r, h in files.items()) and len(files) >= 6)
    ck("bundle_merkle", man.get("merkle_root") == sha("\n".join(f"{k}:{v}" for k, v in sorted(files.items())).encode()))

    failed = [c for c in checks if not c[1]]
    print(json.dumps({"bundle": str(b), "status_line": STATUS, "checks": len(checks),
                      "passed": len(checks) - len(failed),
                      "failed": [{"check": c[0], "detail": c[2]} for c in failed]}, indent=1))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
