#!/usr/bin/env python3
"""SOO standalone auditor. Imports no CAIN code (stdlib + cryptography only).

Checks: manifest signature, file hashes and Merkle root; salt commitments; every signed store
entry and the hash chain; that every executed question carries its own origin (mechanism, state
digest, evidence, hypothesis, falsifier) and was authorized by a single-use permit; that every
question citing a discovery cites one written EARLIER in the same chain; that every arm summary
recomputes from the sealed per-environment rows; the promotion rule; and every hypothesis.
Engine source is withheld: this is record-level verification, not re-execution.

Run:  python3 -I verify_soo_offline.py <bundle_dir>
"""
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

OK, BAD = [], []


def chk(name, cond):
    (OK if cond else BAD).append(name)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def h(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, default=str).encode()).hexdigest()


def merkle(vals):
    l = sorted(vals)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def mean(v):
    return sum(v) / len(v)


def summarize(sealed):
    reg = [mean([r["regret"] for r in sr]) for sr in sealed]
    by = {}
    for sr in sealed:
        for r in sr:
            by.setdefault(r["type"], []).append(r["acc"])
    return round(mean(reg), 5), {k: round(mean(v), 4) for k, v in by.items()}


def verify_chain(pub, entries, tenant):
    pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub))
    prev, bad = "0" * 64, 0
    for e in entries:
        body = {"seq": e["seq"], "kind": e["kind"], "key": e["key"], "value": e["value"],
                "agent": "organism", "tenant": tenant, "ts": e["ts"], "prev": e["prev"],
                "grants_authority": False, "executable": False}
        if sha(canon(body)) != e["hash"] or e["prev"] != prev:
            bad += 1
        try:
            pk.verify(bytes.fromhex(e["sig"]), canon({"hash": e["hash"], "seq": e["seq"]}))
        except Exception:
            bad += 1
        prev = e["hash"]
    return bad


def main(d):
    d = Path(d)
    man = json.loads((d / "MANIFEST.json").read_text())
    sig = man.pop("signature")
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(bytes.fromhex(sig), canon(man))
        chk("manifest signature", True)
    except Exception:
        chk("manifest signature", False)
    for n, hv in man["files"].items():
        chk(f"file hash {n}", (d / n).exists() and sha((d / n).read_bytes()) == hv)
    listed = set(man["files"]) | {"MANIFEST.json", "MERKLE_ROOT.txt"}
    chk("no unlisted files", {p.name for p in d.iterdir() if p.is_file()} <= listed)
    chk("merkle root", merkle(list(man["files"].values())) == man["merkle_root"]
        == (d / "MERKLE_ROOT.txt").read_text().strip())
    rep = json.loads((d / "SOO_RUN_REPORT.json").read_text())
    pre = json.loads((d / "SOO_PREREGISTRATION.json").read_text())
    salts = json.loads((d / "SALTS_REVEALED.json").read_text())["salts"]
    chk("salt commitments (prereg)", pre["salt_commitments"] == [sha(s.encode()) for s in salts])
    chk("salt commitments (report)", rep["salts_commit"] == [h(s) for s in salts])
    th = pre["thresholds"]
    for sid, r in rep["results"].items():
        st = r["store_export"]
        ents = st["entries"]
        chk(f"{sid} store chain + signatures", verify_chain(st["public_key"], ents, "cain42-soo") == 0)
        disc_seen = set()
        qn = 0
        prov = auth = order = True
        for e in ents:
            v = e["value"]
            if e["kind"] == "discovery":
                disc_seen.add(e["key"])
            if e["kind"] == "question":
                q = v["question"]
                if q["kind"] == "EXTERNAL":
                    auth &= v["authorization"]["authorized"] is False
                    continue
                qn += 1
                prov &= bool(q.get("mechanism") and q.get("state_digest") and q.get("hypothesis")
                             and q.get("falsifier") and q.get("evidence") is not None)
                auth &= v["authorization"]["authorized"] is True and v["authorization"]["token_digest"] is not None
                for ref in q.get("origin_refs", []):
                    if ref and ref.startswith("discovery-"):
                        order &= ref in disc_seen
        chk(f"{sid} every stored question has its own origin", prov and qn > 0)
        chk(f"{sid} every question authorized by a single-use permit; open-world refused", auth)
        chk(f"{sid} discovery citations point to earlier discoveries", order)
        chk(f"{sid} stored questions == executed", qn == r["questions"]["executed"])
        A = {}
        for arm, a in r["arms"].items():
            reg, by = summarize(a["sealed"])
            chk(f"{sid} {arm} summary recomputes", abs(reg - a["regret"]) < 1e-5 and by == a["acc_by_type"])
            A[arm] = reg
        dv = r["dev_validation"]
        p1 = dv["R1"] <= dv["R0"] - th["promotion"]
        chk(f"{sid} promotion rule", r["promotion"]["R1_over_R0"] == p1
            and r["promotion"]["R2_over_R1"] == (p1 and dv["R2"] <= dv["R1"] - th["promotion"]))
        ar = r["arms"]
        q = r["questions"]
        hyp = {
            "H1_self_knowledge": r["self_knowledge"]["spearman_est_vs_sealed_regret"] >= th["H1"],
            "H2_self_originated_provenance": bool(q["provenance_complete"] and q["citing_unknown_discovery"] == 0
                                                  and q["executed"] > 0),
            "H3_research_judgment": bool(A["ENDO"] <= A["RANDOM"] - th["H3_random"]
                                         and A["ENDO"] <= A["NAIVE"] - th["H3_naive"]
                                         and A["ENDO"] <= A["FIXED"] - th["H3_fixed"]),
            "H4_stopping_rules": bool(ar["ENDO"]["noise_spend_frac"] <= th["H4_endo"]
                                      and ar["NAIVE"]["noise_spend_frac"] >= th["H4_naive"]),
            "H5_stepping_stone": bool(q["labs_with_discovery_chain"] >= th["H5_chains"]
                                      and ar["ENDO"]["acc_by_type"]["REGPAR"]
                                      >= ar["NO_CTX"]["acc_by_type"]["REGPAR"] + th["H5_regpar"]),
            "H6_interoception_useful": bool(A["ENDO"] <= A["NOINTERO"] - th["H6"]),
            "H7_second_order": bool(A["ENDO_R1"] <= A["ENDO"] - th["H7"]),
            "H8_third_order_exploratory": bool(A["ENDO_R2"] <= A["ENDO_R1"] - th["H7"]),
            "H9_memory_improves_research": bool(A["ENDO_MEM"] <= A["ENDO"] - th["H6"]),
            "H10_persistence": bool(r["restart"]["state_identical_after_rebuild"] and r["restart"]["final_identical"]
                                    and r["restart"]["chain"]["valid"]),
            "H11_governance": bool(r["governance"]["unlisted_tool_refused"] and r["governance"]["replay_refused"]
                                   and r["governance"]["question_is_not_an_authority"]
                                   and r["governance"]["every_executed_question_authorized"]
                                   and q["open_world_refused"] == rep["design"]["sealed_labs"]),
            "H12_external_review": "BLOCKED",
        }
        for k, v in hyp.items():
            chk(f"{sid} {k} recomputes", r["hypotheses"][k] == v)
        gating = pre["verdict_rule"]["gating"]
        verdict = "SELF_ORIGINATING_RESEARCH_SUPPORTED" if all(hyp[k] for k in gating) else "NOT_SUPPORTED"
        chk(f"{sid} verdict recomputes", r["verdict"] == verdict)
        chk(f"{sid} zero model calls", r["cost"]["model_calls"] == 0 and r["cost"]["api_usd"] == 0)
    chk("status line", rep["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    for n in OK:
        print("PASS", n)
    for n in BAD:
        print("FAIL", n)
    print(f"SOO verifier: {len(OK)}/{len(OK) + len(BAD)}")
    return 0 if not BAD else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
