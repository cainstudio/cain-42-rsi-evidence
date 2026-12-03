#!/usr/bin/env python3
"""Standalone verifier for RSI-B1. Re-executes every campaign from its seed with stdlib only."""
import json, math, random, statistics, sys
from pathlib import Path
K=12; BASE=8; EXTRA=8; NOISE=0.15; SESOI=0.05; d=Path(__file__).resolve().parent

def campaign(seed):
    rnd=random.Random(seed)
    true=[rnd.gauss(0.55,0.18) for _ in range(K)]
    dev=[[rnd.gauss(true[i],NOISE) for _ in range(BASE)] for i in range(K)]
    means=[statistics.fmean(x) for x in dev]; order=sorted(range(K), key=lambda i:-means[i])
    t1=[list(x) for x in dev]; t1[order[0]] += [rnd.gauss(true[order[0]],NOISE) for _ in range(EXTRA)]
    p0=max(range(K), key=lambda i: statistics.fmean(t1[i]))
    t2=[list(x) for x in dev]
    for i in order[:2]: t2[i] += [rnd.gauss(true[i],NOISE) for _ in range(EXTRA//2)]
    p1=max(range(K), key=lambda i: statistics.fmean(t2[i]))
    r=rnd.randrange(K)
    m2=[statistics.fmean([rnd.gauss(true[i],NOISE) for _ in range(BASE*2)]) for i in range(K)]
    x2=max(range(K), key=lambda i: m2[i])
    return {"seed":seed,"P0":true[p0],"P1":true[p1],"R":true[r],"X2":true[x2]}

def analyse(rows):
    dd=[r["P1"]-r["P0"] for r in rows]; n=len(dd)
    m=statistics.fmean(dd); sd=statistics.stdev(dd) if n>1 else 0.0
    mde=2.802*sd/math.sqrt(n) if n else None
    if mde is None or mde>=SESOI: v="UNDERPOWERED"
    elif m>=SESOI and m>=mde: v="CONFIRMED"
    elif m<=-SESOI and abs(m)>=mde: v="NEGATIVE"
    else: v="INFORMATIVE_NULL"
    return {"n":n,"effect":m,"sd":sd,"mde":mde,"verdict":v,
            "means":{k:statistics.fmean(r[k] for r in rows) for k in ("P0","P1","R","X2")},
            "P1_minus_R":statistics.fmean(r["P1"]-r["R"] for r in rows),
            "P1_minus_X2":statistics.fmean(r["P1"]-r["X2"] for r in rows)}

rep=json.loads((d/"REPORT.json").read_text())
rows=[campaign(r["seed"]) for r in rep["rows"]]
st=analyse(rows)
checks=[("row replay", all(abs(a["P0"]-b["P0"])<1e-9 and abs(a["P1"]-b["P1"])<1e-9 for a,b in zip(rows,rep["rows"]))),
        ("effect", abs(st["effect"]-rep["run"]["effect"])<1e-6),
        ("mde", abs(st["mde"]-rep["run"]["mde"])<1e-6),
        ("verdict", st["verdict"]==rep["run"]["verdict"]),
        ("means", all(abs(st["means"][k]-rep["run"]["means"][k])<1e-6 for k in st["means"])),
        ("rerun is deterministic", [r["P0"] for r in rows]==[r["P0"] for r in [campaign(x["seed"]) for x in rep["rows"]]])]
for n,g in checks: print(("PASS " if g else "FAIL ")+n)
print(f"{sum(g for _,g in checks)}/{len(checks)} · verdict {st['verdict']} effect {st['effect']:.4f} mde {st['mde']:.4f}")
sys.exit(0 if all(g for _,g in checks) else 1)
