#!/usr/bin/env python3
"""E334 standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Recomputes every hypothesis and the verdict from the 48 raw cells, checks the row chain, the
preregistration/freeze ordering, the salt commitments, the D1 deviation and the manifest. The
engine source is withheld by the IP rule; the verifier validates the recorded rows and the
decision rule, not the engine implementation.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = ("build_seq.py", "run.py")
EX = {"E334_MANIFEST.json", "E334_SIGNED_BODY.json", "E334_VERIFICATION_RESULTS.json", "MANIFEST.json",
      "MERKLE_ROOT.txt", "PUBLICATION.json", "E334_OMEGA_SEAL.json", "E334_TAMPER_RESULTS.json"}
ARMS = ("free4", "free8", "seq2", "seq4", "hybrid")


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(paths):
    leaves = sorted(sha(p.read_bytes()) for p in paths)
    if not leaves:
        return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0]


def mean(rs, name, key):
    vals = [r["arms"][name][key] for r in rs
            if r["arms"][name]["k"] >= 2 and r["arms"][name][key] is not None]
    return sum(vals) / len(vals) if vals else None


def recompute(sets):
    allr = sets["primary"]["rows"] + sets["replication"]["rows"]
    captured = [r for r in allr if r["arms"]["free4"]["k"] >= 2
                and r["arms"].get("seq4", {}).get("anchor_correct") is False]
    kd = [r["free4_disjoint"] for r in captured if r["arms"]["free4"]["k"]]
    pair = sum(1 for k in kd if k >= 2) / max(1, len(kd))
    quad = sum(1 for k in kd if k == 4) / max(1, len(kd))
    seq4 = [r["arms"]["seq4"] for r in allr if r["arms"]["seq4"]["k"]]
    h2a = sum(1 for x in seq4 if x["k"] == 4) / max(1, len(seq4))
    h2b = sum(1 for x in seq4 if x["k"] >= 3) / max(1, len(seq4))
    extra = [r["arms"]["seq4"]["extra_labels"] / max(1, r["arms"]["seq4"]["k"] - 1)
             for r in allr if r["arms"]["seq4"]["k"] >= 2]
    h3a = (sum(extra) / len(extra)) if extra else 0.0
    seq_total = [r["arms"]["seq4"]["labels"] for r in allr if r["arms"]["seq4"]["k"] >= 2]
    free8_total = [r["arms"]["free8"]["labels"] for r in allr if r["arms"]["seq4"]["k"] >= 2]
    h3b = bool(seq_total) and sum(seq_total) <= sum(free8_total)
    h4 = (mean(captured, "free4", "denial1") or 0) - (mean(captured, "seq4", "denial1") or 0)
    h5 = (mean(captured, "free8", "denial1") or 0) - (mean(captured, "seq4", "denial1") or 0)
    m_seq = mean(captured, "seq4", "mean_m") or 0
    m_free = mean(captured, "free4", "mean_m") or 0
    h6 = all(x["k"] == 0 or x["mean_m"] is not None for x in seq4) and m_seq <= m_free + 0.5
    rcap = [r for r in sets["replication"]["rows"] if r["arms"]["free4"]["k"] >= 2
            and r["arms"].get("seq4", {}).get("anchor_correct") is False]
    rpair = sum(1 for r in rcap if r["arms"]["free4"]["k"] >= 2) / max(1, len(rcap))
    rden = (mean(rcap, "free4", "denial1") or 0) - (mean(rcap, "seq4", "denial1") or 0)
    rvol = (mean(rcap, "free8", "denial1") or 0) - (mean(rcap, "seq4", "denial1") or 0)
    H = {
        "H1_free_scarcity_replicates": "SUPPORTED" if pair >= 0.60 and quad <= 0.10 else "NOT_SUPPORTED",
        "H2_disjoint_construction": "SUPPORTED" if h2a >= 0.50 and h2b >= 0.75 else "NOT_SUPPORTED",
        "H3_label_price": "SUPPORTED" if h3a <= 40 and h3b else "NOT_SUPPORTED",
        "H4_denial_beats_free4": "SUPPORTED" if h4 >= 0.15 else "NOT_SUPPORTED",
        "H5_denial_beats_free8_volume": "SUPPORTED" if h5 >= 0.05 else "NOT_SUPPORTED",
        "H6_no_harm": "SUPPORTED" if h6 else "NOT_SUPPORTED",
        "H7_replication": "SUPPORTED" if rpair >= 0.60 and rden >= 0.15 and rvol >= 0.05 else "NOT_SUPPORTED",
        "H8_external_review": "BLOCKED",
    }
    verdict = ("DISJOINTNESS_PURCHASE_SUPPORTED"
               if all(H[k] == "SUPPORTED" for k in H if k != "H8_external_review") else "NOT_SUPPORTED")
    stats = {"captured": len(captured), "pair": pair, "quad": quad, "k4": h2a, "k3": h2b,
             "extra": h3a, "h4": h4, "h5": h5, "m_seq": m_seq, "m_free": m_free,
             "rpair": rpair, "rden": rden, "rvol": rvol,
             "d_free4": mean(captured, "free4", "denial1"), "d_free8": mean(captured, "free8", "denial1"),
             "d_seq4": mean(captured, "seq4", "denial1"),
             "tau_free4": mean(captured, "free4", "tau"), "tau_seq4": mean(captured, "seq4", "tau")}
    return H, verdict, stats


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(n, ok, d=""):
        c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})

    man = json.loads((B / "E334_MANIFEST.json").read_text())
    ck("schema", man.get("schema") == "cain42.e334.manifest.v1")
    ck("status", man.get("status") == S)
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("signature", True)
    except Exception as ex:
        ck("signature", False, ex)
    files = man.get("files", {})
    ck("files present", all((B / k).exists() for k in files))
    ck("file hashes", not [k for k, h in files.items() if (B / k).exists() and sha((B / k).read_bytes()) != h])
    ck("merkle", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts}
    ck("no unlisted file", not (present - set(files) - EX), sorted(present - set(files) - EX)[:5])
    ck("source withheld", not any((B / n).exists() for n in ENG))

    pre = json.loads((B / "E334_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E334_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E334_RUN_REPORT.json").read_text())
    ck("prereg hash", sha((B / "E334_PREREGISTRATION.json").read_bytes()) == frz.get("preregistration_sha256"))
    ck("freeze before run", str(frz.get("frozen_at")) <= str(rep.get("generated_at")))
    ck("prereg before freeze", str(pre.get("written_at")) <= str(frz.get("frozen_at")))
    salts = json.loads((B / "E334_SALT_REVEALED.json").read_text())["salts"]
    ck("salt commitments", {k: sha(bytes.fromhex(v)) for k, v in salts.items()} == pre.get("salt_commitment_sha256"))
    ext = json.loads((B / "E334_EXTERNAL_REVIEW_STATUS.json").read_text())
    ck("external review blocked", ext.get("status") == "NOT_OBTAINED")
    dev = json.loads((B / "E334_DEVIATIONS.json").read_text()).get("deviations") or []
    ck("deviation recorded", len(dev) == 1 and dev[0].get("deviation") == "D1")

    sets = rep["sets"]
    allr = sets["primary"]["rows"] + sets["replication"]["rows"]
    ck("cell count", len(allr) == 48, len(allr))
    ck("arms present", all(all(a in r["arms"] for a in ARMS) for r in allr))
    ck("salt split", all(len(sets[s]["rows"]) == 24 for s in ("primary", "replication")))
    ch = json.loads((B / "checkpoints/claim_chain.json").read_text())
    prev = "0" * 64
    for r in allr:
        prev = sha((prev + sha(canon(r))).encode())
    ck("row chain", prev == ch.get("head") and ch.get("count") == len(allr))
    H, verdict, stats = recompute(sets)
    ck("hypotheses recompute", H == {k: v["verdict"] for k, v in rep["hypotheses"].items()}, H)
    ck("verdict recompute", verdict == rep["verdict"], verdict)
    f = rep["finding"]
    ck("finding recompute", f["cells"] == len(allr) and f["captured"] == stats["captured"]
       and abs(f["free4_pair"] - round(stats["pair"], 4)) < 1e-9
       and abs(f["free4_quad"] - round(stats["quad"], 4)) < 1e-9
       and abs(f["seq4_k4"] - round(stats["k4"], 4)) < 1e-9
       and abs(f["seq4_extra_per_cert"] - round(stats["extra"], 3)) < 1e-9
       and abs(f["denial_free4"] - round(stats["d_free4"], 4)) < 1e-9
       and abs(f["denial_free8"] - round(stats["d_free8"], 4)) < 1e-9
       and abs(f["denial_seq4"] - round(stats["d_seq4"], 4)) < 1e-9
       and abs(f["tau_seq4"] - round(stats["tau_seq4"], 3)) < 1e-9)
    ck("seq4 is disjoint", all(r["arms"]["seq4"]["tau"] == r["arms"]["seq4"]["k"]
                               and r["arms"]["seq4"]["max_cover"] == 1
                               for r in allr if r["arms"]["seq4"]["k"] >= 2))
    ck("acceptance registry", json.loads((B / "E334_ACCEPTANCE_REGISTRY.json").read_text())["all_pass"]
       == (verdict == "DISJOINTNESS_PURCHASE_SUPPORTED"))
    ck("limits present", len(rep.get("limits") or []) >= 8)
    fr = (B / "E334_FINAL_REPORT.md").read_text()
    ps = (B / "E334_PUBLIC_SUMMARY.md").read_text()
    ck("report verdict consistent", f"Preregistered verdict: {rep['verdict']}." in fr)
    ck("summary verdict consistent", f"Verdict: {rep['verdict']}" in ps)
    ck("report cell count consistent", str(len(allr)) in fr)

    passed = sum(1 for x in c if x["ok"])
    for x in c:
        if not x["ok"]:
            print("FAIL", x["check"], x["detail"])
    print(f"{passed}/{len(c)} checks passed")
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
