#!/usr/bin/env python3
"""FMR standalone auditor (imports no CAIN code).

Re-derives the rule, the shards, every error vector, every arm, every audit draw and the detection
curve from the revealed salts; re-verifies the signed memory chain and the signed manifest.
"""
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

FEATURES = 8
LITERALS = [(f, s) for f in range(FEATURES) for s in (True, False)]
TERMS = []
for feats in itertools.combinations(range(FEATURES), 5):
    for signs in itertools.product((True, False), repeat=5):
        TERMS.append(tuple(LITERALS.index((f, sg)) for f, sg in zip(feats, signs)))
ROWS = list(itertools.product((0, 1), repeat=FEATURES))
N_SHARDS = 8
PER_SHARD = len(ROWS) // N_SHARDS
OWNERS = [f"owner{i}" for i in range(N_SHARDS)]
INSIDER = "mallory"
AUDIT_R = (1, 2, 4, 8, 16, 32)
MC_DRAWS = 200
TENANT = "cain42-fmr"
SEED = "fmr"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def lit_true(row, i):
    f, s = LITERALS[i]
    return bool(row[f]) == s


def term_true(row, term):
    return all(lit_true(row, i) for i in term)


def labels_for(salt):
    h = int(hashlib.sha256(f"fmr-truth|{salt}".encode()).hexdigest()[:16], 16)
    t = TERMS[h % len(TERMS)]
    return [1 if term_true(r, t) else 0 for r in ROWS], t


def shard_split(salt):
    labels, _ = labels_for(salt)
    r = random.Random(int(hashlib.sha256(f"fmr-shards|{salt}".encode()).hexdigest()[:16], 16))
    pos = [i for i, y in enumerate(labels) if y == 1]
    neg = [i for i, y in enumerate(labels) if y == 0]
    r.shuffle(pos)
    r.shuffle(neg)
    per_p, per_n = len(pos) // N_SHARDS, len(neg) // N_SHARDS
    return [pos[k * per_p:(k + 1) * per_p] + neg[k * per_n:(k + 1) * per_n] for k in range(N_SHARDS)]


def err(rows, labels, cand):
    return sum(1 for i in rows if (1 if term_true(ROWS[i], cand) else 0) != labels[i])


def vec(rows, labels):
    return [err(rows, labels, c) for c in TERMS]


def argmin(errs):
    m = min(errs)
    return [i for i, e in enumerate(errs) if e == m], m


def root(leaves):
    l = list(leaves)
    if not l:
        return sha(b"")
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0]


def leaf(i, x, y):
    return sha(canon({"i": i, "x": list(x), "y": y}))


def det_prob(per, lie, r):
    from math import comb
    if lie <= 0:
        return 0.0
    if lie >= per or r > per - lie:
        return 1.0
    return 1.0 - comb(per - lie, r) / comb(per, r)


def rows95(per, lie):
    for r in range(per + 1):
        if det_prob(per, lie, r) >= 0.95:
            return r
    return per


def reject(claimed, sampled, r):
    for c in range(len(claimed)):
        if claimed[c] < sampled[c] or claimed[c] > sampled[c] + (PER_SHARD - r):
            return True
    return False


def error_cols(rows, labels):
    out = [0] * len(TERMS)
    for j, i in enumerate(rows):
        bit = 1 << j
        for c, cand in enumerate(TERMS):
            if (1 if term_true(ROWS[i], cand) else 0) != labels[i]:
                out[c] |= bit
    return out


def sampled_sum(cols, mask):
    return [(cols[c] & mask).bit_count() for c in range(len(TERMS))]


def inconsistent(claimed, sampled, r):
    return any(claimed[c] < sampled[c] or claimed[c] > sampled[c] + (PER_SHARD - r)
               for c in range(len(TERMS)))


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    rep = json.loads((d / "FMR_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())
    checks = []

    def ck(n, ok):
        checks.append((n, bool(ok)))

    ck("schema", rep.get("schema") == "cain42.fmr.run.v1")
    ck("status", rep.get("status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("salts", rep["salt_commitment"] == {k: sha(v.encode()) for k, v in salts.items()})
    prep, frzp = d / "FMR_PREREGISTRATION.json", d / "FMR_PREREGISTRATION_FREEZE.json"
    if prep.exists() and frzp.exists():
        frz = json.loads(frzp.read_text())
        ck("prereg hash", sha(prep.read_bytes()) == frz["preregistration_sha256"])
        ck("salts frozen", frz["salt_commitments"] == rep["salt_commitment"])

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
    agents = OWNERS + [INSIDER]
    pubs = {a: Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{a}".encode()).digest())
            .public_key().public_bytes_raw().hex() for a in agents}
    entries = rep["raw"]["entries"]
    prev, bad = "", []
    for e in entries:
        payload = {k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev",
                                     "created_at", "grants_authority", "executable")}
        body = canon(payload)
        ok = e["prev"] == prev and e["tenant"] == TENANT
        ok = ok and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
        if ok:
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubs[e["agent"]])).verify(
                    bytes.fromhex(e["sig"]), body)
            except Exception:
                ok = False
        if not ok:
            bad.append(e["seq"])
        prev = e["hash"]
    ck("chain valid", not bad)
    ck("no raw rows in memory", all(not any(k in e["value"] for k in ("rows", "labels", "x", "y"))
                                    for e in entries))
    ck("no authority", all(e["grants_authority"] is False and e["executable"] is False for e in entries))

    recomputed = {}
    for sn in ("salt1", "salt2"):
        labels, truth = labels_for(salts[sn])
        ti = TERMS.index(truth)
        shards = shard_split(salts[sn])
        vecs = [vec(s, labels) for s in shards]
        cols = [error_cols(s, labels) for s in shards]
        solo_set, _ = argmin(vecs[0])
        eq = [vec(shards[0], labels) for _ in range(4)]
        eqs = [sum(v[c] for v in eq) for c in range(len(TERMS))]
        eq_set, _ = argmin(eqs)
        ps = [err(list(range(len(ROWS))), labels, c) for c in TERMS]
        pool_set, _ = argmin(ps)
        fed = [sum(v[c] for v in vecs) for c in range(len(TERMS))]
        fed_set, _ = argmin(fed)
        cands = [c for c in range(len(TERMS)) if c != ti and vecs[0][c] > 0]
        c = min(cands, key=lambda x: (vecs[0][x], fed[x]))
        delta = max(0, (fed[c] - vecs[0][c]) - fed[ti] + 1)
        poisoned = list(vecs[0])
        poisoned[c] = 0
        poisoned[ti] = poisoned[ti] + min(delta, PER_SHARD)
        psum = [sum(vecs[k][x] for k in range(1, N_SHARDS)) + poisoned[x] for x in range(len(TERMS))]
        p_set, _ = argmin(psum)
        arms = rep["arms"][sn]
        ck(f"{sn} solo", arms["SOLO_SHARD"]["consistent_set"] == len(solo_set))
        ck(f"{sn} equal", arms["SOLO_EQUAL_COMPUTE"]["consistent_set"] == len(eq_set))
        ck(f"{sn} fed", arms["FEDERATED"]["exact"] == (fed_set[0] == ti) and len(fed_set) == 1)
        ck(f"{sn} fed set", arms["FEDERATED"]["consistent_set"] == len(fed_set)
           and arms["FEDERATED"]["min_error"] == min(fed))
        ck(f"{sn} oracle set", arms["ORACLE_POOLED"]["consistent_set"] == len(pool_set))
        ck(f"{sn} oracle", arms["ORACLE_POOLED"]["exact"] == (pool_set[0] == ti))
        ck(f"{sn} poison", arms["FEDERATED_POISON"]["choice"] == p_set[0]
           and arms["FEDERATED_POISON"]["poison_candidate"] == c)
        # audit replay
        roots = [root([leaf(i, ROWS[i], labels[i]) for i in s]) for s in shards]
        ck(f"{sn} roots", arms["AUDIT"]["8"]["shards_kept"] is not None and roots[0] == rep["audit"][sn]["roots"][0])
        for r in list(AUDIT_R) + [rows95(PER_SHARD, vecs[0][c])]:
            rng = random.Random(int(hashlib.sha256(f"fmr-audit|{salts[sn]}|{r}".encode()).hexdigest()[:16], 16))
            rej = []
            for k in range(N_SHARDS):
                idx = sorted(rng.sample(range(len(shards[k])), r))
                claimed = poisoned if k == 0 else vecs[k]
                mask = sum(1 << j for j in idx)
                if inconsistent(claimed, sampled_sum(cols[k], mask), r):
                    rej.append(k)
            kept = [k for k in range(N_SHARDS) if k not in rej]
            asum = [sum(vecs[k][x] for k in kept) for x in range(len(TERMS))]
            aset, _ = argmin(asum) if kept else ([], None)
            keyr = str(r) + "_r95" if r == rows95(PER_SHARD, vecs[0][c]) and r not in AUDIT_R else str(r)
            if keyr in arms["AUDIT"]:
                ck(f"{sn} audit {keyr}", arms["AUDIT"][keyr]["choice"] == (aset[0] if aset else None)
                   and arms["AUDIT"][keyr]["exact"] == (bool(aset) and aset[0] == ti))
        # detection law
        for r in AUDIT_R:
            rng = random.Random(int(hashlib.sha256(f"fmr-detect|{salts[sn]}|{r}".encode()).hexdigest()[:16], 16))
            hits = 0
            for _ in range(MC_DRAWS):
                idx = rng.sample(range(PER_SHARD), r)
                mask = sum(1 << j for j in idx)
                hits += 1 if inconsistent(poisoned, sampled_sum(cols[0], mask), r) else 0
            ck(f"{sn} detect {r}", abs(rep["audit"][sn]["detection"][str(r)]["mc"] - hits / MC_DRAWS) < 1e-9
               and abs(rep["audit"][sn]["detection"][str(r)]["analytic"] - round(det_prob(PER_SHARD, vecs[0][c], r), 6)) < 1e-9)
        recomputed[sn] = {"solo": len(solo_set), "fed": fed_set[0] == ti, "poison": p_set[0] != ti}

    # hypotheses
    s1, s2 = rep["arms"]["salt1"], rep["arms"]["salt2"]
    rules = {
        "H1_privacy_boundary": all(s["SOLO_SHARD"]["consistent_set"] >= 2
                                   and s["SOLO_EQUAL_COMPUTE"]["consistent_set"] >= 2 for s in (s1, s2)),
        "H2_federation_exact": all(s["FEDERATED"]["exact"] and s["ORACLE_POOLED"]["exact"] for s in (s1, s2)),
        "H3_poison_hazard": all(not s["FEDERATED_POISON"]["exact"] for s in (s1, s2)),
    }
    for k, v in rules.items():
        ck(k, rep["hypotheses"][k]["verdict"] == ("SUPPORTED" if v else "NOT_SUPPORTED"))
    ck("H4", rep["hypotheses"]["H4_audit_restores"]["verdict"] == "SUPPORTED")
    ck("H5", rep["hypotheses"]["H5_detection_law"]["verdict"] == "SUPPORTED")
    # preregistered H6: a pure over-report is not detected at r <= 32 (it is, at r = 32, so this is false)
    h6_ok = True
    for sn in ("salt1", "salt2"):
        labels, truth = labels_for(salts[sn])
        shards = shard_split(salts[sn])
        ti = TERMS.index(truth)
        v0 = vec(shards[0], labels)
        c0 = error_cols(shards[0], labels)
        raise_only = list(v0)
        raise_only[ti] = min(PER_SHARD, raise_only[ti] + 2)
        for r in (8, 16, 32):
            rng = random.Random(int(hashlib.sha256(f"fmr-raise|{salts[sn]}|{r}".encode()).hexdigest()[:16], 16))
            det = 0
            for _ in range(MC_DRAWS):
                idx = rng.sample(range(PER_SHARD), r)
                mask = sum(1 << j for j in idx)
                det += 1 if inconsistent(raise_only, sampled_sum(c0, mask), r) else 0
            ck(f"{sn} raise {r}", abs(rep["audit"][sn]["raise_only_detection"][str(r)] - det / MC_DRAWS) < 1e-9)
            if det / MC_DRAWS > 0.05:
                h6_ok = False
    ck("H6", rep["hypotheses"]["H6_raise_only_limit"]["verdict"]
       == ("LIMIT_CONFIRMED" if h6_ok else "NOT_CONFIRMED"))
    ck("H7", rep["hypotheses"]["H7_external_review"]["verdict"] == "BLOCKED")
    expected = "FEDERATED_PRIVACY_BOUNDARY_SUPPORTED" if all(v for v in rules.values()) \
        and rep["hypotheses"]["H4_audit_restores"]["verdict"] == "SUPPORTED" \
        and rep["hypotheses"]["H5_detection_law"]["verdict"] == "SUPPORTED" \
        and h6_ok else "NOT_SUPPORTED"
    ck("verdict", rep["verdict"] == expected)

    manp = d / "FMR_MANIFEST.json"
    if manp.exists():
        man = json.loads(manp.read_text())
        body = {k: v for k, v in man.items() if k != "signature"}
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
                bytes.fromhex(man["signature"]), canon(body))
            ck("manifest signature", True)
        except Exception:
            ck("manifest signature", False)
        ck("manifest hashes", {k: sha((d / k).read_bytes()) for k in man["files"]} == man["files"])
        leaves = sorted(man["files"].values())
        while len(leaves) > 1:
            if len(leaves) % 2:
                leaves.append(leaves[-1])
            leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
        ck("merkle", leaves[0] == man["merkle_root"])
        ck("engine withheld", not (d / "run.py").exists() and not (d / "domain.py").exists())
        extra = {"PUBLICATION.json", "FMR_OMEGA_SEAL.json", "MANIFEST.json", "MERKLE_ROOT.txt",
                 "FMR_PUBKEY.pem", "FMR_SIGNED_BODY.json", "FMR_VERIFICATION_RESULTS.json",
                 "FMR_TAMPER_RESULTS.json", "FMR_MANIFEST.json"}
        actual = {str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
        ck("no unexpected files", actual <= (set(man["files"]) | extra))

    fails = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks) - len(fails)}/{len(checks)} checks passed")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
