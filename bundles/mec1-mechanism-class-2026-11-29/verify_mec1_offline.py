#!/usr/bin/env python3
"""MEC-1 standalone auditor - imports no CAIN code."""
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
S = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL"; C = []
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(v):
    l = sorted(v)
    while len(l) > 1:
        if len(l) % 2: l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")
def ck(n, ok, d=""): C.append({"check": n, "ok": bool(ok), "detail": d})
def main(b):
    rep = json.loads((b / "MEC1_RUN_REPORT.json").read_text()); ck("status_line", rep.get("status") == S)
    man = json.loads((b / "MANIFEST.json").read_text()); sig = man.pop("signature")
    pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
    try: pk.verify(bytes.fromhex(sig), canon(man)); ck("manifest_signature", True)
    except Exception: ck("manifest_signature", False)
    files = man["files"]
    bad = [n for n, h in files.items() if not (b / n).exists() or sha((b / n).read_bytes()) != h]
    ck("file_hashes", not bad, ",".join(bad[:5]))
    ck("no_unlisted_files", not [p.name for p in b.iterdir() if p.is_file() and p.name not in set(files) | {"MANIFEST.json", "MERKLE_ROOT.txt"}])
    ck("merkle_root", merkle(list(files.values())) == man["merkle_root"])
    ck("merkle_root_file", (b / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    pre = json.loads((b / "MEC1_PREREGISTRATION.json").read_text())
    frz = json.loads((b / "MEC1_ENGINE_FREEZE.json").read_text())
    salts = json.loads((b / "SALTS_REVEALED.json").read_text())["salts"]
    ck("salt_commitment", [sha(s.encode()) for s in salts] == pre["salt_commitments"])
    ck("prereg_hash", sha((b / "MEC1_PREREGISTRATION.json").read_bytes()) == frz["prereg_sha256"])
    ck("engine_hashes", all(len(h) == 64 for h in frz["engine"].values()) and len(frz["engine"]) >= 3)
    d = rep["details"]; h = rep["hypotheses"]; d3, d1, d2 = d["depth3"], d["depth1"], d["depth2"]
    ck("H1", h["H1_beats_flat"] == all(d3[s]["SEARCH"] >= d3[s]["FLAT"] + 0.10 for s in salts))
    ck("H2", h["H2_beats_backfit"] == all(d3[s]["SEARCH"] >= d3[s]["BACKFIT"] + 0.10 for s in salts))
    ck("H3", h["H3_recovers_structure"] == all(d3[s]["SEARCH"] >= 0.90 for s in salts))
    ck("H4", h["H4_shallow_no_harm"] == all(min(d1[s]["SEARCH"], d2[s]["SEARCH"]) >= min(d1[s]["FLAT"], d2[s]["FLAT"]) - 0.02 for s in salts))
    ck("H5", h["H5_deterministic"] == all(d["deterministic"][s] for s in salts))
    ck("H6", h["H6_two_group_near_perfect"] == all(d["two_group"][s]["SEARCH"] >= 0.95 for s in salts))
    ck("H7", h["H7_three_group_ceiling"] == all(d["three_group"][s]["SEARCH"] >= 0.75 for s in salts))
    gate = ["H1_beats_flat", "H2_beats_backfit", "H3_recovers_structure", "H4_shallow_no_harm", "H5_deterministic"]
    want = "MECHANISM_CLASS_SUPPORTED" if all(h[k] for k in gate) else "NOT_SUPPORTED"
    ck("verdict_follows", rep["verdict"] == want, want)
    ck("two_salts", len(rep["results"]) == 2)
    ck("rows_complete", all(len(rep["results"][s]["rows"]) == 36 for s in salts))
    ck("recomputes_depth3", all(abs(round(sum(r["score"]["SEARCH"] for r in rep["results"][s]["rows"] if r["depth"] == 3) / 24, 4) - d3[s]["SEARCH"]) <= 1e-4 for s in salts))
    ok = all(c["ok"] for c in C)
    print(json.dumps({"study": "MEC-1", "ok": ok, "checks": len(C), "passed": sum(c["ok"] for c in C),
                      "failures": [c["check"] for c in C if not c["ok"]],
                      "limit": "record-level: engine withheld", "status": S}, indent=1))
    return 0 if ok else 1
if __name__ == "__main__": sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
