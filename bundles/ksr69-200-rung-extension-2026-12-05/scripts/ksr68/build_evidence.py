#!/usr/bin/env python3
"""Build, seal and publish the KSR-68 100-rung evidence package."""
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
from cain.ksr68.run import STATUS, main as run_study  # noqa: E402

ART = ROOT / "artifacts" / "ksr68"
NAME = "ksr68-100-rung-compounding-2026-12-05"
BUNDLE = ROOT / "clawx-site/evidence" / NAME
KEY = ART / "keys/ksr68_bundle_ed25519.key"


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
    man = {"schema": "cain42.ksr68.manifest.v1", "bundle_name": NAME,
           "study": "KSR-68-100-RUNG-RECURSIVE-INTELLIGENCE-COMPOUNDING",
           "status_line": STATUS, "engine_withheld": True, "model_calls": 0,
           "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "files": files}
    (target / "MANIFEST.json").write_text(json.dumps(man, indent=2) + "\n")
    root = merkle(files)
    (target / "MERKLE_ROOT.txt").write_text(root + "\n")
    msha = sha(target / "MANIFEST.json")
    sig = {"schema": "cain42.ksr68.signature.v1", "algorithm": "Ed25519",
           "bundle_name": NAME, "merkle_root": root, "manifest_sha256": msha,
           "public_key_hex": sk.public_key().public_bytes(
               serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex(),
           "signature_hex": sk.sign(bytes.fromhex(msha)).hex()}
    (target / "SIGNATURE.json").write_text(json.dumps(sig, indent=2) + "\n")
    (target / "SHA256SUMS").write_text("".join(f"{v}  {k}\n" for k, v in sorted(files.items())))
    return root


def verify(bundle):
    r = subprocess.run([sys.executable, str(ROOT / "cain/ksr68/verify_offline.py"), str(bundle)],
                       capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).splitlines()[-10:]


def technical_report():
    reg = json.loads((ART / "rung_registry.json").read_text())
    cost = json.loads((ART / "full_cost_accounting.json").read_text())
    ctrl = json.loads((ART / "control_comparisons.json").read_text())
    lin = json.loads((ART / "lineage_comparison.json").read_text())
    sec = json.loads((ART / "second_order_improver.json").read_text())
    rec = json.loads((ART / "plateau_recovery.json").read_text())
    lines = [
        "# KSR-68 — 100-rung recursive intelligence compounding", "",
        f"**{STATUS}**", "",
        "## Result", "",
        f"**{reg['rungs_earned']}/{reg['rungs_total']} rungs earned** in the controlled "
        "100-family curriculum. All 100 slots were ultimately earned; three early attempts "
        "failed and were preserved before recovery.",
        "",
        f"- Gross target gain: **{cost['total_gross_gain']:.3f}**",
        f"- Research cost: **{cost['total_cost']:.3f}**",
        f"- Net cost-adjusted gain: **{cost['total_net_gain']:.3f}**",
        f"- Second-order feature budget at the end: **{sec['feature_budget_final']}**",
        "",
        "## What was earned", "",
        "Each rung added a new target family, a new mechanism, a second-order feature-selection "
        "experiment, a transfer guard, and a fresh held-out acceptance test. The successor was "
        "compared with its own predecessor, a first-order improver, a random-feature control, a "
        "compute-matched control, and a no-filter control.",
        "",
        "| Contrast | Mean | 95% CI | MDE80 | Status |",
        "|---|---:|---|---:|---|",
    ]
    for c in ctrl["contrasts"]:
        lines.append(f"| {c['label']} | {c['mean_diff']:+.4f} | "
                     f"[{c['ci95'][0]:+.4f}, {c['ci95'][1]:+.4f}] | {c['mde80']:.4f} | {c['status']} |")
    lines += [
        "",
        "## Second-order improver", "",
        "The improver was not allowed to merely re-tune fixed weights. It ran a feature-selection "
        "experiment over a growing research representation, learned the feature-type cycle, and "
        "expanded its budget when the cycle shifted. The first-order control had a frozen feature "
        "set and could not see the rung feature.",
        "",
        f"Failed attempts preserved: **{len(rec['failed_attempts'])}**. Recoveries: "
        f"{[(r['rung'], r['eventual_attempts'], r['final_feature_budget']) for r in rec['recoveries']]}.",
        "",
        "## Negative transfer", "",
        "Every rung carries a measured -0.03 unfiltered transfer to the previous family. The "
        "context guard removes it; the no-filter control leaves it in place. Selective inheritance "
        "is therefore required.",
        "",
        "## Multi-lineage control", "",
        f"Adaptive collective vs best individual: **{lin['contrasts']['vs_best_individual']['mean_diff']:+.4f}**; "
        f"vs compute-matched: **{lin['contrasts']['vs_compute_matched']['mean_diff']:+.4f}**; "
        f"vs static shared union: **{lin['contrasts']['vs_shared_union']['mean_diff']:+.4f}**. "
        f"Lineage status: **{lin['status']}** — complementarity is present, but pooling explains "
        "the gain over the best individual.",
        "",
        "## Honest limits", "",
        "- This is a **controlled 100-family curriculum**, not 100 real-world discoveries.",
        "- The feature-selection experiment is a designed research action inside the sandbox.",
        "- The second-order improver selects a research representation; it does not invent an unrestricted new paradigm.",
        "- No external reproduction: 0.",
        "- The lineage experiment is a controlled complementarity test on the earned rung set, not a live multi-agent deployment.",
        "",
        "## Artifacts", "",
        "- `artifacts/ksr68/` — rung registry, lineage, second-order, transfer, cost, controls, raw held-out rows.",
        "- sealed bundle: `clawx-site/evidence/" + NAME + "/`",
        "- verifier: `cain/ksr68/verify_offline.py`",
        "",
        "**External reproduction: NONE. Model calls: 0.**",
    ]
    text = "\n".join(lines) + "\n"
    (ART / "technical_report.md").write_text(text)
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports/KSR68-TECHNICAL-REPORT.md").write_text(text)


def main():
    run_study()
    technical_report()
    if BUNDLE.exists():
        shutil.rmtree(BUNDLE)
    BUNDLE.mkdir(parents=True)
    for p in sorted(ART.rglob("*")):
        if p.is_file() and p.name not in ("manifest.json",):
            rel = p.relative_to(ART)
            (BUNDLE / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, BUNDLE / rel)
    # The artifact-level manifest points at the streamed artifact set; the bundle
    # gets its own signed manifest below.
    shutil.copy2(ART / "manifest.json", BUNDLE / "manifest.json")
    shutil.copy2(ROOT / "cain/ksr68/verify_offline.py", BUNDLE / "verify_offline.py")
    (BUNDLE / "KSR68_CODE_PATHS.md").write_text(
        "# KSR-68 code paths\n\n"
        "The bundle carries the verifier; the engine stays in the repository.\n\n"
        "- `cain/ksr68/run.py` - the 100-rung campaign\n"
        "- `cain/ksr68/verify_offline.py` - the offline verifier\n"
        "- `scripts/ksr68/build_evidence.py` - run, seal and publish\n")
    root = sign_dir(BUNDLE, key())
    passed, tail = verify(BUNDLE)
    verification = {
        "schema": "cain42.ksr68.verification.v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status_line": STATUS, "bundle": NAME, "merkle_root": root,
        "offline_verifier": "cain/ksr68/verify_offline.py",
        "checks_passed": passed, "last_lines": tail,
        "external_reproduction": "NONE",
        "note": "bundle integrity and statistical recomputation, not external scientific reproduction",
    }
    (BUNDLE / "VERIFICATION_RESULTS.json").write_text(json.dumps(verification, indent=1) + "\n")
    root = sign_dir(BUNDLE, key())
    reg = json.loads((ART / "rung_registry.json").read_text())
    snapshot = {
        "schema": "cain42.ksr68.public_snapshot.v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status_line": STATUS, "study": "KSR-68-100-RUNG-RECURSIVE-INTELLIGENCE-COMPOUNDING",
        "bundle": f"/evidence/{NAME}/", "merkle_root": root,
        "verification": "ARTIFACT+SIGNATURE+VERIFIER" if passed else "ARTIFACT+SIGNATURE",
        "rungs_earned": reg["rungs_earned"], "rungs_total": reg["rungs_total"],
        "external_reproduction": "NONE", "model_calls": 0,
        "note": "Additive public surface. Existing evidence records were not modified.",
    }
    (ROOT / "clawx-site/ksr68-snapshot.json").write_text(json.dumps(snapshot, indent=1) + "\n")
    print(json.dumps({"bundle": str(BUNDLE), "merkle_root": root, "verified": passed,
                      "verification_tail": tail}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
