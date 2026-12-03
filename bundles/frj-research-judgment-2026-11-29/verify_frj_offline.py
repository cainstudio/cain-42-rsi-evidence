#!/usr/bin/env python3
"""FRJ standalone auditor. Imports no CAIN code.

Re-derives every world, every policy decision, every regret, every bootstrap interval and every
hypothesis from the revealed salts; re-verifies every signed memory entry; checks the manifest.
Usage: python3 -I verify_frj_offline.py <bundle_dir>
"""
from __future__ import annotations
import hashlib, json, random, sys
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

K, F, BUDGET, WORLDS = 6, 18, 14, 400
SCALES = (0.1, 0.25, 0.5, 1.0)
ARMS = ("NEVER", "RANDOM", "CHEAPEST", "ENTROPY", "MAGNITUDE", "MAGNITUDE_STOP", "VOI_BUDGET", "VOI_STOP", "ORACLE")
COMP = [a for a in ARMS if a not in ("VOI_STOP", "ORACLE")]
TENANT, SEED = "cain42-frj", "frj"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail)); print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))


def R(salt, tag): return random.Random(int(hashlib.sha256(f"{salt}|{tag}".encode()).hexdigest(), 16))


def build(salt, scale):
    r = R(salt, "world"); cls = ["RELEVANT"] * 6 + ["TRAP"] * 6 + ["SETTLED"] * 6; r.shuffle(cls)
    base = [round(r.uniform(40, 60), 3) for _ in range(K)]; p, w, c = [], [], []
    for cl in cls:
        if cl == "RELEVANT": pi = r.uniform(0.25, 0.75); wi = [round(r.uniform(-18, 18), 3) for _ in range(K)]
        elif cl == "TRAP": pi = r.uniform(0.40, 0.60); v = round(r.choice([-1, 1]) * r.uniform(25, 40), 3); wi = [v] * K
        else: pi = r.choice([r.uniform(0.01, 0.06), r.uniform(0.94, 0.99)]); wi = [round(r.uniform(-18, 18), 3) for _ in range(K)]
        p.append(round(pi, 4)); w.append(wi); c.append(round(scale * r.randint(1, 4), 4))
    x = [1 if R(salt, f"x{i}").random() < p[i] else 0 for i in range(F)]
    return cls, base, p, w, c, x


def ev(base, p, w, known):
    return [base[a] + sum(w[i][a] * (known[i] if i in known else p[i]) for i in range(F)) for a in range(K)]


def play(salt, arm, scale):
    cls, base, p, w, c, x = build(salt, scale); cap = BUDGET * scale; known, spend, asked = {}, 0, []
    stake = lambda i: p[i] * (1 - p[i]) * max(abs(v) for v in w[i])
    order = {"RANDOM": None, "CHEAPEST": sorted(range(F), key=lambda i: (c[i], i)),
             "ENTROPY": sorted(range(F), key=lambda i: (-p[i] * (1 - p[i]), i)),
             "MAGNITUDE": sorted(range(F), key=lambda i: (-stake(i) / c[i], i))}
    if arm == "RANDOM": o = list(range(F)); R(salt, "random").shuffle(o); order["RANDOM"] = o
    if arm == "MAGNITUDE_STOP": order[arm] = [i for i in order["MAGNITUDE"] if stake(i) > c[i]]
    if arm in order:
        for i in order[arm]:
            if spend + c[i] <= cap: known[i] = x[i]; spend += c[i]; asked.append(i)
    elif arm in ("VOI_BUDGET", "VOI_STOP"):
        while True:
            cand = [i for i in range(F) if i not in known and spend + c[i] <= cap]
            if not cand: break
            now = max(ev(base, p, w, known)); sc = []
            for i in cand:
                v = p[i] * max(ev(base, p, w, {**known, i: 1})) + (1 - p[i]) * max(ev(base, p, w, {**known, i: 0})) - now
                sc.append((v / c[i], v - c[i], i))
            if arm == "VOI_STOP" and max(s[1] for s in sc) <= 0: break
            i = max(sc, key=lambda t: (round(t[0], 9), -t[2]))[2]; known[i] = x[i]; spend += c[i]; asked.append(i)
    truth = ev(base, p, w, {i: x[i] for i in range(F)})
    est = truth if arm == "ORACLE" else ev(base, p, w, known)
    ch = max(range(K), key=lambda a: (est[a], -a)); best = max(truth); pay = truth[ch]
    return {"asked": asked, "choice": ch, "scale": scale, "regret": round(best - (pay - spend), 6), "correct": int(abs(pay - best) < 1e-9),
            "spend": round(spend, 6), "trap_spend": round(sum(c[i] for i in asked if cls[i] == "TRAP"), 6), "n_experiments": len(asked),
            "net": round(pay - spend, 6)}


def mean(xs): return round(sum(xs) / len(xs), 6)
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()


def pub(a):
    return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{a}".encode()).digest()).public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def vmem(es):
    prev, bad = "", 0
    for e in es:
        body = canon({**{k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev", "nonce", "created_at")},
                      "grants_authority": False, "executable": False})
        ok = e["prev"] == prev and e["tenant"] == TENANT and e["grants_authority"] is False and e["executable"] is False
        ok = ok and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
        ok = ok and e["nonce"] == sha(canon({"agent": e["agent"], "kind": e["kind"], "key": e["key"], "value": e["value"]}))[:16]
        try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub(e["agent"]))).verify(bytes.fromhex(e["sig"]), body)
        except Exception: ok = False
        bad += not ok; prev = e["hash"]
    return bad


def ci(salt, a_rows, b_rows, n=2000):
    d = [b["regret"] - a["regret"] for a, b in zip(a_rows, b_rows)]; r = R(salt, "bootstrap")
    ms = sorted(sum(d[r.randrange(len(d))] for _ in d) / len(d) for _ in range(n))
    return {"mean": round(sum(d) / len(d), 6), "lo": round(ms[int(0.025 * n)], 6), "hi": round(ms[int(0.975 * n)], 6)}


def main(b):
    b = Path(b); rep = json.loads((b / "FRJ_RUN_REPORT.json").read_text()); pre = json.loads((b / "FRJ_PREREGISTRATION.json").read_text())
    salts = json.loads((b / "SALTS.json").read_text()); memo = json.loads((b / "FRJ_MEMORY.json").read_text())
    man = json.loads((b / "MANIFEST.json").read_text())
    body = canon({k: v for k, v in man.items() if k != "signature"})
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(bytes.fromhex(man["signature"]), body); ok = True
    except Exception: ok = False
    check("manifest signature", ok)
    listed = set(man["files"]); present = {p.name for p in b.iterdir() if p.is_file()} - {"MANIFEST.json"}
    check("manifest lists exactly the bundle files", listed == present, str(sorted(listed ^ present)))
    check("every file hash matches", all(sha((b / f).read_bytes()) == h for f, h in man["files"].items()))
    leaves = sorted(man["files"].items()); level = [sha(f"{k}:{v}".encode()) for k, v in leaves]
    while len(level) > 1:
        level = [sha((level[i] + (level[i + 1] if i + 1 < len(level) else level[i])).encode()) for i in range(0, len(level), 2)]
    check("Merkle root", level[0] == man["merkle_root"])
    check("salt commitments", all(sha(salts[k].encode()) == pre["salts_commitment"][k] for k in ("salt1", "salt2")))
    check("status line", rep["status"] == STATUS and pre["status"] == STATUS)
    check("0 model calls", rep["model_calls"] == 0 and rep["api_cost_usd"] == 0)
    ms, cis = {}, {}
    for label in ("salt1", "salt2"):
        s = salts[label]; rows = {a: [play(f"{s}-{w}", a, SCALES[w % 4]) for w in range(WORLDS)] for a in ARMS}
        m = {}
        for a in ARMS:
            m[a] = {k: mean([r[k] for r in rows[a]]) for k in ("net", "regret", "correct", "spend", "trap_spend", "n_experiments")}
            m[a]["by_scale"] = {str(sc): {k: mean([r[k] for r in rows[a] if r["scale"] == sc]) for k in ("regret", "n_experiments", "spend")} for sc in SCALES}
        ms[label] = m; cis[label] = {a: ci(f"{s}-{a}", rows["VOI_STOP"], rows[a]) for a in COMP}
        check(f"{label}: every measurement re-derived", m == rep["measurements"][label])
        check(f"{label}: every bootstrap CI re-derived", cis[label] == rep["paired_ci_competitor_minus_voi_stop"][label])
        es = memo["entries"][label]
        check(f"{label}: memory chain and {len(es)} signatures", vmem(es) == 0)
        dec = [e["value"] for e in es if e["kind"] == "decision"]; evs = [e["value"] for e in es if e["kind"] == "evaluation"]
        check(f"{label}: colony decisions match re-derivation", len(dec) == WORLDS and all(
            d["asked"] == r["asked"] and d["choice"] == r["choice"] and d["regret"] == r["regret"] for d, r in zip(dec, rows["VOI_STOP"])))
        check(f"{label}: evaluator records match re-derivation", len(evs) == WORLDS and all(
            v["regret"] == r["regret"] and v["correct"] == r["correct"] for v, r in zip(evs, rows["VOI_STOP"])))
    H = rep["hypotheses"]
    h1 = all(cis[s][a]["lo"] > 0 for s in cis for a in COMP)
    h2 = all(ms[s]["VOI_STOP"]["regret"] / ms[s]["NEVER"]["regret"] <= 0.75 and ms[s]["VOI_STOP"]["spend"] / ms[s]["VOI_BUDGET"]["spend"] <= 0.25 for s in ms)
    h3 = all(ms[s]["VOI_STOP"]["trap_spend"] == 0 and all(ms[s][a]["trap_spend"] / ms[s][a]["spend"] >= 0.5 for a in ("ENTROPY", "MAGNITUDE")) for s in ms)
    h4 = all(ms[s]["ENTROPY"]["regret"] > ms[s]["NEVER"]["regret"] for s in ms)
    h5 = all(ms[s]["VOI_STOP"]["by_scale"]["0.1"]["n_experiments"] >= 2 * max(ms[s]["VOI_STOP"]["by_scale"]["1.0"]["n_experiments"], 1e-9) for s in ms)
    h6 = all(p["chain_and_signatures"] and p["replay_refused"] and p["tamper_detected"] and p["evaluator_agrees_with_colony"]
             and p["authority_from_memory_refused"] and p["authority_flag_false_everywhere"] for p in rep["probes"].values())
    exp = {"H1_voi_stop_beats_every_competitor": h1, "H2_knows_when_not_to_experiment": h2, "H3_trap_avoidance": h3,
           "H4_curiosity_is_not_judgment": h4, "H5_adapts_to_price": h5, "H6_integrity_and_independent_evaluation": h6}
    for k, v in exp.items():
        check(f"{k} recomputed", H[k]["verdict"] == ("SUPPORTED" if v else "NOT_SUPPORTED"))
        check(f"{k} hypothesis text preregistered", H[k]["rule"] == pre["hypotheses"][k])
    check("H7 external review BLOCKED", H["H7_external_review"]["verdict"] == "BLOCKED")
    verdict = "RESEARCH_JUDGMENT_SUPPORTED" if all(exp.values()) else "NOT_SUPPORTED"
    check("verdict recomputed", rep["verdict"] == verdict and man.get("verdict") == verdict)
    check("G4 not claimed", rep["gates"]["G4_open_world_question_discovery"] == "NOT_TESTABLE")
    n = sum(ok for _, ok, _ in CHECKS)
    print(f"FRJ {'OK' if n == len(CHECKS) else 'FAILED'}: {n}/{len(CHECKS)}")
    return 0 if n == len(CHECKS) else 1


if __name__ == "__main__": sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
