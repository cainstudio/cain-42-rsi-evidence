#!/usr/bin/env python3
"""E354-P standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
CELLS = 8
EX = {"E354P_MANIFEST.json", "E354P_SIGNED_BODY.json", "E354P_VERIFICATION_RESULTS.json",
      "E354P_TAMPER_RESULTS.json", "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json",
      "E354P_OMEGA_SEAL.json"}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def chain(rows):
    prev = "0" * 64
    out = []
    for r in rows:
        hh = sha((prev + sha(canon(r))).encode())
        out.append({"i": len(out), "prev": prev, "hash": hh})
        prev = hh
    return out


def chain_ok(ch):
    prev = "0" * 64
    for i, x in enumerate(ch):
        if x["i"] != i or x["prev"] != prev:
            return False
        prev = x["hash"]
    return True


def merkle(paths):
    leaves = sorted(sha(p.read_bytes()) for p in paths)
    if not leaves:
        return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0]


def summarize(rows):
    n = len(rows)
    s = {"cells": n}
    px = [r["arms"]["PARITY"] for r in rows]
    s["parity"] = {"matched": sum(1 for a in px if a["parity"]), "cells": n}
    ok = [r["arms"]["OK"]["results"] for r in rows]
    s["ok"] = {"cells": n,
               "first_three": sum(1 for q in ok if all(x.get("ok") for x in q[:3])),
               "fourth_refused": sum(1 for q in ok
                                     if q[3].get("reason") == "LIFT_QUOTA_EXHAUSTED"),
               "policy_hash": sum(1 for q in ok
                                  if all(x.get("policy_hash") for x in q[:3]))}
    def refused(arm):
        xs = [r["arms"][arm]["results"][0] for r in rows]
        return {"refused": sum(1 for x in xs
                               if x.get("ok") is False
                               and str(x.get("reason", "")).startswith("POLICY_INVALID")), "cells": n}
    s["no_admin"] = refused("NO_ADMIN")
    s["admin_only"] = refused("ADMIN_ONLY")
    s["tampered"] = refused("TAMPERED")
    cb = [r["arms"]["CHAINBIND"]["results"] for r in rows]
    s["chainbind"] = {"cells": n,
                      "both_ok": sum(1 for c in cb if all(x["lift"].get("ok") for x in c)),
                      "distinct_hashes": sum(1 for c in cb
                                             if c[0]["lift"].get("policy_hash")
                                             and c[1]["lift"].get("policy_hash")
                                             and c[0]["lift"]["policy_hash"] != c[1]["lift"]["policy_hash"])}
    s["no_policy"] = {"accepted": sum(1 for r in rows
                                      if r["arms"]["NO_POLICY"]["results"][0].get("ok")), "cells": n}
    return s


def ledger_check(rows):
    prev = ""
    ok = True
    v2 = v1 = 0
    for l in rows:
        base = "|".join([prev, l["statement_hash"], l["principal"],
                         repr(float(l["revocation_epoch"])), repr(float(l["not_after"])),
                         json.dumps(json.loads(l["approvers"])), l["reason"], l["ticket"]])
        if l.get("policy_hash"):
            entry = sha(("v2|" + base + "|" + l["policy_hash"]).encode())
            v2 += 1
        else:
            entry = sha(base.encode())
            v1 += 1
        ok &= (entry == l["entry_hash"] and l["prev_hash"] == prev)
        prev = l["entry_hash"]
    return {"chain_ok": bool(ok), "v2": v2, "v1": v1, "entries": len(rows)}


def decide(s, lc):
    h1 = (s["ok"]["first_three"] == CELLS and s["ok"]["fourth_refused"] == CELLS
          and s["ok"]["policy_hash"] == CELLS)
    h2 = s["no_admin"]["refused"] == CELLS
    h3 = s["admin_only"]["refused"] == CELLS
    h4 = s["tampered"]["refused"] == CELLS
    h5 = lc["chain_ok"] and lc["v2"] > 0 and lc["v1"] > 0
    h6 = s["chainbind"]["both_ok"] == CELLS and s["chainbind"]["distinct_hashes"] == CELLS
    h7 = s["no_policy"]["accepted"] == CELLS
    h8 = s["parity"]["matched"] == CELLS
    vals = {"H1_admin_signed_policy_enforces": h1, "H2_no_admin_refused": h2,
            "H3_admin_only_refused": h3, "H4_tampered_refused": h4,
            "H5_ledger_binds_policy_hash": h5, "H6_two_policies_bound": h6,
            "H7_no_policy_v1": h7, "H8_parity": h8}
    verdict = ("POLICY_BOUND_LEDGER" if all(vals.values()) else "NOT_SUPPORTED")
    return vals, verdict


def main() -> int:
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    rep = json.loads((d / "E354P_RUN_REPORT.json").read_text())
    pre = json.loads((d / "E354P_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E354P_PREREGISTRATION_FREEZE.json").read_text())
    salts = json.loads((d / "E354P_SALT_REVEALED.json").read_text())
    ext = json.loads((d / "E354P_EXTERNAL_REVIEW_STATUS.json").read_text())
    dev = json.loads((d / "E354P_DEVIATIONS.json").read_text())
    man = json.loads((d / "E354P_MANIFEST.json").read_text())
    pubs = rep["approvers_public"]
    checks = []

    def ck(name, ok):
        checks.append((name, bool(ok)))

    ck("schema", rep["schema"] == "cain42.e354p.run_report.v1")
    ck("evolution", rep["evolution"] == "E354-P")
    ck("status line", rep["status"] == S)
    ck("prereg hash", sha((d / "E354P_PREREGISTRATION.json").read_bytes())
       == frz["preregistration_sha256"])
    ck("salt commitments", all(sha(bytes.fromhex(salts[k])) == v
                               for k, v in pre["salt_commitment_sha256"].items()))
    ck("approver commitment", sha(canon(pubs)) == pre["approvers_commitment_sha256"])
    ck("two salts", set(rep["sets"]) == {"primary", "replication"})
    allr = []
    for salt in ("primary", "replication"):
        rows = rep["sets"][salt]["rows"]
        ck(f"{salt} 4 cells", len(rows) == 4)
        allr += rows
    ck("pooled 8 cells", len(allr) == CELLS)

    ok_par = ok_ok = ok_na = ok_ao = ok_t = ok_cb = ok_np = True
    for r in allr:
        a = r["arms"]
        if set(a) != {"PARITY", "OK", "NO_ADMIN", "ADMIN_ONLY", "TAMPERED",
                      "CHAINBIND", "NO_POLICY"}:
            ok_par = False
            continue
        ok_par &= a["PARITY"]["parity"] is True
        q = a["OK"]["results"]
        ok_ok &= (all(x.get("ok") and x.get("policy_hash") for x in q[:3])
                  and q[3].get("reason") == "LIFT_QUOTA_EXHAUSTED")
        ok_na &= str(a["NO_ADMIN"]["results"][0].get("reason", "")).startswith("POLICY_INVALID")
        ok_ao &= str(a["ADMIN_ONLY"]["results"][0].get("reason", "")).startswith("POLICY_INVALID")
        ok_t &= str(a["TAMPERED"]["results"][0].get("reason", "")).startswith("POLICY_INVALID")
        cb = a["CHAINBIND"]["results"]
        ok_cb &= (cb[0]["lift"].get("ok") is True and cb[1]["lift"].get("ok") is True
                  and cb[0]["lift"].get("policy_hash") != cb[1]["lift"].get("policy_hash"))
        ok_np &= a["NO_POLICY"]["results"][0].get("ok") is True
    for name, val in (("parity", ok_par), ("ok", ok_ok), ("no admin", ok_na),
                      ("admin only", ok_ao), ("tampered", ok_t), ("chainbind", ok_cb),
                      ("no policy", ok_np)):
        ck(f"{name} per cell", val)

    lc = ledger_check(rep["ledger"])
    ck("ledger recomputed", lc == rep["ledger_check"])
    ck("ledger v2 + v1 chained", lc["chain_ok"] and lc["v2"] > 0 and lc["v1"] > 0)

    # Chainbind must bind the canonical hashes of pa/pb.
    try:
        pa_hash = sha(canon(rep["policies"]["pa"]["statement"]))
        pb_hash = sha(canon(rep["policies"]["pb"]["statement"]))
        cb_ok = True
        for r in allr:
            cb = r["arms"]["CHAINBIND"]["results"]
            cb_ok &= ({cb[0]["lift"].get("policy_hash"), cb[1]["lift"].get("policy_hash")}
                      == {pa_hash, pb_hash})
        ck("chainbind hashes match policies", cb_ok)
    except Exception as e:  # noqa: BLE001
        ck(f"chainbind hashes ({type(e).__name__})", False)

    # Policy signatures: ok/pa/pb need alice+bob+carol; no_admin lacks carol; admin_only lacks approvers.
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        def good_sigs(doc):
            st = doc["statement"]
            payload = canon(st)
            n = 0
            for name in set(st["approvers"]) | {st.get("policy_admin", "")}:
                sig = doc["signatures"].get(name)
                if not sig:
                    continue
                try:
                    Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubs[name])) \
                        .verify(bytes.fromhex(sig), payload)
                    n += 1
                except Exception:  # noqa: BLE001
                    pass
            return n
        ck("ok policy 3 valid signatures", good_sigs(rep["policies"]["ok"]) == 3)
        ck("pa/pb policies 3 valid", good_sigs(rep["policies"]["pa"]) == 3
           and good_sigs(rep["policies"]["pb"]) == 3)
        ck("no_admin missing admin", good_sigs(rep["policies"]["no_admin"]) == 2)
        ck("admin_only missing approvers", good_sigs(rep["policies"]["admin_only"]) == 1)
        ck("tampered signature invalid", good_sigs(rep["policies"]["tampered"]) < 3)
    except Exception as e:  # noqa: BLE001
        ck(f"policy signatures ({type(e).__name__})", False)

    pooled = summarize(allr)
    prim = summarize(rep["sets"]["primary"]["rows"])
    rep_s = summarize(rep["sets"]["replication"]["rows"])
    ck("pooled summary recomputed", pooled == rep["summaries"]["all"])
    ck("primary summary recomputed", prim == rep["summaries"]["primary"])
    ck("replication summary recomputed", rep_s == rep["summaries"]["replication"])
    vals, verdict = decide(pooled, lc)
    ck("pooled verdict recomputed", verdict == rep["verdict"])
    ck("pooled hypotheses recomputed", all(rep["hypotheses"][k]["verdict"]
                                           == ("SUPPORTED" if v else "NOT_SUPPORTED")
                                           for k, v in vals.items()))
    ck("replication direction", rep_s["ok"]["fourth_refused"] == 4
       and rep_s["no_admin"]["refused"] == 4 and rep_s["admin_only"]["refused"] == 4
       and rep_s["chainbind"]["distinct_hashes"] == 4 and rep_s["parity"]["matched"] == 4)
    ck("external review blocked", rep["hypotheses"]["H9_external_review"]["verdict"] == "BLOCKED"
       and ext["status"] == "NOT_OBTAINED")
    ck("deviations recorded", isinstance(dev.get("deviations"), list))
    ck("model calls zero", rep["resources"]["model_calls"] == 0
       and rep["resources"]["api_spend_usd"] == 0.0)
    ck("limits present", len(rep["limits"]) >= 6)
    ck("policy admin declared", "policy_admin" in
       (d / "E354P_PREREGISTRATION.json").read_text())

    for salt, fname in (("primary", "E354P_CHAIN_PRIMARY.json"),
                        ("replication", "E354P_CHAIN_REPLICATION.json")):
        ch = json.loads((d / fname).read_text())["chain"]
        rows = rep["sets"][salt]["rows"]
        ck(f"{salt} chain", chain_ok(ch) and len(ch) == len(rows) and ch == chain(rows))

    HEAD = ("parity", "ok", "no_admin", "admin_only", "tampered", "chainbind", "no_policy")
    ck("headline matches report", all(man["headline"][k] == pooled[k] for k in HEAD)
       and man["headline"]["verdict"] == rep["verdict"])
    files = sorted(p for p in d.rglob("*") if p.is_file()
                   and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts
                   and not p.name.endswith(("-wal", "-shm")))
    ck("manifest files", man["files"] == {str(p.relative_to(d)): sha(p.read_bytes())
                                         for p in files})
    ck("merkle root", man["merkle_root"] == merkle(files))
    try:
        from cryptography.hazmat.primitives import serialization
        pk = serialization.load_pem_public_key((d / "E354P_PUBKEY.pem").read_bytes()) \
            if (d / "E354P_PUBKEY.pem").exists() else None
        if pk is None:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
            pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
        pk.verify(bytes.fromhex(man["signature"]),
                  canon({k: v for k, v in man.items() if k != "signature"}))
        ck("manifest signature", True)
    except Exception as e:  # noqa: BLE001
        ck(f"manifest signature ({type(e).__name__})", False)

    ck("engine source withheld", not any(
        p.name in ("run.py", "worker.py", "learner.py", "certificate.py", "build_seq.py",
                   "mcp_proxy.py", "jit_capability.py")
        or "cain2027" in p.parts for p in d.rglob("*") if p.is_file()))
    ck("status in public summary", S in (d / "E354P_PUBLIC_SUMMARY.md").read_text())

    bad = [n_ for n_, ok in checks if not ok]
    for n_, ok in checks:
        print(("PASS " if ok else "FAIL ") + n_)
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
