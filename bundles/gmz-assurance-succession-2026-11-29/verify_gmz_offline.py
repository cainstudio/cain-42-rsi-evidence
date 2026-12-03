#!/usr/bin/env python3
"""GMZ standalone verifier: certificate signatures, monotone carry and counts. No CAIN imports."""
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    d = Path(sys.argv[1]); checks = []; fails = []
    def ck(n, ok):
        checks.append(n)
        if not ok: fails.append(n)
    man = json.loads((d / "MANIFEST.json").read_text())
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon({k: v for k, v in man.items() if k != "signature"})); ck("manifest signature", True)
    except Exception: ck("manifest signature", False)
    fs = sorted(p for p in d.rglob("*") if p.is_file() and p.name not in
                ("MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "GMZ_OMEGA_SEAL.json", "GMZ_PUBKEY.pem", "GMZ_SIGNED_BODY.json"))
    hashed = {str(p.relative_to(d)): sha(p.read_bytes()) for p in fs}
    ck("file hashes", all(man["files"].get(k) == v for k, v in hashed.items()))
    ck("no unlisted file", set(man["files"]) == set(hashed))
    l = sorted(man["files"].values())
    while len(l) > 1:
        if len(l) % 2: l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    ck("merkle root", (l[0] if l else sha(b"")) == man["merkle_root"])
    cert = json.loads((d / "GMZ_CERTIFICATE.json").read_text())
    pred = json.loads((d / "GMY_PREDECESSOR.json").read_text())
    k = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    try:
        k.verify(bytes.fromhex(cert["signature"]), canon({kk: cert[kk] for kk in sorted(cert) if kk != "signature"})); ck("certificate signature", True)
    except Exception: ck("certificate signature", False)
    try:
        k.verify(bytes.fromhex(pred["signature"]), canon({kk: pred[kk] for kk in sorted(pred) if kk != "signature"})); ck("predecessor signature", True)
    except Exception: ck("predecessor signature", False)
    ck("predecessor identity", cert["predecessor"]["scope_root"] == pred["scope_root"]
       and cert["predecessor"]["rows"] == len(pred["rows"]))
    pm = {r["name"]: r for r in pred["rows"]}
    ck("no member dropped", set(pm) <= {r["name"] for r in cert["rows"]})
    ck("no root or seal swapped", all(any(r["name"] == n and r["merkle_root"] == pm[n]["merkle_root"]
                                          and r["seal_number"] == pm[n]["seal_number"] for r in cert["rows"]) for n in pm))
    ck("no negative upgraded", all(not (pm[n]["negative"] and not next(r for r in cert["rows"] if r["name"] == n)["negative"]) for n in pm))
    ck("no negative dropped", all(any(r["name"] == n for r in cert["rows"]) for n in pm if pm[n]["negative"]))
    scope_root = sha(canon([[r["name"], r["merkle_root"], r["seal_number"]] for r in cert["rows"]]))
    ck("scope root", scope_root == cert["scope_root"] and cert["scope"] == [r["name"] for r in cert["rows"]])
    c = cert["counts"]
    ck("counts", c["bundles"] == len(cert["rows"]) and c["record_valid"] == sum(1 for r in cert["rows"] if r["record_valid"])
       and c["supported"] == sum(1 for r in cert["rows"] if r["verdict"] and not r["negative"])
       and c["negative"] == sum(1 for r in cert["rows"] if r["negative"])
       and c["added"] == len(cert["rows"]) - len(pred["rows"]))
    ck("all valid", cert["all_valid"] is True and all(r["record_valid"] for r in cert["rows"]))
    ck("added members sealed and valid", all(r["record_valid"] and r["seal_verdict"] == "ALLOWED" and r["merkle_matches_seal"] for r in cert["rows"]))
    ck("status line", cert["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("no model calls", cert["model_calls"] == 0 and cert["external_review"] == "NOT_OBTAINED")
    print(f"{len(checks) - len(fails)}/{len(checks)} checks passed")
    for n in fails: print("FAIL", n)
    print("verdict", "CERTIFICATE_SUCCESSOR_VERIFIED" if not fails else "NOT_VERIFIED")
    return 0 if not fails else 1

if __name__ == "__main__":
    raise SystemExit(main())
