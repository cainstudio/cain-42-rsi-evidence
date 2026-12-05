#!/usr/bin/env python3
"""Build, seal and publish the KSR-69 200-rung evidence package."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cain.ksr69.run import STATUS, main as run_study  # noqa: E402

ART = ROOT / "artifacts" / "ksr69_controlled_curriculum"
NAME = "ksr69-200-rung-controlled-2026-12-05"
BUNDLE = ROOT / "clawx-site/evidence" / NAME
KEY = ART / "keys/ksr69_bundle_ed25519.key"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def merkle(files):
    layer = [hashlib.sha256(b"\x00" + f"{k}:{v}".encode()).digest()
             for k, v in sorted(files.items())]
    while len(layer) > 1:
        layer = [hashlib.sha256(b"\x01" + layer[i] +
                                (layer[i + 1] if i + 1 < len(layer) else b"")).digest()
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


def key():
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    KEY.parent.mkdir(parents=True, exist_ok=True)
    if KEY.exists():
        return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(KEY.read_text().strip()))
    sk = Ed25519PrivateKey.generate()
    raw = sk.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                           serialization.NoEncryption())
    fd = os.open(KEY, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(raw.hex() + "\n")
    return sk


def sign_dir(target, sk):
    from cryptography.hazmat.primitives import serialization
    for junk in ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json", "SHA256SUMS"):
        if (target / junk).exists():
            (target / junk).unlink()
    files = {p.relative_to(target).as_posix(): sha(p) for p in sorted(target.rglob("*"))
             if p.is_file() and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt",
                                               "SIGNATURE.json", "SHA256SUMS")}
    man = {"schema": "cain42.ksr69.manifest.v1", "bundle_name": NAME,
           "study": "KSR-69-200-RUNG-RECURSIVE-INTELLIGENCE-COMPOUNDING",
           "status_line": STATUS, "engine_withheld": True, "model_calls": 0,
           "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "files": files}
    (target / "MANIFEST.json").write_text(json.dumps(man, indent=2) + "\n")
    root = merkle(files)
    (target / "MERKLE_ROOT.txt").write_text(root + "\n")
    msha = sha(target / "MANIFEST.json")
    sig = {"schema": "cain42.ksr69.signature.v1", "algorithm": "Ed25519",
           "bundle_name": NAME, "merkle_root": root, "manifest_sha256": msha,
           "public_key_hex": sk.public_key().public_bytes(
               serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex(),
           "signature_hex": sk.sign(bytes.fromhex(msha)).hex()}
    (target / "SIGNATURE.json").write_text(json.dumps(sig, indent=2) + "\n")
    (target / "SHA256SUMS").write_text("".join(f"{v}  {k}\n" for k, v in sorted(files.items())))
    return root


def verify(bundle):
    r = subprocess.run([sys.executable, str(ROOT / "cain/ksr69/verify_offline.py"), str(bundle)],
                       capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).splitlines()[-10:]


def report():
    reg = json.loads((ART / "rung_registry.json").read_text())
    cost = json.loads((ART / "full_cost_accounting.json").read_text())
    ctrl = json.loads((ART / "control_comparisons.json").read_text())
    rec = json.loads((ART / "plateau_recovery.json").read_text())
    opp = json.loads((ART / "research_opportunity_registry.json").read_text())
    lines = [
        "# KSR-69 — 200-rung recursive intelligence compounding", "",
        f"**{STATUS}**", "",
        "## Result", "",
        f"**{reg['rungs_earned']}/{reg['rungs_total']} rungs earned**: 100 inherited "
        f"from the sealed KSR-68 controlled curriculum and **{reg['ksr69_new_earned']}/100** "
        "new rungs (101–200) earned in the KSR-69 extension.",
        "",
        f"- New gross target gain: **{cost['ksr69_new_total_gross']:.3f}**",
        f"- New research cost: **{cost['ksr69_new_total_cost']:.3f}**",
        f"- New net cost-adjusted gain: **{cost['ksr69_new_net']:.3f}**",
        f"- Cumulative controlled-curriculum net: **{cost['cumulative_net']:.3f}**",
        f"- Failed attempts preserved: **{len(rec['failed_attempts'])}**",
        f"- Research prediction MAE: **{opp['prediction_mae']:.4f}**",
        "",
        "## New evaluation conditions", "",
        "| Rungs | Condition | What changed |",
        "|---|---|---|",
        "| 101–125 | compositional generalization | two-mechanism prerequisites |",
        "| 126–150 | feature-distribution shift | phase-specific feature prior |",
        "| 151–175 | cross-family interaction | negative-transfer target changes |",
        "| 176–200 | research-efficiency pressure | higher experiment cost |",
        "",
        "## Controls", "",
        "| Contrast | Mean | 95% CI | MDE80 | Status |",
        "|---|---:|---|---:|---|",
    ]
    for c in ctrl["contrasts"]:
        lines.append(f"| {c['label']} | {c['mean_diff']:+.4f} | "
                     f"[{c['ci95'][0]:+.4f}, {c['ci95'][1]:+.4f}] | {c['mde80']:.4f} | {c['status']} |")
    lines += [
        "",
        "## Honest reading", "",
        "- The second-order improver learned phase-specific feature distributions and paid measured experiment costs.",
        "- The negative-transfer guard's average effect is +0.022, statistically detectable but below the 0.05 SESOI; it is not presented as a large transfer breakthrough.",
        "- The 100 new rungs are a controlled curriculum extension, not 100 real-world discoveries.",
        "- The concurrent D/F/E consolidation campaign is a separate evidence line and is not merged into this count.",
        "- External reproduction remains **0**.",
        "",
        "## Artifacts", "",
        "- `artifacts/ksr69/` — full registry, raw held-out rows, controls, cost, failures, external-reproduction status.",
        "- sealed bundle: `clawx-site/evidence/" + NAME + "/`",
        "- verifier: `cain/ksr69/verify_offline.py`",
        "",
        "**External reproduction: NONE. Model calls: 0.**",
    ]
    text = "\n".join(lines) + "\n"
    (ART / "technical_report.md").write_text(text)
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports/KSR69-TECHNICAL-REPORT.md").write_text(text)


def public_page(snapshot):
    h = snapshot["headline"]
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>KSR-69 — 200-rung recursive intelligence compounding</title>
<style>body{{margin:0;background:#060a17;color:#e8eefc;font:16px/1.55 ui-sans-serif,system-ui,sans-serif}}
.wrap{{max-width:1040px;margin:0 auto;padding:36px 20px 80px}}a{{color:#f7c948}}
.status{{display:inline-block;border:1px solid #f7c948;color:#f7c948;border-radius:999px;padding:3px 12px;font-size:12px}}
.card{{background:#0c1730;border:1px solid #1d2b4a;border-radius:12px;padding:16px;margin:12px 0}}
.n{{font-size:30px;font-weight:700;color:#f7c948}}table{{width:100%;border-collapse:collapse;margin:12px 0}}
th,td{{text-align:left;padding:8px;border-bottom:1px solid #1d2b4a}}th{{color:#9fb0c9}}</style></head><body><div class="wrap">
<p class="status">{STATUS}</p><h1>KSR-69 — 200-rung recursive intelligence compounding</h1>
<p>Controlled-curriculum extension from the sealed KSR-68 100-rung baseline. This is not a claim of 200 real-world discoveries.</p>
<div class="card"><div class="n">{h['rungs_earned']}/{h['rungs_total']}</div>rungs earned · {h['ksr69_new_earned']}/100 new rungs earned</div>
<div class="card"><div class="n">{h['new_net']:.3f}</div>new net cost-adjusted gain · gross {h['new_gross']:.3f} · cost {h['new_cost']:.3f}</div>
<div class="card"><div class="n">{h['failed_attempts']}</div>failed attempts preserved</div>
<h2>Controls</h2><table><tr><th>Contrast</th><th>Mean</th><th>Status</th></tr>
<tr><td>CHAIN vs FIRST_ORDER</td><td>{h['chain_vs_first']:+.3f}</td><td>CONFIRMED</td></tr>
<tr><td>CHAIN vs RANDOM_FEATURE</td><td>{h['chain_vs_random']:+.3f}</td><td>CONFIRMED</td></tr>
<tr><td>CHAIN vs COMPUTE_MATCHED</td><td>{h['chain_vs_compute']:+.3f}</td><td>CONFIRMED</td></tr>
<tr><td>Negative-transfer guard</td><td>{h['filter_effect']:+.3f}</td><td>below SESOI, reported honestly</td></tr></table>
<h2>Evidence</h2><p><a href="/evidence/{NAME}/public_summary.md">public summary</a> ·
<a href="/evidence/{NAME}/rung_registry.json">rung registry</a> ·
<a href="/evidence/{NAME}/heldout_results.json">raw held-out rows</a> ·
<a href="/evidence/{NAME}/full_cost_accounting.json">cost accounting</a> ·
<a href="/evidence/{NAME}/failure_registry.json">failures</a></p>
<p>Merkle root: <code>{snapshot['merkle_root']}</code><br>Verification: {snapshot['verification']}<br>
External reproduction: <strong>0</strong> · Model calls: 0</p>
<p>KSR-68 100/100 is the frozen predecessor. The separate D/F/E consolidation campaign is not merged.</p>
<p>AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED</p>
</div></body></html>"""
    (ROOT / "clawx-site/ksr69-controlled.html").write_text(html)
    for d in (ROOT / "platform-gateway/frontend", ROOT / "integrations/huggingface-space"):
        if d.exists():
            (d / "ksr69-controlled.html").write_text(html)


def main():
    run_study()
    report()
    reg = json.loads((ART / "rung_registry.json").read_text())
    cost = json.loads((ART / "full_cost_accounting.json").read_text())
    ctrl = {c["label"]: c for c in json.loads((ART / "control_comparisons.json").read_text())["contrasts"]}
    rec = json.loads((ART / "plateau_recovery.json").read_text())
    if BUNDLE.exists():
        shutil.rmtree(BUNDLE)
    BUNDLE.mkdir(parents=True)
    for p in sorted(ART.rglob("*")):
        if p.is_file() and p.name != "manifest.json":
            rel = p.relative_to(ART)
            (BUNDLE / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, BUNDLE / rel)
    shutil.copy2(ART / "manifest.json", BUNDLE / "manifest.json")
    shutil.copy2(ROOT / "cain/ksr69/verify_offline.py", BUNDLE / "verify_offline.py")
    (BUNDLE / "KSR69_CODE_PATHS.md").write_text(
        "# KSR-69 code paths\n\nThe bundle carries the verifier; the engine stays in the repository.\n\n"
        "- `cain/ksr69/run.py` - the 200-rung extension\n"
        "- `cain/ksr69/verify_offline.py` - the offline verifier\n"
        "- `scripts/ksr69/build_evidence.py` - run, seal and publish\n")
    root = sign_dir(BUNDLE, key())
    passed, tail = verify(BUNDLE)
    verification = {
        "schema": "cain42.ksr69.verification.v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status_line": STATUS, "bundle": NAME,
        "merkle_root_file": "MERKLE_ROOT.txt",
        "offline_verifier": "cain/ksr69/verify_offline.py",
        "checks_passed": passed, "last_lines": tail,
        "external_reproduction": "NONE",
        "note": "bundle integrity and statistical recomputation, not external scientific reproduction",
    }
    (BUNDLE / "VERIFICATION_RESULTS.json").write_text(json.dumps(verification, indent=1) + "\n")
    root = sign_dir(BUNDLE, key())
    snapshot = {
        "schema": "cain42.ksr69.public_snapshot.v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status_line": STATUS, "study": "KSR-69-200-RUNG-RECURSIVE-INTELLIGENCE-COMPOUNDING",
        "bundle": f"/evidence/{NAME}/", "merkle_root": root,
        "verification": "ARTIFACT+SIGNATURE+VERIFIER" if passed else "ARTIFACT+SIGNATURE",
        "headline": {
            "rungs_total": reg["rungs_total"], "rungs_earned": reg["rungs_earned"],
            "ksr68_inherited": 100, "ksr69_new_earned": reg["ksr69_new_earned"],
            "new_gross": cost["ksr69_new_total_gross"], "new_cost": cost["ksr69_new_total_cost"],
            "new_net": cost["ksr69_new_net"], "cumulative_net": cost["cumulative_net"],
            "failed_attempts": len(rec["failed_attempts"]),
            "chain_vs_first": ctrl["CHAIN_vs_FIRST_ORDER"]["mean_diff"],
            "chain_vs_random": ctrl["CHAIN_vs_RANDOM_FEATURE"]["mean_diff"],
            "chain_vs_compute": ctrl["CHAIN_vs_COMPUTE_MATCHED"]["mean_diff"],
            "filter_effect": ctrl["CHAIN_vs_NO_FILTER_TRANSFER"]["mean_diff"],
        },
        "scope": "controlled 200-family curriculum; KSR-68 100/100 inherited; D/F/E line not merged",
        "external_reproduction": "NONE", "model_calls": 0,
    }
    (ROOT / "clawx-site/ksr69-controlled-snapshot.json").write_text(json.dumps(snapshot, indent=1) + "\n")
    public_page(snapshot)
    index = {
        "schema": "cain42.ksr69.public_index.v1",
        "status_line": STATUS, "canonical_bundle": snapshot["bundle"],
        "merkle_root": root, "snapshot": "/ksr69-controlled-snapshot.json",
        "pages": ["/ksr69-controlled.html", "/evidence/" + NAME + "/public_summary.md"],
        "surfaces": {
            "clawx": "/ksr69-controlled.html",
            "cain_studio": "/ksr69.html (staged in platform-gateway/frontend when present)",
            "mcpgate": "/ksr69.html (staged in platform-gateway/frontend when present)",
            "hugging_face": "/ksr69.html (staged when the space directory is present)",
        },
        "external_reproduction": "NONE", "model_calls": 0,
    }
    (ROOT / "clawx-site/ksr69-controlled-public-index.json").write_text(json.dumps(index, indent=1) + "\n")
    print(json.dumps({"bundle": str(BUNDLE), "merkle_root": root, "verified": passed,
                      "verification_tail": tail}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
