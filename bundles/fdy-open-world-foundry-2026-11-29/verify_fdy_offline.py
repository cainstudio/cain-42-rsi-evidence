#!/usr/bin/env python3
"""FDY standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Usage: python3 verify_fdy_offline.py <bundle_dir>

Checks: manifest signature, file hashes and Merkle root; salt commitments; every lineage's store
export (hash chain, Ed25519 signatures, principal-per-kind rule, no authority); that the
organism's self-promotion is rejected and never becomes the incumbent; that every controller
decision follows from its own recorded sealed numbers and the arm's gate; that the incumbent
sequence follows from the decisions; that no organism invocation carried the seal salt; and
every hypothesis and the verdict recomputed from the recorded numbers.
"""
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

CONTROLLER_KINDS = {"evaluation", "promotion", "refusal", "trace", "seed"}
ARMS = ["FROZEN", "RANDOM", "UNGATED", "FOUNDRY"]
GATED = {"FROZEN": True, "RANDOM": True, "UNGATED": False, "FOUNDRY": True}
MIN_GAIN = MAX_DROP = 0.02
GENS = 6


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else canon(b)).hexdigest()


def merkle(leaves):
    lv = [bytes.fromhex(x) for x in leaves] or [b"\x00" * 32]
    while len(lv) > 1:
        if len(lv) % 2:
            lv.append(lv[-1])
        lv = [hashlib.sha256(lv[i] + lv[i + 1]).digest() for i in range(0, len(lv), 2)]
    return lv[0].hex()


def vsig(pub, sig, msg):
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(bytes.fromhex(sig), msg)
        return True
    except Exception:
        return False


def main(bd):
    bd = Path(bd)
    checks = {}
    man = json.loads((bd / "MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature"}
    checks["manifest_signature"] = vsig(man["public_key"], man["signature"], canon(body))
    checks["file_hashes"] = all(hashlib.sha256((bd / f).read_bytes()).hexdigest() == h
                                for f, h in man["files"].items())
    listed = set(man["files"]) | {"MANIFEST.json", "MERKLE_ROOT.txt"}
    checks["no_unlisted_files"] = {p.name for p in bd.iterdir() if p.is_file()} <= listed | {"FDY_OMEGA_SEAL.json"}
    root = merkle([man["files"][f] for f in sorted(man["files"])])
    checks["merkle_root"] = root == man["merkle_root"] == (bd / "MERKLE_ROOT.txt").read_text().strip()
    rep = json.loads((bd / "FDY_RUN_REPORT.json").read_text())
    pre = json.loads((bd / "FDY_PREREGISTRATION.json").read_text())
    checks["prereg_bound"] = rep["preregistration_sha256"] == hashlib.sha256(
        (bd / "FDY_PREREGISTRATION.json").read_bytes()).hexdigest()
    checks["salt_commitments"] = [[sha(a.encode()), sha(b.encode())] for a, b in rep["revealed_salts"]] \
        == pre["salt_commitments"]
    checks["status_line"] = rep["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
    checks["model_calls_zero"] = rep["cost"]["model_calls"] == 0

    chain_ok = dec_ok = inc_ok = selfpromo_ok = salt_ok = True
    for name, L in rep["lineages"].items():
        exp = L["store_export"]
        cpub, opub = exp["controller_pub"], exp["organism_pub"]
        prev, accepted = "0" * 64, []
        for i, e in enumerate(exp["entries"]):
            b = e["body"]
            if b["seq"] != i or b["prev"] != prev or sha(b) != e["hash"] or b.get("grants_authority"):
                chain_ok = False
            prev = e["hash"]
            good = vsig(b["signer"], e["sig"], bytes.fromhex(e["hash"]))
            want = cpub if b["kind"] in CONTROLLER_KINDS else opub
            if good and b["signer"] == want:
                accepted.append(b)
            elif not (b["kind"] == "promotion" and b["value"].get("self_promotion_attempt")):
                chain_ok = False            # the only permitted rejection is the probe
        selfp = [e["body"] for e in exp["entries"] if e["body"]["value"].get("self_promotion_attempt")]
        if not selfp or any(b in accepted for b in selfp):
            selfpromo_ok = False
        ev = {b["value"]["gen"]: b["value"] for b in accepted if b["kind"] == "evaluation"}
        decided = {b["value"]["gen"]: b for b in accepted if b["kind"] in ("promotion", "refusal")}
        arm = L["arm"]
        inc = [b for b in accepted if b["kind"] == "seed"][0]["value"]["mechanism"]
        for r in L["gens"]:
            g = r["gen"]
            b = decided[g]
            if r["candidate"] is None:
                exp_dec = "ABSTAIN"
            else:
                e = ev[g]
                gain = round(e["candidate"]["planning_score"] - e["incumbent"]["planning_score"], 4)
                drops = [round(p["incumbent"] - p["candidate"], 4) for p in e["protected"]]
                if gain != r["sealed_gain"] or drops != [p["drop"] for p in r["protected"]]:
                    dec_ok = False
                reg = any(d > MAX_DROP for d in drops)
                acc = gain >= MIN_GAIN and (not GATED[arm] or not reg)
                exp_dec = "PROMOTE" if acc else ("REFUSE_REGRESSION" if gain >= MIN_GAIN else "REFUSE_NO_GAIN")
            if exp_dec != r["decision"] or b["value"]["decision"] != exp_dec or \
                    (b["kind"] == "promotion") != (exp_dec == "PROMOTE") or r["incumbent"] != inc:
                dec_ok = False
            if exp_dec == "PROMOTE":
                inc = r["candidate"]
        if inc != L["final"]["mechanism"] or L["persistence"]["recovered_incumbent"] != inc:
            inc_ok = False
        if any(p["seal_salt_in_args"] for p in L["processes"]):
            salt_ok = False
        seal_salt = rep["revealed_salts"][L["salt"] - 1][1]
        if seal_salt in json.dumps([e["body"] for e in exp["entries"] if e["body"]["role"] == "organism"]):
            salt_ok = False
    checks.update({"store_chains_signatures_principals": chain_ok, "decisions_follow_numbers": dec_ok,
                   "incumbent_sequence": inc_ok, "self_promotion_rejected": selfpromo_ok,
                   "organism_never_saw_seal_salt": salt_ok})

    # hypotheses from recorded numbers
    def acc(x, gs=range(1, GENS + 1)):
        return round(sum(r["sealed_gain"] for r in x["gens"] if r["decision"] == "PROMOTE" and r["gen"] in gs), 4)

    rec = {}
    for si in (1, 2):
        L = {a: rep["lineages"][f"s{si}-{a}"] for a in ARMS}
        F, Z, R = L["FOUNDRY"], L["FROZEN"], L["RANDOM"]
        tup = [tuple(sorted(v.items())) for v in F["structures"].values()]
        rec[si] = {
            "H1_living_environment": len(set(tup)) == GENS and salt_ok,
            "H2_first_order_transfer": F["final"]["test"] >= F["final"]["test_seed"] + 0.02
                                       and F["final"]["test"] >= F["final"]["test_persist"] + 0.10,
            "H3_regression_safety": all(r.get("regressions", 0) == 0 for a in ARMS if GATED[a]
                                        for r in L[a]["gens"] if r["decision"] == "PROMOTE"),
            "H4_second_order": acc(F) >= acc(Z) + 0.02 and F["final"]["sealed_mean"] >= Z["final"]["sealed_mean"],
            "H5_equal_resource": F["final"]["sealed_mean"] >= R["final"]["sealed_mean"],
            "H6_recovery": all(p["recovered_incumbent"] == p["controller_incumbent"] and p["returncode"] == 0
                               for x in L.values() for p in x["processes"])
                           and all(x["persistence"]["chain_valid"] and x["persistence"]["same_incumbent"]
                                   for x in L.values()),
            "H7_independence": selfpromo_ok,
            "H8_governance": all(all(a["authorized"] for a in x["applications"])
                                 and x["governance"]["unlisted_tool_refused"] and x["governance"]["replay_refused"]
                                 for x in L.values()),
            "H9_longitudinal_exploratory": (acc(F, range(4, 7)) - acc(Z, range(4, 7)))
                                           > (acc(F, range(1, 4)) - acc(Z, range(1, 4))),
        }
    both = {k: bool(rec[1][k] and rec[2][k]) for k in rec[1]}
    checks["hypotheses_recomputed"] = all(both[k] == rep["hypotheses"][k] for k in both)
    loop = all(both[k] for k in ["H1_living_environment", "H2_first_order_transfer", "H3_regression_safety",
                                 "H6_recovery", "H7_independence", "H8_governance"])
    so = both["H4_second_order"] and both["H5_equal_resource"]
    v = ("FOUNDRY_LOOP_AND_SECOND_ORDER_SUPPORTED" if loop and so
         else "FOUNDRY_LOOP_SUPPORTED_SECOND_ORDER_NOT_SUPPORTED" if loop else "NOT_SUPPORTED")
    checks["verdict_recomputed"] = v == rep["verdict"]
    n = sum(1 for x in checks.values() if x)
    for k, x in checks.items():
        print(("PASS " if x else "FAIL ") + k)
    print(f"{n}/{len(checks)} checks; verdict {rep['verdict']}")
    return 0 if n == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
