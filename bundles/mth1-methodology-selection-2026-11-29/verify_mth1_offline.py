#!/usr/bin/env python3
"""Standalone auditor for the MTH-1 bundle. Imports no CAIN code."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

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

    rep = json.loads((b / "MTH_RUN_REPORT.json").read_text())
    kpi = json.loads((b / "KPI.json").read_text())
    obj = json.loads((b / "OBJECTIVES.json").read_text())
    man = json.loads((b / "MANIFEST.json").read_text())
    ck("schema", rep.get("schema") == "cain42.iocp.run.v1")
    ck("study", rep.get("study") == "MTH-1")
    ck("status_line", rep.get("status_line") == STATUS)
    ck("verdict", str(rep.get("verdict", "")).startswith("METHODOLOGY_IMPROVEMENT_") or rep.get("verdict") == "PARTIAL",
       str(rep.get("verdict")))

    close = rep["per_salt"]["close"]
    dom = rep["per_salt"]["dominant"]
    for s, v in close.items():
        ds = [x["delta_heldout"] for x in v["per_seed"]]
        ck(f"mean_delta:{s}", abs(sum(ds) / len(ds) - v["mean_delta"]) < 5e-6, str(v["mean_delta"]))
        ck(f"wins:{s}", sum(1 for d in ds if d > 0) == v["wins"])
        ck(f"losses:{s}", sum(1 for d in ds if d < 0) == v["losses"])
        eu = [x["estimate_error"]["uniform"] for x in v["per_seed"]]
        eh = [x["estimate_error"]["halving"] for x in v["per_seed"]]
        ck(f"estimate_error:{s}",
           abs(sum(eu) / len(eu) - v["mean_estimate_error"]["uniform"]) < 2e-6
           and abs(sum(eh) / len(eh) - v["mean_estimate_error"]["halving"]) < 2e-6)
        for x in v["per_seed"]:
            ck(f"delta_consistent:{s}:{x['seed']}",
               abs((x["halving"]["heldout"] - x["uniform"]["heldout"]) - x["delta_heldout"]) < 1e-9)
    for s, v in dom.items():
        ck(f"dominant_ceiling:{s}", all(x["delta_heldout"] == 0 for x in v["per_seed"]))
    ck("parity", rep["hypotheses"]["M4_governed_parity"]["pass"] and rep["hypotheses"]["M4_governed_parity"]["detail"]["parity"] == 40)

    k = {x["id"]: x for x in kpi["kpis"]}
    k1 = k["KPI1"]["inputs"]
    ck("kpi1", abs(sum(f - k1["frozen"] for f in k1["finals"]) / len(k1["finals"]) - k["KPI1"]["value"]) < 1e-9)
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
    ck("bundle_files", all((b / r).exists() and sha_file(b / r) == h for r, h in files.items()) and len(files) >= 5)
    ck("bundle_merkle", man.get("merkle_root") == sha("\n".join(f"{k}:{v}" for k, v in sorted(files.items())).encode()))

    failed = [c for c in checks if not c[1]]
    print(json.dumps({"bundle": str(b), "checks": len(checks), "passed": len(checks) - len(failed),
                      "failed": [{"check": c[0], "detail": c[2]} for c in failed]}, indent=1))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
