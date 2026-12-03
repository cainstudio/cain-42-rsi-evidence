#!/usr/bin/env python3
"""Standalone verifier for the ASCENT-X bundle (stdlib + cryptography; imports no CAIN code)."""
import hashlib, json, statistics, sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def root(hashes): return sha(b"".join(sorted(bytes.fromhex(h) for h in hashes)))

def check(bundle: Path) -> tuple[bool, list[str]]:
    errs = []
    man = json.loads((bundle / "MANIFEST.json").read_text())
    files = man["files"]
    for rel, h in files.items():
        p = bundle / rel
        if not p.exists():
            errs.append(f"missing {rel}"); continue
        if sha(p.read_bytes()) != h:
            errs.append(f"hash {rel}")
    r = root(list(files.values()))
    if r != man["merkle_root"]:
        errs.append("merkle root")
    if (bundle / "MERKLE_ROOT.txt").read_text().strip() != r:
        errs.append("MERKLE_ROOT.txt")
    body = {"schema": man["schema"], "files": files, "merkle_root": man["merkle_root"],
            "public_key": man["public_key"], "created_at": man["created_at"]}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
    except Exception:
        errs.append("manifest signature")

    pre = json.loads((bundle / "ASCENT_PREREGISTRATION.json").read_text())
    salts = json.loads((bundle / "SALTS.revealed.json").read_text())
    if sha(canon({"salts": salts["salts"]})) != pre["salt_commitment"]:
        errs.append("salt commitment")

    rows = json.loads((bundle / "ASCENT_ROWS.json").read_text())["rows"]
    rep = json.loads((bundle / "ASCENT_REPORT.json").read_text())
    S = rep["salts"]
    def m(fam, salt, arm):
        xs = [x["sealed"][arm] for x in rows if x["family"] == fam and x["salt"] == salt]
        return statistics.fmean(xs)
    def cm(fam, salt, arm):
        xs = [x["cost"][arm] for x in rows if x["family"] == fam and x["salt"] == salt]
        return statistics.fmean(xs)
    cells = {(s, f): {a: round(m(f, s, a), 6) for a in ("R2", "R3", "R4", "R5", "R4_FLAT", "R5_RANDOM")}
             for s in S for f in ("PARITY3", "NPAR", "D3", "D4", "DNF2", "N5")}
    for s in S:
        for f in ("PARITY3", "NPAR", "D3", "D4", "DNF2", "N5"):
            for a, v in cells[(s, f)].items():
                if abs(v - rep["cells"][s][f][a]) > 1e-6:
                    errs.append(f"cell {s} {f} {a}")
    # hypotheses must be recomputable from the rows
    H = {h["hypothesis"].split()[0]: h for h in rep["hypotheses"]}
    h1 = all(abs(cells[(s, f)]["R3"] - cells[(s, f)]["R2"]) <= 0.005 for s in S for f in ("D3", "D4"))
    h2 = all(cells[(s, "D3")]["R4"] - cells[(s, "D3")]["R3"] >= 0.10 for s in S)
    h3 = all(cells[(s, "D4")]["R5"] - cells[(s, "D4")]["R4"] >= 0.10 for s in S)
    h4 = all(cells[(s, "D4")]["R5"] - cells[(s, "D4")]["R5_RANDOM"] >= 0.10 for s in S)
    h5 = all(cells[(s, f)]["R5"] >= cells[(s, f)]["R3"] - 0.02 for s in S for f in ("PARITY3", "NPAR", "DNF2", "N5"))
    h6 = all(cm("D3", s, "R4") <= 0.25 * cm("D3", s, "R4_FLAT")
             and cm("D4", s, "R5") <= 0.5 * cm("D4", s, "R4_FLAT") for s in S)
    for name, want in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5), ("H6", h6)):
        if bool(H[name]["supported"]) != bool(want):
            errs.append(f"hypothesis {name}")
    if h2 and h3 and h4 and h5 and h6 and rep["verdict"] != "REPRESENTATION_EXPANSION_REACHES_RUNG5":
        errs.append("verdict")
    gate = json.loads((bundle / "ASCENT_GATE.json").read_text())
    if not gate.get("pass"):
        errs.append("gate")
    reg = json.loads((bundle / "REGISTRY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(reg["public_key"]))
    prev = "0" * 64
    for e in reg["entries"]:
        body = {"id": e["id"], "kind": e["kind"], "payload": e["payload"], "prev_hash": e["prev_hash"], "at": e["at"]}
        if e["prev_hash"] != prev or sha(canon(body)) != e["entry_hash"]:
            errs.append("registry chain"); break
        try:
            pub.verify(bytes.fromhex(e["sig"]), canon(body))
        except Exception:
            errs.append("registry signature"); break
        prev = e["entry_hash"]
        if e["payload"].get("grants_authority") or e["payload"].get("executable"):
            errs.append("memory authority"); break
    return (not errs), errs

if __name__ == "__main__":
    b = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    ok, errs = check(b)
    print(json.dumps({"ok": ok, "errors": errs}, indent=2))
    sys.exit(0 if ok else 1)
