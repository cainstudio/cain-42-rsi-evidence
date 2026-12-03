#!/usr/bin/env python3
"""SEL-1 standalone auditor - imports no CAIN code.  python3 -I verify_sel1_offline.py <bundle>"""
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
C = []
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
    rep = json.loads((b / "SEL1_RUN_REPORT.json").read_text())
    ck("status_line", rep.get("status") == S)
    man = json.loads((b / "MANIFEST.json").read_text()); sig = man.pop("signature")
    pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
    try: pk.verify(bytes.fromhex(sig), canon(man)); ck("manifest_signature", True)
    except Exception: ck("manifest_signature", False)
    files = man["files"]
    bad = [n for n, h in files.items() if not (b / n).exists() or sha((b / n).read_bytes()) != h]
    ck("file_hashes", not bad, ",".join(bad[:5]))
    listed = set(files) | {"MANIFEST.json", "MERKLE_ROOT.txt"}
    extra = sorted(p.name for p in b.iterdir() if p.is_file() and p.name not in listed)
    ck("no_unlisted_files", not extra, ",".join(extra[:5]))
    ck("merkle_root", merkle(list(files.values())) == man["merkle_root"])
    ck("merkle_root_file", (b / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    pre = json.loads((b / "SEL1_PREREGISTRATION.json").read_text())
    frz = json.loads((b / "SEL1_ENGINE_FREEZE.json").read_text())
    salts = json.loads((b / "SALTS_REVEALED.json").read_text())["salts"]
    ck("salt_commitment", [sha(s.encode()) for s in salts] == pre["salt_commitments"])
    ck("prereg_hash", sha((b / "SEL1_PREREGISTRATION.json").read_bytes()) == frz["prereg_sha256"])
    ck("engine_hashes", all(len(h) == 64 for h in frz["engine"].values()) and len(frz["engine"]) >= 3)
    d3 = rep["details"]["depth3"]; h = rep["hypotheses"]
    def rmean(rows, pol, d=3):
        v = [r["score"][pol] for r in rows if r["depth"] == d]
        return round(sum(v) / len(v), 4) if v else 0.0
    ck("depth3_recomputes_from_rows", all(
        abs(rmean(rep["results"][s]["rows"], pol) - d3[s][pol]) <= 1e-4
        for s in salts for pol in d3[s]))
    ck("picks_recompute_from_rows", all(
        sum(1 for r in rep["results"][s]["rows"] if r["depth"] == 3 and r.get("groups") == 2
            and r["pick"]["ORACLE"] == "X2")
        == rep["details"]["picks_2group"][s]["ORACLE"]["X2"] for s in salts))
    ck("H1", h["H1_more_validation_helps"] == all(d3[s]["ALL160"] >= d3[s]["FIRST40"] + 0.02 for s in salts))
    ck("H2", h["H2_margin_beats_noise"] == all(d3[s]["MARGIN"] >= d3[s]["FIRST40"] + 0.03 and d3[s]["MARGIN"] >= d3[s]["ALL160"] - 0.01 for s in salts))
    ck("H3", h["H3_paired_beats_first40"] == all(d3[s]["PAIRED"] >= d3[s]["FIRST40"] + 0.02 for s in salts))
    ck("H4", h["H4_headroom_for_better_selection"] == all(d3[s]["ORACLE"] >= max(d3[s][p] for p in ("FIRST40","ALL160","MARGIN","PAIRED")) + 0.02 for s in salts))
    ck("H5", h["H5_growth_never_hurts"] == all(min(d3[s][p] for p in ("FIRST40","ALL160","MARGIN","PAIRED")) >= d3[s]["FIXED_TREE2"] - 0.02 for s in salts))
    ck("H6", h["H6_x2_right_on_two_group"] == all(rep["details"]["picks_2group"][s]["ORACLE"]["X2"] >= 8 for s in salts))
    ck("H7", h["H7_shallow_regression"] == all(min(rep["details"]["depth1"][s]["MARGIN"], rep["details"]["depth2"][s]["MARGIN"]) >= min(rep["details"]["depth1"][s]["FIXED_TREE2"], rep["details"]["depth2"][s]["FIXED_TREE2"]) - 0.02 for s in salts))
    gating = [k for k in h if k.startswith("H") and k != "H8_external_review"]
    want = "SELECTION_RESOLUTION_SUPPORTED" if all(h[k] for k in gating) else "NOT_SUPPORTED"
    ck("verdict_follows", rep["verdict"] == want, want)
    ck("two_salts", len(rep["results"]) == 2)
    ck("deterministic", all(rep["details"]["deterministic"][s] for s in salts))
    ck("fixed_library", all(len(rep["results"][s]["rows"]) == 36 for s in salts))
    ok = all(c["ok"] for c in C)
    print(json.dumps({"study": "SEL-1", "ok": ok, "checks": len(C), "passed": sum(c["ok"] for c in C),
                      "failures": [c["check"] for c in C if not c["ok"]],
                      "limit": "record-level: engine withheld, attested by hashes", "status": S}, indent=1))
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
