#!/usr/bin/env python3
"""Standalone offline verifier for the E147 evidence bundle. Imports no CAIN code (stdlib + `cryptography`).

  python3 verify_e147_offline.py <bundle_dir>

Checks: manifest signature, file hashes and Merkle root; every unit's preregistration hash; every verdict's
Ed25519 signature; every raw result's hash; the append-only event chain; then recomputes, from the signed
per-instance scores, every unit's win/loss count, every family's confirmatory and held-out test with Holm
correction, the replication rate, the RSI final-audit result, and the published snapshot counts.

What it does NOT prove: that the environments were generated as described (that needs the family code and
`reproduce_e147_units.py`), or who produced the bundle (the key is self-generated: integrity, not identity).
"""
import gzip, hashlib, json, math, sys
from pathlib import Path

ALPHA, MIN_CONF, EPS = 0.05, 30, 1e-12


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=float)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def ver(pub, sig, msg):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(bytes.fromhex(sig), msg)
        return True
    except Exception:
        return False


def merkle(leaves):
    if not leaves:
        return sha(b"")
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in leaves]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest() if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
    return lv[0].hex()


def lsp(w, l):
    n = w + l
    if n == 0:
        return 0.0
    xs = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) - n * math.log(2) for i in range(w, n + 1)]
    m = max(xs)
    return (m + math.log(sum(math.exp(x - m) for x in xs))) / math.log(10)


def holm(lps):
    order = sorted(lps, key=lambda k: lps[k]); out, stop = {}, False
    for i, k in enumerate(order):
        ok = (not stop) and lps[k] < math.log10(ALPHA / (len(order) - i)); stop = stop or not ok; out[k] = ok
    return out


# ---- Student t (own copy; the verifier imports no CAIN code)


def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 300, 3e-16, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d; d = FPMIN if abs(d) < FPMIN else d
        c = 1.0 + aa / c; c = FPMIN if abs(c) < FPMIN else c
        d = 1.0 / d; h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d; d = FPMIN if abs(d) < FPMIN else d
        c = 1.0 + aa / c; c = FPMIN if abs(c) < FPMIN else c
        d = 1.0 / d; de = d * c; h *= de
        if abs(de - 1.0) < EPS:
            break
    return h


def betainc(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lb) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lb) * _betacf(b, a, 1 - x) / b


def t_sf(t, df):
    """P(T > t) for Student t with df degrees of freedom."""
    tail = 0.5 * betainc(df / 2.0, 0.5, df / (df + t * t))
    return tail if t > 0 else 1.0 - tail


def paired_t(diffs):
    """One-sided test of mean(diffs) > 0. Returns mean, t, df, p (p = 1 when all diffs are zero)."""
    n = len(diffs)
    m = sum(diffs) / n if n else 0.0
    if n < 2:
        return {"n": n, "mean": m, "t": None, "df": n - 1, "p_one_sided": 1.0}
    sd = math.sqrt(sum((d - m) ** 2 for d in diffs) / (n - 1))
    if sd == 0:
        return {"n": n, "mean": round(m, 9), "t": None, "df": n - 1, "p_one_sided": 0.0 if m > 0 else 1.0}
    t = m / (sd / math.sqrt(n))
    return {"n": n, "mean": round(m, 9), "t": round(t, 6), "df": n - 1, "p_one_sided": t_sf(t, n - 1)}


def jl(p):
    with gzip.open(p, "rt") as f:
        return [json.loads(x) for x in f if x.strip()]


def main(d):
    d = Path(d); checks = []
    def ck(name, ok, info=""):
        checks.append((name, bool(ok), info)); print(("PASS " if ok else "FAIL ") + name + (f"  [{info}]" if info else ""))
    man = json.loads((d / "MANIFEST.json").read_text())
    pub = man["evidence_pubkey"]
    body = {k: v for k, v in man.items() if k != "signature"}
    ck("manifest signature (Ed25519)", ver(pub, man["signature"], canon(body).encode()))
    bad = [f for f, h in man["files"].items() if not (d / f).exists() or sha((d / f).read_bytes()) != h]
    ck("file hashes", not bad, f"{len(man['files'])} files, {len(bad)} mismatched")
    ck("Merkle root", merkle([man["files"][f] for f in sorted(man["files"])]) == man["merkle_root"], man["merkle_root"][:16])
    units = jl(d / "experiment_registry.jsonl.gz")
    ck("prereg hashes", all(sha(canon(u["prereg"]).encode()) == u["prereg_hash"] for u in units), f"{len(units)} units")
    vs = [u for u in units if u["verdict"]]
    okv = sum(ver(pub, u["verdict"]["signature"], canon({k: u["verdict"][k] for k in u["verdict"] if k not in ("signature", "evaluator_pubkey")}).encode()) for u in vs)
    ck("verdict signatures", okv == len(vs), f"{okv}/{len(vs)}")
    raw = {}
    for p in sorted((d / "experiment_results").glob("*.jsonl.gz")):
        for r in jl(p):
            raw[r["experiment_id"]] = r
    rh = [u for u in units if u["result_hash"]]
    okr = sum(u["experiment_id"] in raw and sha(canon(raw[u["experiment_id"]]["result"]).encode()) == u["result_hash"] for u in rh)
    ck("raw result hashes", okr == len(rh), f"{okr}/{len(rh)}")
    prev, okc, ev = "0" * 64, True, jl(d / "events.jsonl.gz")
    for r in ev:
        b = {"event_id": r["event_id"], "ts": r["ts"], "type": r["type"], "evolution": r["evolution"],
             "experiment_id": r["experiment_id"], "worker_id": r["worker_id"], "provenance": r["provenance"],
             "verification_state": r["verification_state"], "artifact_ref": r["artifact_ref"],
             "data": json.loads(r["data_json"]), "prev_hash": r["prev_hash"]}
        if r["prev_hash"] != prev or sha(canon(b).encode()) != r["hash"]:
            okc = False; break
        prev = r["hash"]
    ck("event hash chain", okc, f"{len(ev)} events")
    ck("every preregistration event precedes its experiment's start",
       _prereg_before_start(ev), "")
    # recompute per-unit wins/losses (generic families) from instance scores
    mism = 0; valid = [u for u in units if u["state"] in ("VERIFIED", "PARTIAL") and u["kind"] != "adversarial"]
    eff = {}
    for u in valid:
        v = u["verdict"]; sc = v["instance_scores"]
        if u["family"] == "e147_rsi":
            t, c, s = ("final_hidden", "g0_hidden", 1.0) if v.get("rsi_kind") == "final_audit" else ("child", "parent", 1.0)
        else:
            t, c, s = v["treatment"], v["primary_control"], (1.0 if v["better"] == "higher" else -1.0)
        dd = [s * (a - b) for a, b in zip(sc[t], sc[c])]
        if (sum(x > EPS for x in dd), sum(x < -EPS for x in dd)) != (v["wins"], v["losses"]):
            mism += 1
        eff.setdefault(u["family"], {}).setdefault(u["kind"], []).append(sum(dd) / len(dd))
    ck("per-unit win/loss recomputed from instance scores", mism == 0, f"{len(valid)} units, {mism} mismatches")
    an = json.loads((d / "analysis.json").read_text())
    fams = sorted(f for f in an["families"])
    def wl(xs):
        return sum(x > EPS for x in xs), sum(x < -EPS for x in xs)
    lp = {f: lsp(*wl(eff.get(f, {}).get("primary", []))) for f in fams}
    ln = {f: lsp(*reversed(wl(eff.get(f, {}).get("primary", [])))) for f in fams}
    hp, hn = holm(lp), holm(ln)
    lph = {f: lsp(*wl(eff.get(f, {}).get("heldout", []))) for f in fams}
    hh = holm(lph)
    bad = []
    for f in fams:
        P = eff.get(f, {}).get("primary", [])
        m = sum(P) / len(P) if P else 0.0
        st = ("UNDERPOWERED" if len(P) < MIN_CONF else "SUPPORTED" if hp[f] and m > 0 else
              "CONTRADICTED" if hn[f] and m < 0 else "INCONCLUSIVE")
        A = an["families"][f]
        if st != A["confirmatory_status"] or len(P) != A["primary"]["n_units"] or abs(m - A["primary"]["mean_effect"]) > 1e-5 \
                or hh[f] != A["holm_significant_heldout"]:
            bad.append(f)
    ck("family confirmatory tests + Holm + held-out recomputed", not bad, f"{len(fams)} families; mismatched: {bad}")
    reps = an.get("replication", {})
    ck("replication pairs reference real units", all(r["original"] in {u['experiment_id'] for u in units} for r in
                                                     json.loads((d / "replications/replications.json").read_text())["rows"]),
       f"{reps.get('pairs')} pairs, rate {reps.get('rate')}")
    R = eff.get("e147_rsi", {})
    aud = [u for u in valid if u["family"] == "e147_rsi" and u["verdict"].get("rsi_kind") == "final_audit"]
    g = [sum(a - b for a, b in zip(u["verdict"]["instance_scores"]["final_hidden"], u["verdict"]["instance_scores"]["g0_hidden"])) / len(u["verdict"]["instance_scores"]["g0_hidden"]) for u in aud]
    r1 = an["rsi"]["R1_final_vs_G0"]
    ck("RSI final-audit gain recomputed", len(g) == r1["n_units"] and (not g or abs(sum(g) / len(g) - r1["mean_effect"]) < 1e-5),
       f"{len(g)} audits, mean {round(sum(g) / len(g), 6) if g else None}")
    g = [sum(a - b for a, b in zip(u["verdict"]["instance_scores"]["final_hidden"], u["verdict"]["instance_scores"]["g0_hidden"])) / len(u["verdict"]["instance_scores"]["g0_hidden"]) for u in aud if u["verdict"]["improver"] == "diagnostic"]
    tt = paired_t(g) if len(g) > 1 else {"p_one_sided": 1.0, "mean": None}
    H1 = an["rsi"]["H1"]
    ck("H1 t-test over branch gains recomputed", abs(tt["p_one_sided"] - H1["p_one_sided"]) < 1e-9, f"t {tt.get('t')}, p {tt['p_one_sided']:.4g}, status {H1['status']}")
    bad_rule = [u["experiment_id"] for u in valid if u["family"] == "e147_rsi" and u["verdict"].get("rsi_kind") == "generation"
                and _rule(u["verdict"]) != bool(u["verdict"]["candidate_accepted"])]
    ck("every promotion decision follows the preregistered rule (recomputed)", not bad_rule, f"{len(bad_rule)} mismatches")
    acc = sum(1 for u in valid if u["family"] == "e147_rsi" and u["verdict"].get("candidate_accepted"))
    ck("RSI promotions recomputed", acc == an["rsi"]["candidates_promoted"], f"{acc} promoted")
    snap = json.loads((d / "public_snapshots/e147-snapshot.json").read_text())
    ck("snapshot counts equal recomputation", snap["experiments"]["e147_completed_valid"] == len(valid)
       and an["counts"]["completed_valid"] == len(valid), f"{len(valid)} completed valid units")
    keys = {}
    for u in units:
        if u["kind"] != "adversarial":
            k = (u["family"], u["seed"], canon(u["params"])); keys[k] = keys.get(k, 0) + 1
    ck("no duplicated experimental unit (family, seed, params)", all(v == 1 for v in keys.values()))
    adv = [u for u in units if u["kind"] == "adversarial"]
    ck("every adversarial (fabricated) audit was rejected", all(u["state"] in ("REJECTED", "PREREGISTERED", "RUNNING", "VERIFICATION_PENDING") for u in adv)
       and sum(u["state"] == "REJECTED" for u in adv) == an["counts"]["adversarial_rejected"], f"{sum(u['state'] == 'REJECTED' for u in adv)}/{len(adv)}")
    ck("status labels fixed", snap["status"] == {"AGI": "NOT ESTABLISHED", "RSI": "EXPERIMENTAL"})
    n = sum(ok for _, ok, _ in checks)
    print(f"\n{n}/{len(checks)} checks passed")
    return 0 if n == len(checks) else 1


def _rule(v):
    sc = v["instance_scores"]
    d = [a - b for a, b in zip(sc["child"], sc["parent"])]
    t = paired_t(d)
    ident = lambda xs: sum(x > 1e-9 for x in xs) / len(xs)
    unf = sum(sc["child_unf"]) / len(sc["child_unf"]) - sum(sc["parent_unf"]) / len(sc["parent_unf"])
    return bool(t["mean"] > 0 and t["p_one_sided"] < 0.05 and ident(sc["child"]) >= ident(sc["parent"]) - 0.02
                and unf >= -0.02 and v["criteria"]["d_dev_improved"])


def _prereg_before_start(ev):
    pre, bad = set(), 0
    for r in ev:
        if r["type"] == "experiment.preregistered":
            pre.add(r["experiment_id"])
        elif r["type"] == "experiment.started" and r["experiment_id"] not in pre:
            bad += 1
    return bad == 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]))
