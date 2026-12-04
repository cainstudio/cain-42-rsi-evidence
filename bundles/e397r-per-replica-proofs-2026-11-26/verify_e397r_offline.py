#!/usr/bin/env python3
"""E397-R auditor: four replica logs, per-entry inclusion proofs and a quorum-committed root."""
import hashlib, json, sys
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def leaf(h): return sha(("leaf|" + h).encode())
def node(l, r): return sha(("node|" + l + r).encode())
def root(hashes):
    level = [leaf(h) for h in hashes]
    if not level: return sha(b"")
    while len(level) > 1:
        level = [node(level[i], level[i+1]) if i+1 < len(level) else level[i]
                 for i in range(0, len(level), 2)]
    return level[0]
def verify(h, path, r):
    x = leaf(h)
    for side, s in path:
        x = node(s, x) if side == "L" else node(x, s)
    return x == r
def base(e):
    return {"schema": "cain42.memory.entry.v7", "seq": int(e["seq"]), "tenant": e["tenant"],
            "agent": e["agent"], "key": e["key"], "value": e["value"], "prev": e["prev"],
            "created_at": float(e["created_at"])}

def main() -> int:
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    for cand in (d, Path(__file__).resolve().parent,
                 Path(__file__).resolve().parents[3] / "scripts" / "cain42_bft"):
        if (Path(cand) / "verify_qaas_receipt.py").exists():
            sys.path.insert(0, str(cand)); break
    import verify_qaas_receipt as V
    exp = json.loads((d / "EXPORT.json").read_text())
    mem = json.loads((d / "MEMBERSHIP.json").read_text())
    checks = []
    def ck(n, ok): checks.append((n, bool(ok)))
    ck("schema", exp.get("schema") == "cain42.e397r.export.v1")
    reps = exp["replicas"]
    ck("four replicas", set(reps) == {"r0", "r1", "r2", "r3"})
    ck("four entries each", all(len(v) == 4 for v in reps.values()))
    hashes = {n: [e["entry_hash"] for e in v] for n, v in reps.items()}
    ck("replicas identical", len({tuple(h) for h in hashes.values()}) == 1)
    broken, sigs = 0, 0
    for n, entries in reps.items():
        prev = ""
        for e in entries:
            pub = exp["agents"].get(e["agent"])
            payload = canon(base(e))
            ok = e["prev"] == prev and bool(pub) and sha(payload + bytes.fromhex(e["sig"])) == e["entry_hash"]
            if ok:
                try:
                    Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(bytes.fromhex(e["sig"]), payload)
                    sigs += 1
                except (InvalidSignature, ValueError):
                    ok = False
            if not ok: broken += 1
            prev = e["entry_hash"]
    ck("chains intact", broken == 0)
    ck("signatures", sigs == 16)
    r0 = reps["r0"]
    ck("root recomputed", root([e["entry_hash"] for e in r0]) == exp["root"])
    rec = exp["receipt"]
    ck("receipt verifies", V.verify_receipt(rec, pin=V.Q.h(mem), digest=exp["root"])["verdict"] == "NOTARIZED")
    okp = 0
    for n in reps:
        for i, e in enumerate(reps[n]):
            if i < len(exp["proofs"][n]) and verify(e["entry_hash"], exp["proofs"][n][i], exp["root"]):
                okp += 1
    ck("all proofs verify", okp == 16)
    ck("single replica proofs", all(verify(reps["r0"][i]["entry_hash"], exp["proofs"]["r0"][i], exp["root"])
                                    for i in range(4)))
    bad = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1

if __name__ == "__main__":
    sys.exit(main())
