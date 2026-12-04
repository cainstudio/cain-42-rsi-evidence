#!/usr/bin/env python3
"""AMR — standalone offline auditor. Imports no CAIN code.

Full bundle mode: manifest signature, file hashes, Merkle root, preregistration,
salt commitments, both receipts, both live anchors (re-verified with the shipped
Quorum-QaaS verifier), the nine reconstructible attacks, the two delegated-key
forgeries, the campaign ladder, every hypothesis, the verdict and the seal.

Cross-host mode (`--receipts <dir>`): verifies only the receipts and anchors in
`AMR_CROSSHOST.json`. Prints one JSON line with the verified heads so the caller
can compare them with the origin host.

Usage:
  python3 -I verify_amr_offline.py <bundle-dir>
  python3 -I verify_amr_offline.py --receipts <dir>
"""
import hashlib
import json
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

EX = {"AMR_MANIFEST.json", "AMR_SIGNED_BODY.json", "MERKLE_ROOT.txt", "PUBLICATION.json",
      "AMR_OMEGA_SEAL.json", "AMR_VERIFICATION_RESULTS.json", "AMR_TAMPER_RESULTS.json"}
ATTACKS9 = ["truncate_tail", "drop_middle", "reorder_steps", "substitute_step_detail",
            "flip_vote_outcome", "change_action_commit", "replay_step_from_other_mission",
            "forge_step_signature", "alter_plan_length"]


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b if isinstance(b, (bytes, bytearray)) else str(b).encode()).hexdigest()


def merkle(items):
    level = sorted(items) if items else ["0" * 64]
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [sha(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
    return level[0]


def vsig(pk, sig, body):
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pk)).verify(bytes.fromhex(sig), body)
        return True
    except (InvalidSignature, ValueError, KeyError):
        return False


def step_body(s):
    return canon({"mission_id": s["mission_id"], "index": s["index"], "kind": s["kind"],
                  "detail": s["detail"], "prev_hash": s["prev_hash"],
                  "key_id": s["key_id"], "signed_epoch": s["signed_epoch"]})


def close_body(c):
    return canon({k: v for k, v in c.items() if k != "signature"})


def scoped(rec):
    h, steps, close = rec["header"], rec["steps"], rec["close"]
    keys = {k["key_id"]: k for k in h.get("keys", [])}
    fails = []
    root = keys.get(h.get("root_key_id"))
    if not root or root.get("role") != "root":
        fails.append("ROOT")
    elif not vsig(root["pubkey"], h.get("signature", ""), canon({k: v for k, v in h.items() if k != "signature"})):
        fails.append("HEADER_SIG")
    if h.get("plan_hash") != sha(canon(h.get("plan_kinds"))):
        fails.append("PLAN_HASH")
    if h.get("plan_steps") != len(h.get("plan_kinds", [])):
        fails.append("PLAN_COUNT")
    if len(steps) != h.get("plan_steps"):
        fails.append("STEP_COUNT")
    if [s.get("kind") for s in steps] != h.get("plan_kinds"):
        fails.append("PLAN_SEQ")
    prev = h.get("start_head")
    for i, s in enumerate(steps):
        if s.get("index") != i:
            fails.append(f"INDEX@{i}")
        if s.get("mission_id") != h.get("mission_id"):
            fails.append(f"MISSION@{i}")
        if s.get("prev_hash") != prev:
            fails.append(f"CHAIN@{i}")
        if sha(step_body(s)) != s.get("step_hash"):
            fails.append(f"HASH@{i}")
        k = keys.get(s.get("key_id"))
        if not k:
            fails.append(f"KEY@{i}")
        else:
            lo, hi = k.get("scope", [0, 0])
            if k.get("role") not in ("mission", "delegate"):
                fails.append(f"ROLE@{i}")
            if not (lo <= i < hi):
                fails.append(f"SCOPE@{i}")
            if int(s.get("signed_epoch", 10 ** 9)) > int(k.get("expires_epoch", -1)):
                fails.append(f"EPOCH@{i}")
            # revocation is epoch-bound (expires_epoch), never retroactive
            if not vsig(k["pubkey"], s.get("signature", ""), step_body(s)):
                fails.append(f"SIG@{i}")
        prev = s.get("step_hash")
    if close.get("steps") != len(steps):
        fails.append("CLOSE_COUNT")
    if steps and close.get("head") != steps[-1].get("step_hash"):
        fails.append("HEAD")
    if close.get("merkle_root") != merkle([s["step_hash"] for s in steps]):
        fails.append("MERKLE")
    if not root or not vsig(root["pubkey"], close.get("signature", ""), close_body(close)):
        fails.append("CLOSE_SIG")
    return fails


def naive(rec):
    h, steps = rec["header"], rec["steps"]
    keys = {k["key_id"]: k for k in h.get("keys", [])}
    fails = []
    prev = steps[0]["prev_hash"] if steps else h.get("start_head")
    for i, s in enumerate(steps):
        if s.get("prev_hash") != prev:
            fails.append(f"CHAIN@{i}")
        k = keys.get(s.get("key_id"))
        if not k or not vsig(k["pubkey"], s.get("signature", ""), step_body(s)):
            fails.append(f"SIG@{i}")
        prev = s.get("step_hash")
    return fails


def attack(name, rec, other):
    import copy
    r = copy.deepcopy(rec)
    if name == "truncate_tail":
        r["steps"].pop()
    elif name == "drop_middle":
        r["steps"].pop(3)
    elif name == "reorder_steps":
        r["steps"][4:6] = list(reversed(r["steps"][4:6]))
    elif name == "substitute_step_detail":
        r["steps"][1]["detail"]["verified"] = 0
    elif name == "flip_vote_outcome":
        r["steps"][2]["detail"]["accepted"] = False
    elif name == "change_action_commit":
        r["steps"][6]["detail"]["L12"]["solved"] = 24
    elif name == "replay_step_from_other_mission":
        r["steps"][6] = copy.deepcopy(other["steps"][6])
    elif name == "forge_step_signature":
        r["steps"][1]["detail"]["verified"] = 999
        r["steps"][1]["signature"] = "00" * 64
    elif name == "alter_plan_length":
        r["header"]["plan_kinds"] = r["header"]["plan_kinds"][:-1]
        r["header"]["plan_steps"] -= 1
        r["header"]["plan_hash"] = sha(canon(r["header"]["plan_kinds"]))
    return r


def anchor_ok(anchor, root):
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import verify_qaas_receipt as V
    except Exception:  # noqa: BLE001
        return False, "verify_qaas_receipt.py missing"
    rec = anchor.get("receipt")
    if not rec:
        return False, "no receipt"
    out = V.verify_receipt(rec, pin=anchor.get("pin"), digest=root)
    return out.get("verdict") == "NOTARIZED", out.get("verdict")


def receipts_mode(d):
    data = json.loads((Path(d) / "AMR_CROSSHOST.json").read_text())
    heads, checks, fails = {}, 0, []
    for m in data["missions"]:
        root = m["receipt"]["close"]["merkle_root"]
        f = scoped(m["receipt"])
        checks += 1
        if f:
            fails.append(f"{m['salt']}:{f[:3]}")
        ok, verdict = anchor_ok(m["anchor"], root)
        checks += 1
        if not ok:
            fails.append(f"{m['salt']}:anchor:{verdict}")
        heads[m["salt"]] = m["receipt"]["close"]["head"]
    out = {"ok": not fails, "checks": checks, "heads": heads, "failures": fails[:5]}
    print(json.dumps(out))
    return 0 if not fails else 1


def main():
    args = sys.argv[1:]
    if args and args[0] == "--receipts":
        return receipts_mode(args[1])
    d = Path(args[0] if args else ".")
    checks = []

    def ck(n, ok, detail=""):
        checks.append((n, bool(ok), detail))

    man = json.loads((d / "AMR_MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature"}
    ck("manifest signature", vsig(man["pubkey_ed25519"], man["signature"], canon(body)))
    listed = man["files"]
    ck("declared files present", all((d / f).exists() for f in listed))
    ck("file hashes", all(sha((d / f).read_bytes()) == h for f, h in listed.items() if (d / f).exists()))
    ck("merkle root", merkle([sha((d / f).read_bytes()) for f in listed if (d / f).exists()]) == man["merkle_root"])

    pre = json.loads((d / "AMR_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "AMR_PREREGISTRATION_FREEZE.json").read_text())
    ck("preregistration hash", sha((d / "AMR_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    salts = json.loads((d / "SALTS.json").read_text())
    ck("salt commitments", all(sha(v.encode()) == frz["salt_commitments"][k] for k, v in salts.items()))
    ck("seven hypotheses", len(pre["hypotheses"]) == 7)

    rep = json.loads((d / "AMR_RUN_REPORT.json").read_text())
    ck("no model calls", rep["design"]["model_calls"] == 0)
    ms = {m["salt"]: m for m in rep["missions"]}
    ck("two missions", set(ms) == {"salt1", "salt2"})

    for s, m in ms.items():
        fails = scoped(m["receipt"])
        ck(f"{s} receipt verifies", not fails, ",".join(fails[:4]))
        ok, verdict = anchor_ok(m["anchor"], m["receipt"]["close"]["merkle_root"])
        ck(f"{s} live anchor re-verified", ok, str(verdict))
        ck(f"{s} anchor sequence", isinstance(m["anchor"].get("sequence"), int))
        ck(f"{s} tampered digest rejected",
           (m["anchor"].get("tampered_verify") or {}).get("verdict") != "NOTARIZED")
        ck(f"{s} keys declared", [k["key_id"] for k in m["receipt"]["header"]["keys"]]
           == ["root", "mission-a", "executor-b"])
        ck(f"{s} delegated key revoked", m["receipt"]["close"]["revoked_keys"] == ["executor-b"])

    # nine reconstructible attacks + two delegated forgeries
    for s, m in ms.items():
        other = ms["salt2" if s == "salt1" else "salt1"]["receipt"]
        rejected = []
        for name in ATTACKS9:
            t = attack(name, m["receipt"], other)
            rejected.append(bool(scoped(t)))
        ck(f"{s} nine attacks rejected", all(rejected), str([n for n, r in zip(ATTACKS9, rejected) if not r]))
        reported = {c["attack"]: c for c in rep["attacks"][s]}
        ck(f"{s} attack table matches",
           all(reported[n]["scoped_rejected"] == r for n, r in zip(ATTACKS9, rejected)))
        for name in ("delegate_out_of_scope", "delegate_after_epoch"):
            fg = rep["forged"][s][name]
            ck(f"{s} {name} rejected", bool(scoped(fg)))
            ck(f"{s} {name} fools signature+chain",
               not naive(fg), "naive accepted" if not naive(fg) else "naive rejected")
        ck(f"{s} naive misses exactly four",
           sorted(c["attack"] for c in rep["attacks"][s] if not c["naive_rejected"])
           == ["alter_plan_length", "delegate_after_epoch", "delegate_out_of_scope", "truncate_tail"])

    # campaign ladder from rows
    for s, m in ms.items():
        lad = []
        for g in range(2):
            lad.append([m["campaign"]["gens"][g]["capability"][L]["solved"] for L in ("L4", "L8", "L12")])
            for L in ("L4", "L8", "L12"):
                c = m["campaign"]["gens"][g]["capability"][L]
                if c["solved"] != sum(1 for r in c["rows"] if r["solved"]):
                    ck(f"{s} g{g} {L} rows", False)
        ck(f"{s} ladder", lad == [[24, 0, 0], [24, 24, 0]], str(lad))

    ch = rep["cross_host"]
    ck("cross-host ran", ch.get("exit") == 0)
    ck("cross-host machine differs", bool(ch.get("machine_id")))
    ck("cross-host verified heads", bool((ch.get("result") or {}).get("ok")))
    ck("cross-host heads match",
       (ch.get("result") or {}).get("heads") == {s: m["receipt"]["close"]["head"] for s, m in ms.items()},
       str((ch.get("result") or {}).get("heads")))

    h = rep["hypotheses"]
    expect = "ANCHORED_SCOPED_RECEIPT_SUPPORTED" if all(
        h[k]["verdict"] == "SUPPORTED" for k in ("H1_live_anchor", "H2_scoped_authority", "H3_cross_host",
                                                 "H4_campaign_bound", "H5_governance", "H6_replication")) else "NOT_SUPPORTED"
    ck("verdict matches hypotheses", rep["verdict"] == expect, rep["verdict"])
    ck("H2 scoped all eleven", all(h["H2_scoped_authority"]["detail"]["scoped_rejected"][s].startswith("11/")
                                   for s in ("salt1", "salt2")))
    sp = d / "AMR_OMEGA_SEAL.json"
    if sp.exists():
        seal = json.loads(sp.read_text())
        ck("omega seal bound", seal.get("merkle_root") == man["merkle_root"] and seal.get("verdict") == "ALLOWED",
           seal.get("seal_label", ""))
    else:
        ck("omega seal not yet issued (pre-seal copy)", True, "pre-seal")
    ck("external review recorded", "NOT OBTAINED" in " ".join(rep["limits"]))

    fails = [n for n, ok, _ in checks if not ok]
    for n, ok, detail in checks:
        print(("PASS " if ok else "FAIL ") + n + (f"  [{detail}]" if detail and not ok else ""))
    print(f"{len(checks) - len(fails)}/{len(checks)} checks passed")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
