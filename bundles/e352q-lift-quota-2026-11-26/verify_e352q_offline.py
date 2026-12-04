#!/usr/bin/env python3
"""E352-Q standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Recomputes the pooled summary/verdict, checks the quota and window arms, rebuilds both hash
chains, and re-verifies the Ed25519 signatures on all 48 successful lifts.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
CELLS = 8
EX = {"E352Q_MANIFEST.json", "E352Q_SIGNED_BODY.json", "E352Q_VERIFICATION_RESULTS.json",
      "E352Q_TAMPER_RESULTS.json", "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json",
      "E352Q_OMEGA_SEAL.json"}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def lift_bytes(st):
    return json.dumps(st, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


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
    qs = [r["arms"]["QUOTA"]["results"] for r in rows]
    s["quota"] = {"cells": n,
                  "first_three_ok": sum(1 for q in qs
                                        if all(x["lift"].get("ok") for x in q[:3])),
                  "fourth_refused": sum(1 for q in qs
                                        if q[3]["lift"].get("reason") == "LIFT_QUOTA_EXHAUSTED"),
                  "repeated_flag": sum(1 for q in qs
                                       if q[2]["lift"].get("repeated_cycle") is True
                                       and q[0]["lift"].get("repeated_cycle") is False
                                       and q[1]["lift"].get("repeated_cycle") is False)}
    ws = [r["arms"]["WINDOW"]["results"] for r in rows]
    s["window"] = {"cells": n,
                   "third_refused": sum(1 for w in ws
                                        if w[2]["lift"].get("reason") == "LIFT_WINDOW_EXHAUSTED"),
                   "fourth_allowed": sum(1 for w in ws if w[3]["lift"].get("ok"))}
    s["lifts_expected"] = 6 * n
    return s


def ledger_check(events, lifts):
    ev_ok = True
    prev = ""
    for e in events:
        payload = "|".join([prev, e["principal"], repr(float(e["not_before"])),
                            e["reason"], repr(float(e["created_at"]))])
        ev_ok &= (sha(payload.encode()) == e["entry_hash"] and e["prev_hash"] == prev)
        prev = e["entry_hash"]
    lift_ok = True
    prev = ""
    for l in lifts:
        payload = "|".join([prev, l["statement_hash"], l["principal"],
                            repr(float(l["revocation_epoch"])), repr(float(l["not_after"])),
                            json.dumps(json.loads(l["approvers"])), l["reason"], l["ticket"]])
        lift_ok &= (sha(payload.encode()) == l["entry_hash"] and l["prev_hash"] == prev)
        lift_ok &= bool(l["reason"].strip()) and bool(l["ticket"].strip())
        lift_ok &= len(json.loads(l["approvers"])) >= 2
        prev = l["entry_hash"]
    return {"event_chain_ok": bool(ev_ok), "event_count": len(events),
            "lift_chain_ok": bool(lift_ok), "lift_count": len(lifts),
            "counts_ok": len(events) == 64 and len(lifts) == 48}


def decide(s, lc):
    h1 = s["quota"]["first_three_ok"] == CELLS and s["quota"]["fourth_refused"] == CELLS
    h2 = s["quota"]["repeated_flag"] == CELLS
    h3 = s["window"]["third_refused"] == CELLS and s["window"]["fourth_allowed"] == CELLS
    h4 = lc["event_chain_ok"] and lc["lift_chain_ok"] and lc["counts_ok"]
    h5 = s["parity"]["matched"] == CELLS
    vals = {"H1_lifetime_quota": h1, "H2_repeated_cycle_flag": h2,
            "H3_rolling_window": h3, "H4_event_ledger": h4, "H5_parity": h5}
    verdict = ("LIFT_QUOTA_ENFORCED" if all(vals.values()) else "NOT_SUPPORTED")
    return vals, verdict


def main() -> int:
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    rep = json.loads((d / "E352Q_RUN_REPORT.json").read_text())
    pre = json.loads((d / "E352Q_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "E352Q_PREREGISTRATION_FREEZE.json").read_text())
    salts = json.loads((d / "E352Q_SALT_REVEALED.json").read_text())
    ext = json.loads((d / "E352Q_EXTERNAL_REVIEW_STATUS.json").read_text())
    dev = json.loads((d / "E352Q_DEVIATIONS.json").read_text())
    man = json.loads((d / "E352Q_MANIFEST.json").read_text())
    pubs = rep["approvers_public"]
    checks = []

    def ck(name, ok):
        checks.append((name, bool(ok)))

    ck("schema", rep["schema"] == "cain42.e352q.run_report.v1")
    ck("evolution", rep["evolution"] == "E352-Q")
    ck("status line", rep["status"] == S)
    ck("prereg hash", sha((d / "E352Q_PREREGISTRATION.json").read_bytes())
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

    ok_par = ok_q = ok_w = True
    for r in allr:
        a = r["arms"]
        if set(a) != {"PARITY", "QUOTA", "WINDOW"}:
            ok_par = False
            continue
        ok_par &= a["PARITY"]["parity"] is True
        q = a["QUOTA"]["results"]
        ok_q &= (all(x["lift"].get("ok") for x in q[:3])
                 and q[3]["lift"].get("reason") == "LIFT_QUOTA_EXHAUSTED"
                 and q[2]["lift"].get("repeated_cycle") is True
                 and q[0]["lift"].get("repeated_cycle") is False
                 and q[1]["lift"].get("repeated_cycle") is False)
        w = a["WINDOW"]["results"]
        ok_w &= (all(x["lift"].get("ok") for x in w[:2])
                 and w[2]["lift"].get("reason") == "LIFT_WINDOW_EXHAUSTED"
                 and w[3]["lift"].get("ok") is True)
    ck("parity per cell", ok_par)
    ck("quota per cell", ok_q)
    ck("window per cell", ok_w)

    lc = ledger_check(rep["events"], rep["lifts"])
    ck("ledger recomputed", lc == rep["ledger_check"])
    ck("ledgers chained and counted", lc["event_chain_ok"] and lc["lift_chain_ok"]
       and lc["event_count"] == 64 and lc["lift_count"] == 48)

    lifts = [x["lift"] for r in allr
             for arm in ("QUOTA", "WINDOW") for x in r["arms"][arm]["results"]
             if x["lift"].get("ok")]
    ck("48 lifts present", len(lifts) == 48)
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        good = 0
        for L in lifts:
            st, sigs = L["statement"], L["signatures"]
            payload = lift_bytes(st)
            names = sorted(st["approvers"])
            ok = (st["schema"] == "cain42.jit.revocation_lift.v2"
                  and bool(st.get("reason", "").strip()) and bool(st.get("ticket", "").strip())
                  and len(set(names)) >= 2
                  and hashlib.sha256(payload).hexdigest() == L["statement_hash"])
            for name in names:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubs[name])) \
                    .verify(bytes.fromhex(sigs[name]), payload)
            if ok:
                good += 1
        ck("48 lift signatures verified", good == 48)
    except Exception as e:  # noqa: BLE001
        ck(f"lift signatures ({type(e).__name__})", False)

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
    ck("replication direction", rep_s["quota"]["fourth_refused"] == 4
       and rep_s["window"]["third_refused"] == 4 and rep_s["parity"]["matched"] == 4)
    ck("external review blocked", rep["hypotheses"]["H6_external_review"]["verdict"] == "BLOCKED"
       and ext["status"] == "NOT_OBTAINED")
    ck("deviations recorded", isinstance(dev.get("deviations"), list))
    ck("model calls zero", rep["resources"]["model_calls"] == 0
       and rep["resources"]["api_spend_usd"] == 0.0)
    ck("limits present", len(rep["limits"]) >= 6)
    ck("quota declared", "CAIN_JIT_LIFTS_PER_PRINCIPAL" in
       (d / "E352Q_PREREGISTRATION.json").read_text())

    for salt, fname in (("primary", "E352Q_CHAIN_PRIMARY.json"),
                        ("replication", "E352Q_CHAIN_REPLICATION.json")):
        ch = json.loads((d / fname).read_text())["chain"]
        rows = rep["sets"][salt]["rows"]
        ck(f"{salt} chain", chain_ok(ch) and len(ch) == len(rows) and ch == chain(rows))

    HEAD = ("parity", "quota", "window")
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
        pk = serialization.load_pem_public_key((d / "E352Q_PUBKEY.pem").read_bytes()) \
            if (d / "E352Q_PUBKEY.pem").exists() else None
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
    ck("status in public summary", S in (d / "E352Q_PUBLIC_SUMMARY.md").read_text())

    bad = [n_ for n_, ok in checks if not ok]
    for n_, ok in checks:
        print(("PASS " if ok else "FAIL ") + n_)
    print(f"{len(checks) - len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
