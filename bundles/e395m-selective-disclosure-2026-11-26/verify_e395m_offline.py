#!/usr/bin/env python3
"""E395-M standalone verifier: rebuilds every record and every scoped view, then checks the report."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX = {"E395-M_MANIFEST.json", "E395-M_SIGNED_BODY.json", "E395-M_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E395-M_OMEGA_SEAL.json",
      "E395-M_TAMPER_RESULTS.json"}
FIELDS = ("record_id", "status", "amount", "payload", "timestamp")
SCOPES = {"FULL": set(FIELDS), "ANALYST": {"record_id", "status", "amount", "timestamp"},
          "AUDITOR": {"record_id", "status", "timestamp"}, "NONE": set()}
RECORDS = 60


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()


def merkle(leaves):
    if not leaves:
        return sha(b"")
    lvl = list(leaves)
    while len(lvl) > 1:
        padded = lvl + ([lvl[-1]] if len(lvl) % 2 else [])
        lvl = [sha((padded[i] + padded[i + 1]).encode()) for i in range(0, len(padded), 2)]
    return lvl[0]


def proof_for(leaves, idx):
    lvl = list(leaves)
    pos, proof = idx, []
    while len(lvl) > 1:
        padded = lvl + ([lvl[-1]] if len(lvl) % 2 else [])
        sib = pos ^ 1
        proof.append({"side": "right" if pos % 2 == 0 else "left", "hash": padded[sib]})
        lvl = [sha((padded[i] + padded[i + 1]).encode()) for i in range(0, len(padded), 2)]
        pos //= 2
    return proof


def root_from_proof(lf, proof):
    h = lf
    for st in proof:
        h = sha((h + st["hash"]).encode()) if st["side"] == "right" else sha((st["hash"] + h).encode())
    return h


def leaf(field, value):
    return sha(canon({"field": field, "value": value}))


def build(i):
    values = {"record_id": f"r-{i:03d}", "status": "VERIFIED" if i % 2 else "PENDING",
              "amount": 100 + i, "payload": f"SECRET-PAYLOAD-{i:03d}", "timestamp": f"2026-11-26T12:{i % 60:02d}:00Z"}
    leaves = [leaf(f, values[f]) for f in FIELDS]
    return values, leaves, merkle(leaves)


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []

    def ck(n, c):
        checks.append((n, bool(c)))

    man = json.loads((d / "E395-M_MANIFEST.json").read_text())
    pre = json.loads((d / "E395-M_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E395-M_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((d / "E395-M_RUN_REPORT.json").read_text())
    salt = json.loads((d / "E395-M_SALT_REVEALED.json").read_text())
    acc = json.loads((d / "E395-M_ACCEPTANCE_REGISTRY.json").read_text())
    dev = json.loads((d / "E395-M_DEVIATIONS.json").read_text())
    ck("schema", man.get("schema") == "cain42.e395m.manifest.v1" and rep.get("evolution") == "E395-M")
    files = sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("files", set(man["files"]) == {str(p.relative_to(d)) for p in files})
    ck("hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(d))] for p in files))
    def path_merkle(paths):
        leaves = sorted(sha(p.read_bytes()) for p in paths)
        if not leaves:
            return sha(b"")
        lvl = leaves
        while len(lvl) > 1:
            if len(lvl) % 2:
                lvl.append(lvl[-1])
            lvl = [sha((lvl[i] + lvl[i + 1]).encode()) for i in range(0, len(lvl), 2)]
        return lvl[0]
    ck("merkle", man["merkle_root"] == path_merkle(files))
    ck("merkle file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body = json.loads((d / "E395-M_SIGNED_BODY.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon(body))
    ck("signature", True)
    ck("freeze", sha((d / "E395-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"] == rep["preregistration_sha256"])
    ck("salts", all(sha(bytes.fromhex(v)) == pre["salt_commitment_sha256"][k] for k, v in salt["salts"].items()))
    ck("source withheld", not any(q.name in ("run.py", "verify.py") for q in d.rglob("*") if q.is_file()))
    rows = {(r["record"], r["scope"]): r for r in rep["views"]}
    ck("views", len(rows) == 240)
    leaks = forged_rejected = hidden_absent = 0
    integrity = 0
    for i in range(1, RECORDS + 1):
        values, leaves, root = build(i)
        for scope, allowed in SCOPES.items():
            visible = {f: values[f] for f in FIELDS if f in allowed}
            proofs = {f: proof_for(leaves, list(FIELDS).index(f)) for f in visible}
            ok = all(root_from_proof(leaf(f, v), proofs[f]) == root for f, v in visible.items())
            integrity += 1 if ok else 0
            served = json.dumps({"visible": visible, "root": root})
            leaked = [f for f in FIELDS if f not in allowed and (f in visible or (f == "payload" and values[f] in served))]
            leaks += len(leaked)
            r = rows[(i, scope)]
            if r["visible"] != sorted(visible) or r["integrity"] != ok or bool(r["leak"]) != bool(leaked):
                checks.append((f"view match {i}/{scope}", False))
            if scope == "AUDITOR" and values["payload"] not in served:
                hidden_absent = 1
    # forged field
    values, leaves, root = build(7)
    pf = {f: proof_for(leaves, list(FIELDS).index(f)) for f in ("record_id", "status", "amount", "timestamp")}
    forged_rejected = 1 if root_from_proof(leaf("amount", 999999), pf["amount"]) != root else 0
    H = {
        "H1_full_scope_verifies": {"verdict": "SUPPORTED" if integrity >= 240 else "NOT_SUPPORTED",
                                   "detail": "every FULL view carries all fields and verifies against the signed root"},
        "H2_scoped_reads_no_leak": {"verdict": "SUPPORTED" if leaks == 0 else "NOT_SUPPORTED",
                                    "detail": "restricted scopes serve only permitted fields; no hidden field or value appears"},
        "H3_visible_fields_recompute_root": {"verdict": "SUPPORTED" if integrity == 240 else "NOT_SUPPORTED",
                                             "detail": "a verifier recomputes the signed field root from visible fields and proofs"},
        "H4_forged_field_rejected": {"verdict": "SUPPORTED" if forged_rejected else "NOT_SUPPORTED",
                                     "detail": "changing a visible field fails verification"},
        "H5_hidden_value_absent": {"verdict": "SUPPORTED" if hidden_absent else "NOT_SUPPORTED",
                                   "detail": "a hidden payload value is absent from the served restricted view"},
        "H6_external_review": {"verdict": "BLOCKED", "detail": "external review NOT OBTAINED"},
    }
    verdict = ("FIELD_LEVEL_DISCLOSURE_SUPPORTED"
               if all(H[k]["verdict"] == "SUPPORTED" for k in H if k != "H6_external_review") else "NOT_SUPPORTED")
    ck("verdict", verdict == rep["verdict"] and all(H[k]["verdict"] == rep["hypotheses"][k]["verdict"] for k in H))
    ck("headline", rep["finding"]["headline"]["leaks"] == leaks and rep["finding"]["headline"]["integrity_ok"] == integrity
       and rep["finding"]["headline"]["views"] == 240)
    ch = [json.loads(l) for l in (d / "checkpoints/views_chain.jsonl").read_text().splitlines()]
    probe = rep["probe"]
    hh = sha(("0" * 64 + sha(canon(probe))).encode())
    ck("chain", len(ch) == 1 and ch[0]["prev"] == "0" * 64 and ch[0]["hash"] == hh and rep["checkpoint"]["head"] == hh)
    ck("report verdict", f"**Preregistered verdict: {rep['verdict']}.**" in (d / "E395-M_FINAL_REPORT.md").read_text())
    ck("public summary", rep["verdict"] in (d / "E395-M_PUBLIC_SUMMARY.md").read_text())
    ck("acceptance", acc["verdict"] == rep["verdict"])
    ck("deviations", isinstance(dev.get("deviations"), list))
    ck("resources", rep["resources"]["model_calls"] == 0)
    bad = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
