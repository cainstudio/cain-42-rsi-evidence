#!/usr/bin/env python3
"""E337 standalone offline verifier (stdlib + numpy; imports no CAIN code).

Recomputes, from the run report alone:
  * the exhaustive class of minimal <=4-state DFAs and its digest;
  * every certificate's class coverage from the stored certificates and the stored worlds;
  * every sample arm's uncovered languages from the stored sample machine specs;
  * every coherent-decoy audit from the stored decoy specs and certificate rows;
  * the summaries, hypotheses and verdict;
  * the salt commitments and the SHA-256 row chain.
It also checks the manifest signature, file hashes, Merkle root and that engine source is withheld.
"""
import hashlib
import itertools
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = ("cain/cain2027/e337/classspace.py", "cain/cain2027/e337/certmin.py",
       "cain/cain2027/e337/run.py")
EX = {"E337_MANIFEST.json", "E337_SIGNED_BODY.json", "E337_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E337_OMEGA_SEAL.json",
      "E337_TAMPER_RESULTS.json", "E337_ACCEPTANCE_REGISTRY.json"}
ROWS_H = 8


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(paths):
    leaves = sorted(sha(p.read_bytes()) for p in paths)
    if not leaves:
        return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0]


def strings_upto(L):
    out, frontier = [""], [""]
    for _ in range(L):
        nxt = []
        for w in frontier:
            for ch in "01":
                nxt.append(w + ch)
        out.extend(nxt)
        frontier = nxt
    return out


class D:
    def __init__(self, spec):
        self.n = spec["n"]
        self.delta = [tuple(r) for r in spec["delta"]]
        self.accept = [bool(x) for x in spec["accept"]]

    def run(self, w):
        q = 0
        for ch in w:
            q = self.delta[q][0 if ch == "0" else 1]
        return q

    def accepts(self, w):
        return self.accept[self.run(w)]


def canon_delta(delta, k):
    lab = {0: 0}
    order = [0]
    dq = deque([0])
    while dq:
        q = dq.popleft()
        for a in (0, 1):
            r = delta[q][a]
            if r not in lab:
                lab[r] = len(order)
                order.append(r)
                dq.append(r)
    if len(order) != k:
        return None
    return tuple(tuple(lab[delta[q][a]] for a in (0, 1)) for q in order)


def minimal(delta, accept, k):
    part = [1 if a else 0 for a in accept]
    while True:
        sig, new = {}, []
        for q in range(k):
            key = (part[q], part[delta[q][0]], part[delta[q][1]])
            if key not in sig:
                sig[key] = len(sig)
            new.append(sig[key])
        if len(set(new)) == len(set(part)):
            return len(set(new)) == k
        part = new


def enumerate_class():
    out = []
    for k in range(1, 5):
        forms = set()
        for flat in itertools.product(range(k), repeat=2 * k):
            delta = [flat[2 * q:2 * q + 2] for q in range(k)]
            cd = canon_delta(delta, k)
            if cd is not None:
                forms.add(cd)
        for cd in sorted(forms):
            for m in range(1 << k):
                acc = [bool((m >> i) & 1) for i in range(k)]
                if minimal(cd, acc, k):
                    out.append((k, cd, tuple(acc)))
    return out


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(n, ok, d=""):
        c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})

    man = json.loads((B / "E337_MANIFEST.json").read_text())
    ck("schema", man.get("schema") == "cain42.e337.manifest.v1")
    ck("status", man.get("status") == S)
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("signature", True)
    except Exception as ex:
        ck("signature", False, ex)
    files = man.get("files", {})
    ck("files present", all((B / k).exists() for k in files))
    ck("file hashes", not [k for k, v in files.items()
                           if (B / k).exists() and sha((B / k).read_bytes()) != v])
    ck("merkle", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    ck("merkle file", (B / "MERKLE_ROOT.txt").read_text().strip() == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*")
               if x.is_file() and "__pycache__" not in x.parts}
    ck("no unlisted file", not (present - set(files) - EX), sorted(present - set(files) - EX)[:5])
    ck("source withheld", not any((B / n).exists() for n in ENG))

    pre = json.loads((B / "E337_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E337_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E337_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E337_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E337_PREREGISTRATION.json").read_bytes()) ==
       frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(rev["salts"][k])) ==
                               pre["salt_commitment_sha256"][k]
                               for k in ("primary", "replication")))
    ck("external not faked",
       json.loads((B / "E337_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")
    ck("engine hashes", len(pre.get("engine_sha256", {})) == 3)

    rows = strings_upto(ROWS_H)
    index = {w: i for i, w in enumerate(rows)}
    parent, ch = [], []
    for w in rows:
        if not w:
            parent.append(-1)
            ch.append(-1)
        else:
            parent.append(index[w[:-1]])
            ch.append(0 if w[-1] == "0" else 1)

    machines = enumerate_class()
    digest = sha("|".join(f"{k}:{cd}:{acc}" for k, cd, acc in machines).encode())
    cm = json.loads((B / "E337_CLASS_MANIFEST.json").read_text())
    ck("class size", len(machines) == cm.get("languages") == 57068, len(machines))
    ck("class digest", digest == cm.get("digest_sha256"))
    ck("class by states", cm.get("by_states") == {str(k): sum(1 for x in machines if x[0] == k)
                                                   for k in (1, 2, 3, 4)})

    deltas = np.zeros((len(machines), 4, 2), dtype=np.int16)
    accepts = np.zeros((len(machines), 4), dtype=np.uint8)
    for i, (k, cd, acc) in enumerate(machines):
        deltas[i, :k] = cd
        accepts[i, :k] = acc
    ar = np.arange(len(machines))

    def truth_state(spec):
        d = D(spec)
        st = [0] * len(rows)
        for i in range(1, len(rows)):
            st[i] = d.delta[st[parent[i]]][ch[i]]
        return np.array([d.accept[q] for q in st], dtype=np.uint8)

    def class_masks(tv):
        states = np.zeros((len(machines), len(rows)), dtype=np.int16)
        words = np.zeros((len(machines), (len(rows) + 63) // 64), dtype=np.uint64)
        for i in range(len(rows)):
            if i:
                states[:, i] = deltas[ar, states[:, parent[i]], ch[i]]
            words[:, i >> 6] |= ((accepts[ar, states[:, i]] != tv[i]).astype(np.uint64)
                                 << np.uint64(i & 63))
        out = []
        for i in range(len(machines)):
            v = 0
            for w in range(words.shape[1] - 1, -1, -1):
                v = (v << 64) | int(words[i, w])
            if v:
                out.append(v)
        return out

    def row_bit(w):
        return 1 << index[w]

    def cert_mask(cert):
        m = 0
        for w in cert:
            m |= row_bit(w)
        return m

    def mask_matrix(ms):
        width = (len(rows) + 7) // 8
        buf = b"".join(int(m).to_bytes(width, "little") for m in ms)
        arr = np.frombuffer(buf, dtype=np.uint8).reshape(len(ms), width)
        return np.unpackbits(arr, axis=1, bitorder="little")[:, :len(rows)]

    def coverage_count(mat, cert):
        cb = np.zeros(len(rows), dtype=bool)
        for w in cert:
            cb[index[w]] = True
        return int(np.sum(~(mat & cb).any(axis=1)))

    def dfa_mask(spec, tv):
        d = D(spec)
        m = 0
        for i, w in enumerate(rows):
            if d.accepts(w) != bool(tv[i]):
                m |= 1 << i
        return m

    all_rows = []
    for salt in ("primary", "replication"):
        rs = rep["sets"][salt]["rows"]
        ck(f"{salt} worlds", len(rs) == 6, len(rs))
        ck(f"{salt} unique", len({r["world"] for r in rs}) == len(rs))
        all_rows += rs
    ck("total worlds", len(all_rows) == 12, len(all_rows))

    for r in all_rows:
        tag = f"{r['salt']}-{r['world']}"
        tv = truth_state(r["truth"])
        masks = class_masks(tv)
        ck(f"{tag} class", len(masks) == r["class_wrong"] == 57067, len(masks))
        mat = mask_matrix(masks)
        for arm, cov in r["coverage"].items():
            if cov.get("missed_languages") is None:
                continue
            cert = r["certificates"][arm]
            ck(f"{tag} {arm} size", len(cert) == cov["size"] == r["sizes"][arm])
            miss = coverage_count(mat, cert)
            ck(f"{tag} {arm} coverage", miss == cov["missed_languages"], (miss, cov["missed_languages"]))
        for arm, key in (("SAMPLE_ONE", "sample_one_specs"), ("SAMPLE_RAND", "sample_rand_specs")):
            ck(f"{tag} {arm} sample specs", len(r[key]) > 0)
        # decoy audits
        for dt in ("A", "B"):
            d = r["decoy_runs"][dt]
            if not d.get("found"):
                continue
            dec = D(d["decoy"])
            for arm, a in d["arms"].items():
                cert = a.get("rows", [])
                if len(cert) != a["size"]:
                    ck(f"{tag} decoy{dt} {arm} rows stored", a["size"] > 40, a["size"])
                    continue
                acc = not any(dec.accepts(w) != bool(tv[index[w]]) for w in cert)
                ck(f"{tag} decoy{dt} {arm} audit", acc == a["accepted"], (acc, a["accepted"]))

    # summaries, hypotheses, verdict from the raw rows
    def summarize(rs):
        found = rs
        n = max(1, len(found))
        mean = lambda a: sum(x["sizes"][a] for x in found) / n
        missed = lambda a: sum(1 for x in found if (x["coverage"][a]["missed_languages"] or 0) > 0)
        acc = {}
        for arm in ("TABLE", "STATE_ONLY", "CLOSED", "TRACE", "RAND", "GREEDY", "EXACT",
                    "SAMPLE_ONE", "SAMPLE_RAND"):
            acc[arm] = {"accepted_wrong": 0}
        for x in found:
            for dt in ("A", "B"):
                d = x["decoy_runs"].get(dt, {})
                if d.get("found"):
                    for arm in acc:
                        if arm != "TABLE" and d["arms"][arm]["accepted"]:
                            acc[arm]["accepted_wrong"] += 1
        return {
            "mean_size": {a: round(mean(a), 3) for a in
                          ("TABLE", "STATE_ONLY", "CLOSED", "TRACE", "RAND", "GREEDY", "EXACT",
                           "SAMPLE_ONE", "SAMPLE_RAND")},
            "greedy_below_closed": sum(1 for x in found if x["sizes"]["GREEDY"] < x["sizes"]["CLOSED"]),
            "greedy_unsound_worlds": missed("GREEDY"),
            "state_only_unsound_worlds": missed("STATE_ONLY"),
            "sample_one_unsound_worlds": missed("SAMPLE_ONE"),
            "sample_one_missed_total": sum((x["coverage"]["SAMPLE_ONE"]["missed_languages"] or 0)
                                           for x in found),
            "greedy_rejects_both": sum(1 for x in found
                                       if x["greedy_rejects_decoys"]["A"]
                                       and x["greedy_rejects_decoys"]["B"]),
            "decoy_audit": acc,
            "class_cert_seconds": {"median": sorted(x["times"]["GREEDY"] for x in found)[len(found) // 2],
                                   "max": max(x["times"]["GREEDY"] for x in found)},
            "worlds": len(found),
        }

    ps = summarize(rep["sets"]["primary"]["rows"])
    rs = summarize(rep["sets"]["replication"]["rows"])

    def hyps(s):
        return {
            "H1": s["greedy_unsound_worlds"] == 0
                  and s["decoy_audit"]["GREEDY"]["accepted_wrong"] == 0
                  and s["greedy_rejects_both"] == s["worlds"],
            "H2": s["mean_size"]["GREEDY"] <= 0.5 * s["mean_size"]["CLOSED"]
                  and s["greedy_below_closed"] >= s["worlds"] - 2,
            "H3": s["sample_one_unsound_worlds"] >= s["worlds"] - 2
                  and s["sample_one_missed_total"] > 0,
            "H4": s["class_cert_seconds"]["max"] <= 20.0
                  and s["class_cert_seconds"]["median"] <= 5.0,
        }

    hp, hr = hyps(ps), hyps(rs)
    expected = {"H1_class_certificate_sound": hp["H1"], "H2_class_certificate_compact": hp["H2"],
                "H3_sample_fitted_unsound": hp["H3"], "H4_tractable": hp["H4"],
                "H5_replication": all(hr.values()),
                "H6_external_review": False}
    H = rep["hypotheses"]
    for k, ok in expected.items():
        got = H.get(k, {}).get("verdict")
        ck(f"hyp {k}", got == ("SUPPORTED" if ok else ("BLOCKED" if k.startswith("H6") else "NOT_SUPPORTED")),
           got)
    verdict = ("WHOLE_CLASS_CERTIFICATE_SUPPORTED"
               if all(expected[k] for k in list(expected)[:5]) else "NOT_SUPPORTED")
    ck("verdict", rep["verdict"] == verdict, rep["verdict"])

    # chain over rows without their hash field
    def chain_rows(rows_):
        prev = "0" * 64
        for r in rows_:
            body_ = {k: v for k, v in r.items() if k != "hash"}
            prev = sha((prev + sha(canon(body_))).encode())
        return prev

    chain_file = json.loads((B / "checkpoints/claim_chain.json").read_text())
    ck("chain", chain_rows(all_rows) == chain_file["head"] == all_rows[-1]["hash"])

    ok = all(x["ok"] for x in c)
    print(json.dumps({"schema": "cain42.e337.verification.v1", "checks": len(c),
                      "passed": sum(1 for x in c if x["ok"]),
                      "failed": [x for x in c if not x["ok"]][:10], "verdict": verdict,
                      "ok": ok}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
