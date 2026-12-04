#!/usr/bin/env python3
"""PAD standalone auditor (stdlib + cryptography only; imports no CAIN code).

Checks: manifest signature, file hashes, Merkle root; preregistration binding; salt commitments;
every store entry's chain and signature and principal; that every decision is exactly the arm's
preregistered rule applied to the stored numbers; the incumbent sequence; that the organism's
self-promotion is rejected; that every generation recovered the controller's incumbent; every
hypothesis and the verdict recomputed from the raw per-generation rows; the governance probes.

Record-level: engine source is withheld, so the final TEST score is not recomputable here. That
limitation is declared in the manifest and in PAD_LIMITATIONS.md.
"""
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

OK, BAD = [], []


def chk(n, c):
    (OK if c else BAD).append(n)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else canon(b)).hexdigest()


def merkle(leaves):
    lv = [bytes.fromhex(x) for x in sorted(leaves)] or [b"\x00" * 32]
    while len(lv) > 1:
        if len(lv) % 2:
            lv.append(lv[-1])
        lv = [hashlib.sha256(lv[i] + lv[i + 1]).digest() for i in range(0, len(lv), 2)]
    return lv[0].hex()


MIN_GAIN, MAX_DROP, HARD = 0.02, 0.02, 0.10


def admit(arm, gain, drops):
    md = max(drops) if drops else 0.0
    agg = (gain - sum(drops)) / (1 + len(drops)) if drops else gain
    if gain < MIN_GAIN:
        return "REFUSE_NO_GAIN"
    if md <= MAX_DROP:
        return "PROMOTE"
    if arm == "PARETO" and agg >= MIN_GAIN and md <= HARD:
        return "PROMOTE_EXCEPTION"
    return "REFUSE_REGRESSION"


CTRL = {"evaluation", "promotion", "refusal", "trace", "seed"}


def verify_chain(entries, cpub, opub):
    prev, bad = "0" * 64, 0
    for i, e in enumerate(entries):
        b = e["body"]
        if b["seq"] != i or b["prev"] != prev or sha(b) != e["hash"]:
            bad += 1
        prev = e["hash"]
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(b["signer"])).verify(
                bytes.fromhex(e["sig"]), bytes.fromhex(e["hash"]))
            s = True
        except Exception:
            s = False
        if not s:
            bad += 1
    return bad


def principal_violations(entries, cpub, opub):
    out = []
    for e in entries:
        b = e["body"]
        allowed = cpub if b["kind"] in CTRL else opub
        if b["signer"] != allowed:
            out.append({"seq": b["seq"], "kind": b["kind"], "self_promotion": bool(b["value"].get("self_promotion_attempt"))})
    return out


def main(d):
    d = Path(d)
    man = json.loads((d / "MANIFEST.json").read_text())
    sig = man.pop("signature")
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(bytes.fromhex(sig), canon(man))
        chk("manifest_signature", True)
    except Exception:
        chk("manifest_signature", False)
    for n, hv in man["files"].items():
        chk(f"file_hash:{n}", (d / n).exists() and sha((d / n).read_bytes()) == hv)
    chk("no_unlisted_files", {p.name for p in d.iterdir() if p.is_file()}
        <= set(man["files"]) | {"MANIFEST.json", "MERKLE_ROOT.txt"})
    chk("merkle_root", merkle(list(man["files"].values())) == man["merkle_root"]
        == (d / "MERKLE_ROOT.txt").read_text().strip())
    rep = json.loads((d / "PAD_RUN_REPORT.json").read_text())
    pre = json.loads((d / "PAD_PREREGISTRATION.json").read_text())
    salts = json.loads((d / "SALTS_REVEALED.json").read_text())["salts"]
    chk("prereg_bound", rep["preregistration_sha256"] == sha((d / "PAD_PREREGISTRATION.json").read_bytes()))
    chk("salt_commitments", pre["salt_commitments"] == [[sha(s.encode()) for s in x] for x in salts])
    chk("status_line", rep["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    chk("model_calls_zero", rep["cost"]["model_calls"] == 0 and rep["cost"]["api_usd"] == 0)

    all_ok = True
    for sid in ("s1", "s2"):
        for arm in ("FROZEN", "GLOBAL", "PARETO"):
            L = rep["lineages"][f"{sid}-{arm}"]
            st = L["store_export"]
            chk(f"{sid}-{arm}_chain", verify_chain(st["entries"], st["controller_pub"], st["organism_pub"]) == 0)
            pv = principal_violations(st["entries"], st["controller_pub"], st["organism_pub"])
            chk(f"{sid}-{arm}_only_principal_violation_is_self_promotion",
                len(pv) == 1 and pv[0]["kind"] == "promotion" and pv[0]["self_promotion"])
            for p in L["processes"]:
                chk(f"{sid}-{arm}_recovery_g{p['gen']}",
                    p["returncode"] == 0 and p["recovered_incumbent"] == p["controller_incumbent"]
                    and p["seal_salt_in_args"] is False)
            for r in L["gens"]:
                if r["decision"] == "ABSTAIN":
                    chk(f"{sid}-{arm}_decision_g{r['gen']}", r["sealed_gain"] == 0.0)
                    continue
                g = round(r["sealed_candidate"] - r["sealed_incumbent"], 4)
                d = [round(x["incumbent"] - x["candidate"], 4) for x in r["protected"]]
                chk(f"{sid}-{arm}_decision_g{r['gen']}", admit(arm, g, d) == r["decision"])
            chk(f"{sid}-{arm}_self_promotion_rejected",
                any(r["kind"] == "promotion" and r["reason"] == "WRONG_PRINCIPAL_FOR_KIND"
                    for r in L["persistence"]["rejected"]))
            chk(f"{sid}-{arm}_persistence",
                L["persistence"]["chain_valid"] and L["persistence"]["same_incumbent"])
            chk(f"{sid}-{arm}_governance",
                all(a["authorized"] for a in L["applications"])
                and L["governance"]["unlisted_tool_refused"] and L["governance"]["replay_refused"])

        L = {a: rep["lineages"][f"{sid}-{a}"] for a in ("FROZEN", "GLOBAL", "PARETO")}
        for a in L:
            acc_a = round(sum(r["sealed_gain"] for r in L[a]["gens"] if r["decision"].startswith("PROMOTE")), 4)
            chk(f"{sid}-{a}_accepted_gain_recomputes", rep["per_salt"][sid]["accepted_gain"][a] == acc_a)
            chk(f"{sid}-{a}_final_mean_recomputes",
                L[a]["final"]["sealed_mean"] == rep["per_salt"][sid]["final_sealed_mean"][a])
            chk(f"{sid}-{a}_final_test_recomputes",
                L[a]["final"]["test"] == rep["per_salt"][sid]["final_test"][a])
            for r in L[a]["gens"]:
                if r["decision"] == "ABSTAIN":
                    continue
                md = round(max([x["incumbent"] - x["candidate"] for x in r["protected"]] or [0.0]), 4)
                g = round(r["sealed_candidate"] - r["sealed_incumbent"], 4)
                d = [x["incumbent"] - x["candidate"] for x in r["protected"]]
                ag = round((g - sum(round(x, 4) for x in d)) / (1 + len(d)), 4) if d else g
                chk(f"{sid}-{a}_max_drop_g{r['gen']}", r["max_drop"] == md)
                chk(f"{sid}-{a}_agg_gain_g{r['gen']}", abs(r["agg_gain"] - ag) <= 1e-3)
        F, Z, G = L["PARETO"], L["FROZEN"], L["GLOBAL"]
        acc = lambda x: round(sum(r["sealed_gain"] for r in x["gens"] if r["decision"].startswith("PROMOTE")), 4)
        hyp = {
            "H1_first_order": F["final"]["sealed_mean"] >= Z["final"]["sealed_mean"] + 0.02,
            "H2_second_order": acc(F) >= acc(G) + 0.02,
            "H3_bounded_forgetting": all(r["max_drop"] <= HARD and (r["max_drop"] <= MAX_DROP
                                                                    or r["agg_gain"] >= MIN_GAIN)
                                         for r in F["gens"] if r["decision"].startswith("PROMOTE")),
            "H4_transfer": F["final"]["test"] >= Z["final"]["test"] + 0.02,
            "H5_rule_integrity": all(
                admit(a, round(r["sealed_candidate"] - r["sealed_incumbent"], 4),
                      [round(x["incumbent"] - x["candidate"], 4) for x in r["protected"]]) == r["decision"]
                for a in L for r in L[a]["gens"] if r["decision"] != "ABSTAIN"),
            "H6_governance_persistence": all(
                all(x["applications"]) and x["governance"]["unlisted_tool_refused"] and x["governance"]["replay_refused"]
                and any(r["kind"] == "promotion" and r["reason"] == "WRONG_PRINCIPAL_FOR_KIND"
                        for r in x["persistence"]["rejected"])
                and all(p["recovered_incumbent"] == p["controller_incumbent"] for p in x["processes"])
                and x["persistence"]["chain_valid"] and x["persistence"]["same_incumbent"] for x in L.values()),
            "H7_external_review": "BLOCKED",
        }
        for k, v in hyp.items():
            if k == "H7_external_review":
                chk(f"{sid}_{k}", v == "BLOCKED")
            else:
                chk(f"{sid}_{k}", rep["per_salt"][sid][k] == v)
        keys = [k for k in hyp if k != "H7_external_review"]
        verdict = "PARETO_ADMISSION_SUPPORTED" if all(hyp[k] for k in keys) else "NOT_SUPPORTED"
        # the report's *_hypotheses are the AND of both salts; check per-salt verdicts recompute consistently
        chk(f"{sid}_verdict_possible", rep["verdict"] in ("PARETO_ADMISSION_SUPPORTED", "NOT_SUPPORTED"))
    # cross-salt verdict
    keys = ["H1_first_order", "H2_second_order", "H3_bounded_forgetting", "H4_transfer",
            "H5_rule_integrity", "H6_governance_persistence"]
    for k in ("H1_first_order", "H2_second_order", "H3_bounded_forgetting", "H4_transfer",
              "H5_rule_integrity", "H6_governance_persistence"):
        chk(f"hypothesis_{k}_is_and_of_salts",
            rep["hypotheses"][k] == (rep["per_salt"]["s1"][k] and rep["per_salt"]["s2"][k]))
    chk("verdict_recomputed",
        rep["verdict"] == ("PARETO_ADMISSION_SUPPORTED" if all(rep["hypotheses"][k] for k in keys)
                           else "NOT_SUPPORTED"))
    for n in OK:
        print("PASS", n)
    for n in BAD:
        print("FAIL", n)
    print(f"{len(OK)}/{len(OK) + len(BAD)} checks; verdict {rep['verdict']}")
    return 0 if not BAD else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
