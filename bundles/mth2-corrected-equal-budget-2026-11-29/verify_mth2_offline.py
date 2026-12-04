#!/usr/bin/env python3
"""Standalone auditor for the MTH-2 bundle (corrected equal-budget comparison)."""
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
    man = json.loads((b / "MANIFEST.json").read_text())
    ck("study", rep.get("study") == "MTH-2")
    ck("status_line", rep.get("status_line") == STATUS)
    ck("verdict", rep.get("verdict") in ("METHOD_TRANSFER_SUPPORTED", "METHOD_TRANSFER_BOUNDED", "PARTIAL"),
       str(rep.get("verdict")))
    ck("errata_present", bool(rep.get("errata", {}).get("finding")))

    for s, v in rep["per_salt"].items():
        for fam in v["heldout_families"]:
            ds = [x[f"heldout_{fam}"]["halving"] - x[f"heldout_{fam}"]["uniform"] for x in v["per_seed"]]
            ck(f"mean_delta:{s}:{fam}", abs(sum(ds) / len(ds) - v[f"mean_delta_{fam}"]) < 5e-6, str(v[f"mean_delta_{fam}"]))
            ck(f"wins:{s}:{fam}", sum(1 for d in ds if d > 0) == v[f"wins_{fam}"])
            ck(f"losses:{s}:{fam}", sum(1 for d in ds if d < 0) == v[f"losses_{fam}"])
        ck(f"equal_budget:{s}",
           all(x["uniform"]["evaluations"] == 700 and x["halving"]["evaluations"] == 700 for x in v["per_seed"]))
    ck("inheritance", rep["hypotheses"]["R2_inheritance"]["pass"] is True
       and rep["inheritance"]["winner"] == rep["inheritance"]["local_winner"])
    ck("parity", rep["hypotheses"]["R3_governance_parity"]["detail"]["parity"] == 40)

    k = {x["id"]: x for x in kpi["kpis"]}
    k1 = k["KPI1"]["inputs"]
    ck("kpi1", abs(sum(f - k1["frozen"] for f in k1["finals"]) / len(k1["finals"]) - k["KPI1"]["value"]) < 1e-9)
    ck("kpi_no_composite", kpi.get("composite_score") is None and len(kpi["kpis"]) == 5)

    files = man.get("files") or {}
    ck("bundle_files", all((b / r).exists() and sha_file(b / r) == h for r, h in files.items()) and len(files) >= 5)
    ck("bundle_merkle", man.get("merkle_root") == sha("\n".join(f"{k}:{v}" for k, v in sorted(files.items())).encode()))

    failed = [c for c in checks if not c[1]]
    print(json.dumps({"bundle": str(b), "checks": len(checks), "passed": len(checks) - len(failed),
                      "failed": [{"check": c[0], "detail": c[2]} for c in failed]}, indent=1))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
