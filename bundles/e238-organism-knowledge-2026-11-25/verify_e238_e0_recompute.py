"""E238 e0 verdicts from raw rows (stdlib only)."""
import json, math, sys
from pathlib import Path
FAMS = ("A", "B", "C", "D", "E", "F", "G", "H", "I")


def mc(a, b, two=False):
    A, B = set(a), set(b); x = len(A - B); y = len(B - A); n = x + y
    p1 = sum(math.comb(n, k) for k in range(x, n + 1)) / 2 ** n if n else 1.0
    if two:
        p1 = min(1.0, 2 * min(p1, sum(math.comb(n, k) for k in range(0, x + 1)) / 2 ** n if n else 1.0))
    return {"child_only": x, "parent_only": y, "n": n, "p": p1}


def holm(d):
    o = sorted(d.items(), key=lambda kv: kv[1]); out = {}; prev = 0.0
    for i, (k, p) in enumerate(o):
        prev = max(prev, min(1.0, (len(o) - i) * p)); out[k] = prev
    return out


def pooled(res, sal, arm, fams=FAMS):
    return [f + ":" + u for f in fams for u in res[f]["arms"][sal].get(arm, [])]


def analyze(res):
    out = {}
    for sal in ("main", "replication"):
        P = lambda a, fams=FAMS: pooled(res, sal, a, fams)
        c = {"K1": mc(P("haiku_validated"), P("frozen")), "K2": mc(P("haiku_validated"), P("learned")),
             "K3": mc(P("learned+haiku"), P("learned")), "K4": mc(P("haiku_validated"), P("random"))}
        h = holm({k: v["p"] for k, v in c.items()})
        sig = {k: c[k]["child_only"] > c[k]["parent_only"] and h[k] < 0.05 for k in c}
        raw = mc(P("haiku_raw"), P("haiku_validated"))
        new = mc(P("haiku_validated", ("G", "H", "I")), P("learned", ("G", "H", "I")))
        k8 = mc(P("sonnet_validated"), P("haiku_validated"), two=True)
        totals = {a: len(P(a)) for a in res["A"]["arms"][sal]}
        per_family = {f: {a: len(v) for a, v in res[f]["arms"][sal].items()} for f in FAMS}
        out[sal] = {"contrasts": c, "holm": h, "significant": sig, "K5": {**raw, "holds": raw["child_only"] - raw["parent_only"] <= 5},
                    "K6": {**new, "holds": new["child_only"] > new["parent_only"] and new["p"] < 0.05}, "K8": k8,
                    "totals": totals, "of": 48 * len(FAMS), "per_family": per_family}
    m, r = out["main"], out["replication"]
    K = {"K1": m["significant"]["K1"], "K2": m["significant"]["K2"], "K3": m["significant"]["K3"], "K4": m["significant"]["K4"],
         "K5": m["K5"]["holds"], "K6": m["K6"]["holds"], "K7": r["significant"]["K1"] and r["significant"]["K2"] and r["significant"]["K4"]}
    sel = {f: res[f]["selection"] for f in FAMS}
    refused = {f: {t: len(s["raw"]) - len(s["validated"]) for t, s in sel[f].items()} for f in FAMS}
    return {"verdict": "MODEL_KNOWLEDGE_SUPPORTED" if all(K[k] for k in ("K1", "K2", "K4", "K7")) else "MODEL_KNOWLEDGE_NOT_SUPPORTED",
            "K": K, "salt_sets": out, "selection": sel, "proposals_refused_by_gate": refused}


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_text())), indent=1))
