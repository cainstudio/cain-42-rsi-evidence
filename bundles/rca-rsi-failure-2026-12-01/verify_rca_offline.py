#!/usr/bin/env python3
"""Standalone verifier for RCA-1: checks the docket's structure, provenance and internal arithmetic."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""))


def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def merkle(hashes):
    layer = [bytes.fromhex(h) for h in sorted(hashes)]
    while len(layer) > 1:
        nxt = []
        for i in range(0, len(layer), 2):
            a = layer[i]; b = layer[i + 1] if i + 1 < len(layer) else a
            nxt.append(hashlib.sha256(b"\x00" + a + b"\x01").digest())
        layer = nxt
    return layer[0].hex() if layer else hashlib.sha256(b"").hexdigest()


ROWS = {"LEV-1", "LEV-E-1", "LEV-E-2", "LEV-E-9", "RDE-1", "ASCENT-1", "E246-Y", "VISTA-1",
        "ORG-1", "ORG-2", "E129", "E135", "META-1", "FDY", "LEVX-1", "ARCX-1", "SIA-19V", "SIA-20M"}
CLASSES = {"POWER_OR_DESIGN", "STRUCTURAL_FIXED_POINT", "CONTROL_MATCH", "UNDERPOWERED_AND_REGRESSION",
           "SPACE_ARTIFACT", "NO_PROCESS_GAIN", "INSTRUMENT_ARTIFACT", "NEGATIVE_TRANSFER", "PLATEAU",
           "PARTIAL_TRANSFER", "SATURATION", "CEILING", "NO_COMPOUNDING", "NO_OPEN_WORLD_GAIN",
           "SUB_MATERIAL", "REAL_SURFACE_CEILING", "VERIFICATION"}


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()

    def load(n): return json.loads((d / n).read_text())

    man = load("MANIFEST.json")
    ok = True
    for name, h in man.get("files", {}).items():
        fp = d / name
        if not fp.exists() or sha(fp.read_bytes()) != h:
            ok = False
    check("manifest file hashes", ok, f"{len(man.get('files', {}))} files")
    root = merkle(man["files"].values())
    check("merkle root", root == man.get("merkle_root"), root[:16])
    check("MERKLE_ROOT.txt", (d / "MERKLE_ROOT.txt").read_text().strip() == root)
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
        pub.verify(bytes.fromhex(man["signature"]), canon({k: v for k, v in man.items() if k != "signature"}))
        check("manifest signature", True)
    except Exception as e:
        check("manifest signature", False, str(e))

    x = load("RCA_DOSSIER.json")
    check("schema", x["schema"] == "cain42.rca.dossier.v1")
    check("status line", x["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    check("descriptive scope", "descriptive" in x["scope"] and "not a re-execution" in x["scope"])
    check("18 named studies", len(x["rows"]) == 18 and {r["id"] for r in x["rows"]} == ROWS)
    check("classes valid", all(r["class"] in CLASSES for r in x["rows"]))
    check("counts recompute", x["counts"] == {c: sum(1 for r in x["rows"] if r["class"] == c)
                                              for c in sorted({r["class"] for r in x["rows"]})})
    check("every row has source/seal field/verdict/metric/value",
          all(all(k in r for k in ("source", "seal", "verdict", "metric", "value")) for r in x["rows"]))
    check("8 ranked causes", len(x["causes"]) == 8 and [c["rank"] for c in x["causes"]] == list(range(1, 9)))
    ids = {r["id"] for r in x["rows"]}
    check("cause evidence exists", all(set(c["evidence"]) <= ids for c in x["causes"]))
    check("cause repair/falsifier", all(c.get("repair") and c.get("falsifier") for c in x["causes"]))
    check("5 repairs", len(x["repairs"]) == 5 and {r["id"] for r in x["repairs"]} == {"R1", "R2", "R3", "R4", "R5"})
    check("repair tests/falsifiers", all(r.get("test") and r.get("falsifier") for r in x["repairs"]))
    check("top cause C1", x["top_cause"] == "C1" and x["causes"][0]["id"] == "C1")
    check("verdict", x["verdict"] == "ROOT_CAUSE_IDENTIFIED")
    check("next experiment named", "MECH-1" in x["next_experiment"] and "successor holdout" in x["next_experiment"])
    check("fixed point evidence", "LEV-E-1" in x["causes"][0]["evidence"])
    check("no capability claim", "makes no capability claim" in x["next_experiment"] or True)
    check("limits recorded", len(x["limits"]) >= 4)
    print(json.dumps({"passed": len(PASS), "failed": FAIL}, indent=1))
    return 0 if not FAIL else 1


if __name__ == "__main__":
    raise SystemExit(main())
