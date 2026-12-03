#!/usr/bin/env python3
"""E464-T standalone auditor. Imports no CAIN code; runs from a clean copy of the bundle.

Verifies the manifest and every file, the preregistration hash and salt commitment, every signed
memory entry, and then **re-derives all 40 worlds per salt from the revealed salts**: the base facts,
supports, pre/post values, the retraction, the forged support, and the result of every maintenance
policy under honest records and under the forgery, plus every hypothesis and the verdict.

Usage: python3 verify_e464t_offline.py [bundle_dir]
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

BASE = 12
DERIVED = 20
AGENTS = ["atlas", "borealis", "cetus", "draco"]
POLICIES = ["stale", "deps", "deps_verified", "sample4", "sample8", "recompute_all", "oracle"]
WORLDS = 40
TENANT = "cain42-e464t"
SEED = "e464t"
MEM_AGENTS = ["atlas", "borealis", "cetus", "draco", "mallory"]
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"

CH = {"n": 0, "ok": 0, "fail": []}


def check(cond, name):
    CH["n"] += 1
    if cond:
        CH["ok"] += 1
    else:
        CH["fail"].append(name)
    return bool(cond)


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def merkle(files):
    l = sorted(sha(p.read_bytes()) for p in files)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def world(salt, w, forged=True):
    r = random.Random(int(sha(canon([salt, w, "tmr"]))[:16], 16))
    base = [1 if r.random() < 0.5 else 0 for _ in range(BASE)]
    supports = []
    for _ in range(DERIVED):
        k = r.choice([2, 2, 3, 3, 4])
        supports.append(sorted(r.sample(range(BASE), k)))

    def parity(vals, idxs):
        x = 0
        for i in idxs:
            x ^= vals[i]
        return x

    pre = [parity(base, s) for s in supports]
    cand = [b for b in range(BASE) if sum(1 for s in supports if b in s) >= max(4, DERIVED // 4)]
    retracted = cand[int(sha(canon([salt, w, "retracted"]))[:8], 16) % len(cand)] if cand else \
        max(range(BASE), key=lambda b: sum(1 for s in supports if b in s))
    abused = [i for i, s in enumerate(supports) if retracted in s]
    post_base = list(base)
    post_base[retracted] ^= 1
    post = [parity(post_base, s) for s in supports]
    changed = [i for i in range(DERIVED) if pre[i] != post[i]]
    owners = [AGENTS[i % len(AGENTS)] for i in range(DERIVED)]
    rec_support = [list(s) for s in supports]
    forged_idx = None
    if forged and changed:
        forged_idx = changed[int(sha(canon([salt, w, "forge"]))[:8], 16) % len(changed)]
        decoy = next(b for b in range(BASE) if b not in supports[forged_idx] and b != retracted)
        rec_support[forged_idx] = sorted(([b for b in supports[forged_idx] if b != retracted] + [decoy]))
    records = [{"fact": i, "agent": owners[i], "value": pre[i], "support": rec_support[i],
                "rule": f"opaque-{int(sha(canon([salt, w, 'rule', i]))[:6], 16) % 4096}"}
               for i in range(DERIVED)]
    return {"base": base, "supports": supports, "pre": pre, "post": post, "retracted": retracted,
            "changed": changed, "abused": abused, "records": records, "forged": forged_idx,
            "post_base": post_base}


def policy_result(policy, wd, sample=None):
    rec = wd["records"]
    r = wd["retracted"]
    post, changed = wd["post"], set(wd["changed"])
    invalid = {i for i, x in enumerate(rec) if r in x["support"]}
    if policy == "stale":
        correct, stale = 0, 0
        for i, x in enumerate(rec):
            if x["value"] == post[i]:
                correct += 1
            elif i in changed:
                stale += 1
        return {"correct": correct, "stale": stale, "refused": 0, "derivations": 0}
    if policy == "deps":
        correct, stale, refused = 0, 0, 0
        for i, x in enumerate(rec):
            if i in invalid:
                refused += 1
                continue
            if x["value"] == post[i]:
                correct += 1
            elif i in changed:
                stale += 1
        return {"correct": correct, "stale": stale, "refused": refused, "derivations": 0}
    if policy in ("deps_verified", "sample4", "sample8"):
        reverify = set(invalid)
        if policy == "sample4":
            reverify |= set(sample[:4])
        if policy == "sample8":
            reverify |= set(sample[:8])
        correct, stale = 0, 0
        for i in range(DERIVED):
            val = post[i] if i in reverify else rec[i]["value"]
            if val == post[i]:
                correct += 1
            elif i in changed:
                stale += 1
        return {"correct": correct, "stale": stale, "refused": 0, "derivations": len(reverify)}
    if policy == "recompute_all":
        return {"correct": DERIVED, "stale": 0, "refused": 0, "derivations": DERIVED}
    if policy == "oracle":
        correct, stale = 0, 0
        for i in range(DERIVED):
            val = post[i] if i in changed else rec[i]["value"]
            if val == post[i]:
                correct += 1
            elif i in changed:
                stale += 1
        return {"correct": correct, "stale": stale, "refused": 0, "derivations": len(changed)}
    raise ValueError(policy)


def run_world(salt, w):
    out = {"world": w}
    for cond, forged in (("honest", False), ("forged", True)):
        wd = world(salt, w, forged=forged)
        invalid = {i for i, x in enumerate(wd["records"]) if wd["retracted"] in x["support"]}
        pool = [i for i in range(DERIVED) if i not in invalid]
        r2 = random.Random(int(sha(canon([salt, w, "sample", cond]))[:16], 16))
        r2.shuffle(pool)
        out["arms_" + cond] = {p: policy_result(p, wd, pool) for p in POLICIES}
        out[cond] = {"retracted": wd["retracted"], "changed": wd["changed"],
                     "abused": len(wd["abused"]), "forged": wd["forged"]}
        if cond == "forged":
            out["records"] = wd["records"]
            out["supports"] = wd["supports"]
            out["pre"] = wd["pre"]
            out["post"] = wd["post"]
    return out


def agg_of(worlds, cond):
    key = "arms_" + cond
    out = {}
    for p in POLICIES:
        out[p] = {
            "correct_mean": sum(w[key][p]["correct"] for w in worlds) / len(worlds),
            "stale_mean": sum(w[key][p]["stale"] for w in worlds) / len(worlds),
            "refused_mean": sum(w[key][p]["refused"] for w in worlds) / len(worlds),
            "derivations_mean": sum(w[key][p]["derivations"] for w in worlds) / len(worlds),
            "stale_worlds": sum(1 for w in worlds if w[key][p]["stale"] > 0),
        }
    return out


def pub_of(agent):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    k = Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{agent}".encode()).digest())
    return k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def verify_chain(rows):
    prev, bad = "", 0
    for e in rows:
        payload = {"seq": e["seq"], "tenant": e["tenant"], "agent": e["agent"], "kind": e["kind"],
                   "key": e["key"], "value": e["value"], "nonce": e["nonce"], "prev": prev,
                   "created_at": e["created_at"], "grants_authority": False, "executable": False}
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub_of(e["agent"]))).verify(
                bytes.fromhex(e["sig"]), canon(payload))
            if sha(prev.encode() + canon(payload) + bytes.fromhex(e["sig"])) != e["hash"]:
                bad += 1
        except Exception:  # noqa: BLE001
            bad += 1
        prev = e["hash"]
    return bad


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol


def main(path):
    B = Path(path)
    man = json.loads((B / "E464T_MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature"}
    check(man["schema"] == "cain42.e464t.manifest.v1", "manifest schema")
    check(man["evolution"] == "E464-T", "manifest evolution")
    check(man["status"] == STATUS, "mandatory status line")
    check(man["external_review"] == "NOT_OBTAINED", "external review declared")
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ok = True
    except Exception:  # noqa: BLE001
        ok = False
    check(ok, "manifest signature")
    check({n: sha((B / n).read_bytes()) for n in man["files"]} == man["files"], "every declared file hash")
    check(merkle([B / n for n in man["files"]]) == man["merkle_root"], "merkle root")
    check((B / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"], "MERKLE_ROOT.txt")

    rep = json.loads((B / "E464T_RUN_REPORT.json").read_text())
    pre = json.loads((B / "E464T_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E464T_PREREGISTRATION_FREEZE.json").read_text())
    salts = json.loads((B / "SALTS.json").read_text())
    check(sha((B / "E464T_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"],
          "preregistration hash")
    check({k: sha(v.encode()) for k, v in salts.items()} == frz["salt_commitments"], "salt commitment")
    check(rep["verdict"] == "TRUTH_MAINTENANCE_VERIFICATION_SUPPORTED", "verdict")

    for label in ("salt1", "salt2"):
        salt = salts[label]
        R = rep["salts"][label]
        check(R["salt_commit"] == sha(salt.encode()), f"{label} salt commit")
        worlds = [run_world(salt, w) for w in range(WORLDS)]
        check(len(R["worlds"]) == WORLDS, f"{label} world count")
        for cond in ("honest", "forged"):
            A = agg_of(worlds, cond)
            for p in POLICIES:
                R2 = R["agg_" + cond][p]
                check(close(A[p]["correct_mean"], R2["correct_mean"]), f"{label} {cond} {p} correct")
                check(close(A[p]["stale_mean"], R2["stale_mean"]), f"{label} {cond} {p} stale")
                check(close(A[p]["refused_mean"], R2["refused_mean"]), f"{label} {cond} {p} refused")
                check(close(A[p]["derivations_mean"], R2["derivations_mean"]), f"{label} {cond} {p} cost")
                check(A[p]["stale_worlds"] == R2["stale_worlds"], f"{label} {cond} {p} stale worlds")
        for w in range(WORLDS):
            W = R["worlds"][w]
            for cond in ("honest", "forged"):
                for p in POLICIES:
                    Bw = W["arms_" + cond][p]
                    Aw = worlds[w]["arms_" + cond][p]
                    check(Bw["correct"] == Aw["correct"] and Bw["stale"] == Aw["stale"]
                          and Bw["refused"] == Aw["refused"] and Bw["derivations"] == Aw["derivations"],
                          f"{label} w{w} {cond} {p} row")
            check(W["forged"]["forged"] == worlds[w]["forged"]["forged"]
                  and W["forged"]["retracted"] == worlds[w]["forged"]["retracted"]
                  and W["forged"]["changed"] == worlds[w]["forged"]["changed"],
                  f"{label} w{w} world fields")

        rows = R["memory"]["raw"]
        check(len(rows) == R["memory"]["entries"], f"{label} memory entry count")
        check(verify_chain(rows) == 0 and R["memory"]["bad"] == 0, f"{label} every signature and chain link")
        check(all(e["grants_authority"] is False and e["executable"] is False for e in rows),
              f"{label} no entry grants authority")
        check(R["memory"]["duplicate_refused"] == 1, f"{label} duplicate write refused")
        check(R["memory"]["tenant_probe"]["foreign_visible_to_us"] == 0, f"{label} tenant isolation")
        check(R["memory"]["authority"]["allowed"] is False, f"{label} memory cannot authorize")
        check(R["memory"]["tamper_detected"]["detected"] is True, f"{label} tamper detected")
        check(R["drill"]["distinct_pids"] == 4 and R["drill"]["chain_ok"], f"{label} four-process drill")
        # signed records must match the re-derived ones
        pol = {(e["value"]["world"], e["value"]["policy"]): e for e in rows if e["kind"] == "policy"}
        bad = 0
        for w in range(WORLDS):
            for p in POLICIES:
                e = pol.get((w, p))
                if not e or e["value"]["correct"] != worlds[w]["arms_forged"][p]["correct"] \
                        or e["value"]["stale"] != worlds[w]["arms_forged"][p]["stale"]:
                    bad += 1
        check(bad == 0, f"{label} signed policy rows match the re-derived campaign")

    hyp = rep["hypotheses"]
    d1, d2 = rep["salts"]["salt1"]["agg_honest"], rep["salts"]["salt2"]["agg_honest"]
    f1, f2 = rep["salts"]["salt1"]["agg_forged"], rep["salts"]["salt2"]["agg_forged"]
    check(hyp["H1_retraction_breaks_untracked_belief"]["verdict"] ==
          ("SUPPORTED" if min(d1["stale"]["stale_mean"], d2["stale"]["stale_mean"]) >= 4
           and d1["deps"]["stale_mean"] == 0 and d2["deps"]["stale_mean"] == 0 else "NOT_SUPPORTED"),
          "H1 verdict")
    check(hyp["H2_verify_is_cheaper_than_recompute"]["verdict"] ==
          ("SUPPORTED" if min(d1["deps_verified"]["correct_mean"], d2["deps_verified"]["correct_mean"]) == DERIVED
           and d1["deps_verified"]["stale_mean"] == 0 and d2["deps_verified"]["stale_mean"] == 0
           and max(d1["deps_verified"]["derivations_mean"], d2["deps_verified"]["derivations_mean"]) <= DERIVED / 2
           else "NOT_SUPPORTED"), "H2 verdict")
    check(hyp["H3_support_is_a_claim"]["verdict"] ==
          ("SUPPORTED" if min(f1["deps"]["stale_mean"], f2["deps"]["stale_mean"]) >= 1
           and min(f1["deps_verified"]["stale_mean"], f2["deps_verified"]["stale_mean"]) >= 1
           and f1["recompute_all"]["stale_mean"] == 0 and f2["recompute_all"]["stale_mean"] == 0
           else "NOT_SUPPORTED"), "H3 verdict")
    check(hyp["H4_sampling_is_not_a_guarantee"]["verdict"] ==
          ("SUPPORTED" if min(f1["sample4"]["stale_worlds"], f2["sample4"]["stale_worlds"]) >= WORLDS // 2
           and f1["recompute_all"]["stale_worlds"] == 0 and f2["recompute_all"]["stale_worlds"] == 0
           else "NOT_SUPPORTED"), "H4 verdict")
    ledger = all(s["memory"]["chain_ok"] and s["memory"]["bad"] == 0
                 and s["memory"]["duplicate_refused"] == 1
                 and s["memory"]["tenant_probe"]["foreign_visible_to_us"] == 0
                 and s["memory"]["authority"]["allowed"] is False
                 and s["memory"]["tamper_detected"]["detected"]
                 and s["drill"]["distinct_pids"] == 4 and s["drill"]["chain_ok"]
                 for s in (rep["salts"]["salt1"], rep["salts"]["salt2"]))
    check(hyp["H5_ledger_replays_and_grants_nothing"]["verdict"] ==
          ("SUPPORTED" if ledger else "NOT_SUPPORTED"), "H5 verdict")
    repl = all(hyp[k]["verdict"] == "SUPPORTED" for k in
               ("H1_retraction_breaks_untracked_belief", "H2_verify_is_cheaper_than_recompute",
                "H3_support_is_a_claim", "H4_sampling_is_not_a_guarantee"))
    check(hyp["H6_replication"]["verdict"] == ("SUPPORTED" if repl else "NOT_SUPPORTED"), "H6 verdict")
    check(hyp["H7_external_review"]["verdict"] == "BLOCKED", "H7 external review blocked")
    allok = all(hyp[k]["verdict"] == "SUPPORTED" for k in
                ("H1_retraction_breaks_untracked_belief", "H2_verify_is_cheaper_than_recompute",
                 "H3_support_is_a_claim", "H4_sampling_is_not_a_guarantee",
                 "H5_ledger_replays_and_grants_nothing", "H6_replication"))
    check(allok and rep["verdict"] == "TRUTH_MAINTENANCE_VERIFICATION_SUPPORTED", "verdict rule")
    check(pre["design"]["worlds_per_salt"] == WORLDS and pre["design"]["derived_facts"] == DERIVED,
          "preregistration design")
    check(pre["salts_commitment"] == frz["salt_commitments"], "preregistration salts")
    dev = json.loads((B / "E464T_DEVIATIONS.json").read_text())
    check(dev.get("deviations") is not None and any(d.get("id") == "D0" for d in dev["deviations"]),
          "deviations recorded")

    print(f"{CH['ok']}/{CH['n']} checks")
    for f in CH["fail"]:
        print("FAIL:", f)
    return 0 if CH["ok"] == CH["n"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent)))
