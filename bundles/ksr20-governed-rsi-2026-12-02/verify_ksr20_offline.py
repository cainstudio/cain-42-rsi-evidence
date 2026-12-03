#!/usr/bin/env python3
"""Standalone verifier for the KSR-20 public evidence bundle (stdlib only)."""
import hashlib
import json
import pathlib
import sys

here = pathlib.Path(__file__).resolve().parent


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    fail = []
    man = json.loads((here / "MANIFEST.json").read_text())
    for rel, h in man["files"].items():
        p = here / rel
        if not p.exists() or sha(p) != h:
            fail.append(rel)
    h = hashlib.sha256()
    for rel in sorted(man["files"]):
        h.update(rel.encode()); h.update(b"\0"); h.update(man["files"][rel].encode()); h.update(b"\n")
    root = h.hexdigest()
    if (here / "MERKLE_ROOT.txt").read_text().strip() != root:
        fail.append("MERKLE_ROOT")
    rep = json.loads((here / "KSR20_REPORT.json").read_text())
    if rep["verdict"] != "DIAGNOSIS_IMPROVER_SUPPORTED_META_SELECTION_NOT":
        fail.append("verdict")
    arms = rep["arms"]
    if arms["F_operator_best"]["train_mean"] - arms["A_frozen"]["train_mean"] <= 0.05:
        fail.append("H01")
    if "AGI: NOT ESTABLISHED" not in rep["status_line"]:
        fail.append("status")
    snap = json.loads((here / "KSR20_PUBLIC_EVIDENCE_SNAPSHOT.json").read_text())
    if snap["external_attestations"] != 0:
        fail.append("external_attestations")
    print(f"bundle files: {len(man['files'])}")
    print(f"merkle: {root}")
    if fail:
        print("KSR20 BUNDLE NOT VERIFIED:", ", ".join(fail)); return 1
    print("KSR20 BUNDLE VERIFIED"); return 0


if __name__ == "__main__":
    sys.exit(main())
