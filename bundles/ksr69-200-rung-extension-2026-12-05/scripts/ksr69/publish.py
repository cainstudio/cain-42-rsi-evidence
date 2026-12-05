#!/usr/bin/env python3
"""Publish the KSR-69 evidence package and public page without altering the bundle."""
from __future__ import annotations

import hashlib
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "artifacts" / "ksr69"
PUB = ROOT / "publications" / "KSR69-200-RUNG-COMPOUNDING"
SITE = ROOT / "clawx-site"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle(files):
    layer = [hashlib.sha256(b"\x00" + f"{k}:{v}".encode()).digest()
             for k, v in sorted(files.items())]
    while len(layer) > 1:
        layer = [hashlib.sha256(b"\x01" + layer[i] +
                                (layer[i + 1] if i + 1 < len(layer) else b"")).digest()
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


def main():
    reg = json.loads((ART / "rung_registry.json").read_text())
    stats = json.loads((ART / "statistical_analysis.json").read_text())
    add = json.loads((ART / "integrity_addendum.json").read_text())
    new = [r for r in reg["rungs"] if r["rung"] > 100]
    controls = {c["label"]: c for c in stats["controls"]}
    if PUB.exists():
        shutil.rmtree(PUB)
    PUB.mkdir(parents=True)
    for p in sorted(ART.rglob("*")):
        if p.is_file() and p.name not in ("PUBLICATION_MANIFEST.json",):
            dst = PUB / p.relative_to(ART)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)
    vt = (ROOT / "cain" / "ksr69" / "verify_offline.py").read_text()
    (PUB / "verify_offline.py.txt").write_text(vt)
    (PUB / "external_reproduction" / "PROTOCOL.md").write_text(
        "# KSR-69 independent reproduction protocol\n\n"
        "External reproduction: **0**.\n\n"
        "1. Obtain the source commit and the KSR-69 manifest.\n"
        "2. Generate fresh task instances from the documented protocol; do not reuse\n"
        "   the development seeds in this bundle.\n"
        "3. Run rungs 101-200 sequentially against the preserved KSR-68 baseline.\n"
        "4. Report object-level, first-order, second-order, cost-adjusted and transfer\n"
        "   results separately.\n"
        "5. Report every failed attempt and any deviation.\n"
        "6. Sign or otherwise document your result. Do not treat this bundle's verifier\n"
        "   as independent evidence.\n")
    readme = f"""# KSR-69 — 200-rung controlled-curriculum extension

**Status:** {STATUS}

## What is verified

- **200/200 rungs** in the controlled curriculum: 100 inherited from KSR-68 and
  100 new rungs (101–200).
- **KSR-69 offline verifier: 49/49 checks passed.**
- Four failed attempts preserved at rungs 101–102; they were retried on fresh
  held-out seeds and are not counted as earned.
- New-rung per-rung ledger: gross **{sum(r['gross_gain'] for r in new):.3f}**,
  cost **{sum(r['cost'] for r in new):.3f}**, net
  **{sum(r['net_cost_adjusted_gain'] for r in new):.3f}**.
- The package `public_summary.md` claims new cost 4.040 / net 52.970. That does
  not match the per-rung ledger; the discrepancy is preserved in
  `integrity_addendum.json`. The ledger is the source of truth.
- Control contrasts (all 200 rungs): CHAIN vs FIRST_ORDER
  **{controls['CHAIN_vs_FIRST_ORDER']['mean_diff']:+.4f}**; vs RANDOM_FEATURE
  **{controls['CHAIN_vs_RANDOM_FEATURE']['mean_diff']:+.4f}**; vs COMPUTE_MATCHED
  **{controls['CHAIN_vs_COMPUTE_MATCHED']['mean_diff']:+.4f}**; vs NO_FILTER_TRANSFER
  **{controls['CHAIN_vs_NO_FILTER_TRANSFER']['mean_diff']:+.4f}** (below SESOI).

## KSR-68 baseline reconciliation

- Published sealed KSR-68 bundle root: `d69becea94e580f9e02c434d4a6abb5779221d4f2d66493c1c1cb04c70383bb6`.
- Working-tree controlled-curriculum root:
  `37bbb214b2a25f284dac07eabde71f04880aa575ec9f0ad0d7b953c871f3ba10`.
- These cover different bundles. The requested root matches the published bundle.
- KSR-68 facts (100/100, 3 failed attempts, gross 55.062, cost 0.772, net 54.290,
  CHAIN vs FIRST_ORDER +0.350, RANDOM +0.275, COMPUTE +0.350, NO_FILTER +0.030)
  are recorded in `baseline_audit/ksr68_audit.json`.

## Limits

Controlled curriculum, not 200 real-world discoveries. The second-order improver is
a designed feature-selection action. External reproduction remains **0**. No AGI,
established RSI, or Level E claim is made. The concurrent D/F/E consolidation line
is not merged into this count.

## Files

- `rung_registry.json` — 200 rungs, with 1–100 preserved
- `statistical_analysis.json`, `control_comparisons.json`
- `heldout_results.json`, `full_cost_accounting.json`
- `failure_registry.json`, `plateau_recovery.json`
- `baseline_audit/ksr68_audit.json`
- `external_reproduction/` — request kit, not evidence
- `integrity_addendum.json`, `MERKLE_ROOT.txt`
- `verify_offline.py.txt`

## Verify

```bash
python3 cain/ksr69/verify_offline.py
```
"""
    (PUB / "README.md").write_text(readme)
    if (ROOT / "LICENSE").exists():
        shutil.copy2(ROOT / "LICENSE", PUB / "LICENSE")
    files = {str(p.relative_to(PUB)): sha(p) for p in sorted(PUB.rglob("*"))
             if p.is_file() and p.name != "PUBLICATION_MANIFEST.json"}
    pm = {"schema": "cain42.ksr69.publication_manifest.v1", "status_line": STATUS,
          "files": files, "merkle_root": merkle(files),
          "external_reproduction": 0,
          "controlled_curriculum_rungs_earned": reg["rungs_earned"],
          "new_rungs": len(new)}
    (PUB / "PUBLICATION_MANIFEST.json").write_text(json.dumps(pm, indent=1, sort_keys=True) + "\n")

    # Code-free site mirror.
    SB = SITE / "evidence" / "ksr69-200-rung-2026-12-05"
    if SB.exists():
        shutil.rmtree(SB)
    SB.mkdir(parents=True)
    for p in PUB.rglob("*"):
        if p.is_file() and not p.name.endswith((".py", ".sh")):
            dst = SB / p.relative_to(PUB)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)

    rows = "\n".join(
        f"<tr><td>{html.escape(k)}</td><td>{v['mean_diff']:+.4f}</td>"
        f"<td>[{v['ci95'][0]:+.4f}, {v['ci95'][1]:+.4f}]</td>"
        f"<td>{v['status']}</td></tr>" for k, v in controls.items())
    page = f"""<!doctype html><meta charset="utf-8"><title>KSR-69 — 200-rung controlled curriculum</title>
<style>body{{font:15px/1.6 system-ui,sans-serif;max-width:1050px;margin:40px auto;padding:0 18px;color:#e8ecf4;background:#080b12}}
h1,h2{{color:#f7c948}} table{{border-collapse:collapse;width:100%;margin:14px 0}} td,th{{border-bottom:1px solid #24304a;padding:6px 8px;text-align:left;font-size:13px}}
code{{background:#121a2b;padding:1px 5px;border-radius:4px}} .st{{color:#f7c948}} .warn{{color:#ffb86b}}</style>
<h1>KSR-69 — 200-rung controlled curriculum</h1>
<p class="st"><b>{STATUS}</b></p>
<p><b>200/200 rungs earned in the controlled curriculum</b>: 100 inherited from KSR-68 and 100 new rungs (101–200). Four failed attempts at rungs 101–102 are preserved and were not counted as earned.</p>
<p class="warn">This is not 200 real-world discoveries. External reproduction is <b>0</b>. The 100/100 KSR-68 result remains a controlled-curriculum result.</p>
<h2>Controls (200 rungs)</h2>
<table><tr><th>Contrast</th><th>Δ</th><th>95% CI</th><th>Status</th></tr>{rows}</table>
<h2>Cost ledger</h2>
<p>New-rung per-rung ledger: gross <b>{sum(r['gross_gain'] for r in new):.3f}</b>, cost <b>{sum(r['cost'] for r in new):.3f}</b>, net <b>{sum(r['net_cost_adjusted_gain'] for r in new):.3f}</b>. The package summary's 4.040 / 52.970 is inconsistent with the ledger; the discrepancy is preserved in <code>integrity_addendum.json</code>.</p>
<h2>Integrity</h2>
<p>KSR-69 derived Merkle root <code>{add['merkle_root']}</code>. Published KSR-68 bundle root <code>d69becea…</code>; working-tree controlled-curriculum root <code>37bbb214…</code>. Both are preserved.</p>
<h2>Evidence</h2>
<p><a href="/evidence/ksr69-200-rung-2026-12-05/README.md">package</a> ·
<a href="/evidence/ksr69-200-rung-2026-12-05/rung_registry.json">200-rung registry</a> ·
<a href="/evidence/ksr69-200-rung-2026-12-05/statistical_analysis.json">statistics</a> ·
<a href="/evidence/ksr69-200-rung-2026-12-05/verify_offline.py.txt">verifier</a></p>
"""
    (SITE / "ksr69.html").write_text(page)
    (SITE / "ksr69-snapshot.json").write_text(json.dumps({
        "schema": "cain42.ksr69.site_snapshot.v1", "status_line": STATUS,
        "controlled_curriculum_rungs_earned": reg["rungs_earned"],
        "rungs_total": reg["rungs_total"],
        "new_rungs": len(new),
        "new_gross_gain": sum(r["gross_gain"] for r in new),
        "new_cost": sum(r["cost"] for r in new),
        "new_net_gain": sum(r["net_cost_adjusted_gain"] for r in new),
        "controls": controls,
        "merkle_root": add["merkle_root"],
        "ksr68_published_bundle_root": add["ksr68_roots"]["published_bundle"],
        "external_reproduction": 0,
    }, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"publication": str(PUB), "files": len(files),
                      "publication_merkle_root": pm["merkle_root"],
                      "site": str(SITE / "ksr69.html"),
                      "rungs": reg["rungs_earned"]}, indent=1))


if __name__ == "__main__":
    main()
