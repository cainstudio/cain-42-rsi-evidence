#!/usr/bin/env python3
"""GMX standalone verifier — certificate succession with anti-retraction."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()


def merkle(fs):
    l = sorted(sha(p.read_bytes()) for p in fs)
    while len(l) > 1:
        if len(l) % 2: l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    ck, fail = [], []
    def check(n, ok, d=""):
        ck.append({"check": n, "ok": bool(ok), "detail": d})
        if not ok: fail.append(n)

    cert = json.loads((root / "GMX_CERTIFICATE.json").read_text())
    pred = json.loads((root / "GMA_PREDECESSOR.json").read_text())
    man = json.loads((root / "MANIFEST.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))

    # successor signature
    body = {k: cert[k] for k in sorted(cert) if k != "signature"}
    try:
        pub.verify(bytes.fromhex(cert["signature"]), canon(body)); check("successor signature", True)
    except Exception:
        check("successor signature", False)

    # predecessor signature and identity
    pbody = {k: pred[k] for k in sorted(pred) if k != "signature"}
    try:
        pub.verify(bytes.fromhex(pred["signature"]), canon(pbody)); check("predecessor signature", True)
    except Exception:
        check("predecessor signature", False)
    check("predecessor block names the predecessor",
          cert["predecessor"]["name"] == man["name"] or cert["predecessor"]["scope_root"] == pred["scope_root"])
    check("predecessor scope root matches the predecessor file",
          cert["predecessor"]["scope_root"] == pred["scope_root"])

    prow = {r["name"]: r for r in pred["rows"]}
    srow = {r["name"]: r for r in cert["rows"]}
    missing = sorted(set(prow) - set(srow))
    check("no predecessor member is dropped", not missing, str(missing))
    swapped = [n for n in prow if n in srow and any(
        srow[n][k] != prow[n][k] for k in ("merkle_root", "seal_number", "seal_verdict"))]
    check("no predecessor Merkle root or seal is swapped", not swapped, str(swapped))
    upgraded = [n for n in prow if prow[n]["verdict"] == "NOT_SUPPORTED"
                and srow.get(n, {}).get("verdict") != "NOT_SUPPORTED"]
    check("no negative is upgraded or deleted", not upgraded, str(upgraded))
    check("every carried row is byte-identical to the predecessor row",
          all(all(srow[n][k] == prow[n][k] for k in prow[n]) for n in prow))

    added = [r for r in cert["rows"] if r["name"] not in prow]
    check("added members are record-valid", all(r["record_valid"] for r in added), f"{len(added)} added")
    check("added members have an ALLOWED seal and a matching root",
          all(r["seal_verdict"] == "ALLOWED" and r["merkle_matches_seal"] for r in added))
    check("added members' auditors exited 0", all(r["verifier_exit"] == 0 for r in added))

    rows = cert["rows"]
    check("one unique row per member", len(rows) == len({r["name"] for r in rows}) == len(cert["scope"]))
    root2 = sha(canon([[r["name"], r["merkle_root"], r["seal_number"]] for r in rows]))
    check("scope root recomputes", root2 == cert["scope_root"], root2)
    check("all_valid is the conjunction", cert["all_valid"] == all(r["record_valid"] for r in rows))
    c = cert["counts"]
    check("counts agree with the rows",
          c["bundles"] == len(rows)
          and c["record_valid"] == sum(1 for r in rows if r["record_valid"])
          and c["negative"] == sum(1 for r in rows if r["negative"])
          and c["supported"] == sum(1 for r in rows if r["verdict"] and not r["negative"])
          and c["added"] == len(added) and c["carried"] == len(prow))
    check("negatives are labelled and kept",
          all(r["negative"] == (r["verdict"] == "NOT_SUPPORTED") for r in rows) and c["negative"] >= 1)
    check("status line", cert["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    check("no model calls claimed", cert.get("model_calls") == 0)
    check("external review not claimed", cert.get("external_review") == "NOT_OBTAINED")

    fs = sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts
                and p.name not in ("MANIFEST.json", "GMX_MANIFEST.json", "MERKLE_ROOT.txt",
                                   "GMX_SIGNED_BODY.json", "GMX_VERIFICATION_RESULTS.json",
                                   "GMX_TAMPER_RESULTS.json", "GMX_PUBLIC_CHECK.json",
                                   "PUBLICATION.json", "GMX_OMEGA_SEAL.json", "GMX_PUBKEY.pem"))
    mb = {k: man[k] for k in ("schema", "evolution", "status", "name", "created_at", "verifier",
                              "pubkey_ed25519", "files", "merkle_root", "engine_withheld", "external_review")}
    try:
        pub.verify(bytes.fromhex(man["signature"]), canon(mb)); check("manifest signature", True)
    except Exception:
        check("manifest signature", False)
    check("file hashes match", all(man["files"].get(str(p.relative_to(root))) == sha(p.read_bytes()) for p in fs))
    check("manifest lists exactly the bundle files",
          sorted(man["files"]) == sorted(str(p.relative_to(root)) for p in fs))
    check("merkle root recomputes", man["merkle_root"] == merkle(fs))
    check("manifest binds the successor certificate",
          man["files"].get("GMX_CERTIFICATE.json") == sha((root / "GMX_CERTIFICATE.json").read_bytes()))
    check("engine source withheld", man.get("engine_withheld") is True and
          not any(p.suffix == ".py" and "verify" not in p.name for p in fs))
    check("external review not claimed in the manifest", man.get("external_review") == "NOT_OBTAINED")

    print(json.dumps({"checks": len(ck), "passed": sum(1 for c_ in ck if c_["ok"]),
                      "failed": fail, "all_valid": cert["all_valid"],
                      "counts": cert["counts"]}, indent=1))
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(main())
