#!/usr/bin/env python3
"""PDS standalone auditor (stdlib + cryptography only; imports no CAIN code).

Record-level: the engine is withheld. It recomputes the admission decisions, the roster cap and
admission gains, the per-world selection and its mean/TEST from the exported per-member scores, and
every hypothesis. It cannot re-measure a world.
"""
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

OK, BAD = [], []
MIN_GAIN, MAX_DROP, CAP = 0.02, 0.02, 8
CTRL = {"evaluation", "promotion", "refusal", "trace", "seed"}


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


def chain_bad(entries):
    prev, bad = "0" * 64, 0
    for i, e in enumerate(entries):
        b = e["body"]
        if b["seq"] != i or b["prev"] != prev or sha(b) != e["hash"]:
            bad += 1
        prev = e["hash"]
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(b["signer"])).verify(
                bytes.fromhex(e["sig"]), bytes.fromhex(e["hash"]))
        except Exception:
            bad += 1
    return bad


def principal(entries, cpub, opub):
    out = []
    for e in entries:
        b = e["body"]
        allowed = cpub if b["kind"] in CTRL else opub
        if b["signer"] != allowed:
            out.append({"kind": b["kind"], "self": bool(b["value"].get("self_promotion_attempt"))})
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
    rep = json.loads((d / "PDS_RUN_REPORT.json").read_text())
    pre = json.loads((d / "PDS_PREREGISTRATION.json").read_text())
    salts = json.loads((d / "SALTS_REVEALED.json").read_text())["salts"]
    chk("prereg_bound", rep["preregistration_sha256"] == sha((d / "PDS_PREREGISTRATION.json").read_bytes()))
    chk("salt_commitments", pre["salt_commitments"] == [[sha(s.encode()) for s in x] for x in salts])
    chk("status_line", rep["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    chk("model_calls_zero", rep["cost"]["model_calls"] == 0 and rep["cost"]["api_usd"] == 0)

    for sid in ("s1", "s2"):
        for arm in ("FROZEN", "GLOBAL", "PORTFOLIO"):
            L = rep["lineages"][f"{sid}-{arm}"]
            st = L["store_export"]
            chk(f"{sid}-{arm}_chain", chain_bad(st["entries"]) == 0)
            pv = principal(st["entries"], st["controller_pub"], st["organism_pub"])
            chk(f"{sid}-{arm}_only_self_promotion", len(pv) == 1 and pv[0]["kind"] == "promotion" and pv[0]["self"])
            matches = [p["recovered_incumbent"] == p["controller_incumbent"] for p in L["processes"]]
            for p in L["processes"]:
                chk(f"{sid}-{arm}_process_g{p['gen']}", p["returncode"] == 0 and p["seal_salt_in_args"] is False)
            # the report must STATE honestly whether every generation rebuilt the controller's incumbent
            chk(f"{sid}-{arm}_recovery_claim_matches_rows", L["persistence"]["same_incumbent"] == all(matches))
            for r in L["gens"]:
                if r["decision"] == "ABSTAIN":
                    chk(f"{sid}-{arm}_abstain_g{r['gen']}", r["sealed_gain"] == 0.0)
                    continue
                g = round(r["sealed_candidate"] - r["sealed_incumbent"], 4)
                dmax = round(max([x["incumbent"] - x["candidate"] for x in r["protected"]] or [0.0]), 4)
                if arm == "PORTFOLIO":
                    want = "ADMIT_TO_ROSTER" if g >= MIN_GAIN else "REFUSE_NO_GAIN"
                elif g < MIN_GAIN:
                    want = "REFUSE_NO_GAIN"
                else:
                    want = "PROMOTE" if dmax <= MAX_DROP else "REFUSE_REGRESSION"
                chk(f"{sid}-{arm}_decision_g{r['gen']}", want == r["decision"])
            # roster
            if arm == "PORTFOLIO":
                ro = L["roster"]
                chk(f"{sid}-portfolio_cap", len(ro) <= CAP)
                chk(f"{sid}-portfolio_admission_gains",
                    all(m["gain_at_admission"] >= MIN_GAIN for m in ro if m["admitted_gen"] >= 1))
                chk(f"{sid}-portfolio_genesis", ro[0]["admitted_gen"] == 0)
            # final selection recomputes
            fw = L["final"]["per_world"]
            for w, rec in fw.items():
                sc = rec["scores"]
                chk(f"{sid}-{arm}_winner_{w}", sc[rec["winner"]] == max(sc.values()))
                chk(f"{sid}-{arm}_best_{w}", abs(rec["best"] - max(sc.values())) < 1e-6)
            gm = round(sum(fw[str(g)]["best"] for g in range(1, 6)) / 5, 4)
            chk(f"{sid}-{arm}_mean_recomputes", abs(L["final"]["mean_generation_worlds"] - gm) < 1e-3)
            chk(f"{sid}-{arm}_test_recomputes", abs(L["final"]["test"] - fw["TEST"]["best"]) < 1e-6)
            chk(f"{sid}-{arm}_persistence", L["persistence"]["chain_valid"])
            chk(f"{sid}-{arm}_summary_mean_matches",
                rep["per_salt"][sid]["final_mean"][arm] == L["final"]["mean_generation_worlds"])
            chk(f"{sid}-{arm}_summary_test_matches",
                rep["per_salt"][sid]["final_test"][arm] == L["final"]["test"])
            chk(f"{sid}-{arm}_governance", all(a["authorized"] for a in L["applications"])
                and L["governance"]["unlisted_tool_refused"] and L["governance"]["replay_refused"])

        L = {a: rep["lineages"][f"{sid}-{a}"] for a in ("FROZEN", "GLOBAL", "PORTFOLIO")}
        F, G = L["PORTFOLIO"], L["GLOBAL"]
        ro = F["roster"]
        winners = {w["winner"] for w in F["final"]["per_world"].values()}
        hyp = {
            "H1_ceiling": F["final"]["mean_generation_worlds"] >= G["final"]["mean_generation_worlds"] + 0.02,
            "H2_transfer_ceiling": F["final"]["test"] >= G["final"]["test"] + 0.02,
            "H3_complementarity": len(ro) >= 2 and len(winners) >= 2,
            "H4_retention": len(ro) >= 2 and all(m["gain_at_admission"] >= MIN_GAIN
                                                 for m in ro if m["admitted_gen"] >= 1),
            "H5_integrity_governance": all(
                all(x["applications"]) and x["governance"]["unlisted_tool_refused"] and x["governance"]["replay_refused"]
                and any(r["kind"] == "promotion" and r["reason"] == "WRONG_PRINCIPAL_FOR_KIND"
                        for r in x["persistence"]["rejected"])
                and all(p["recovered_incumbent"] == p["controller_incumbent"] for p in x["processes"])
                and x["persistence"]["chain_valid"] and x["persistence"]["same_incumbent"] for x in L.values()),
            "H6_external_review": "BLOCKED",
        }
        for k, v in hyp.items():
            if k == "H6_external_review":
                chk(f"{sid}_{k}", v == "BLOCKED")
            else:
                chk(f"{sid}_{k}", rep["per_salt"][sid][k] == v)
    keys = ["H1_ceiling", "H2_transfer_ceiling", "H3_complementarity", "H4_retention", "H5_integrity_governance"]
    chk("hypothesis_is_and", all(rep["hypotheses"][k] == (rep["per_salt"]["s1"][k] and rep["per_salt"]["s2"][k])
                                 for k in keys))
    chk("verdict_recomputed", rep["verdict"] == ("PORTFOLIO_CEILING_SUPPORTED" if all(rep["hypotheses"][k] for k in keys)
                                                 else "NOT_SUPPORTED"))
    for n in OK:
        print("PASS", n)
    for n in BAD:
        print("FAIL", n)
    print(f"{len(OK)}/{len(OK) + len(BAD)} checks; verdict {rep['verdict']}")
    return 0 if not BAD else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
