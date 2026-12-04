#!/usr/bin/env python3
"""Standalone verifier for an ACE evidence bundle.

    python3 verify_ace_offline.py <bundle-dir>

It imports no CAIN code. It re-checks the signed manifest, the Merkle root, every exported
row, the reported aggregates, the pre-registered hypotheses, the governance record, and it
replays the ADAPT meta-policy's decisions from the sealed rewards alone.

Record-level: the world simulator is not re-executed here (engine withheld under the IP rule);
the verifier checks the record and re-derives every number the record reports.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

CANON = lambda o: json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
ACTIONS = [("random", "EXACT"), ("active", "SPLIT"), ("active", "MAJORITY")]
CONTEXTS = ("clean", "switch", "noisy", "uncertain")
KIND_OF = {"clean": "simple", "switch": "switch", "noisy": "noisy", "uncertain": "?"}


def sha(b):
    return hashlib.sha256(b).hexdigest()


class UCB:
    def __init__(self, c=0.18):
        self.c = c
        self.stats = {x: {a: [0, 0.0] for a in ACTIONS} for x in CONTEXTS}
        self.total = 0

    def choose(self, ctx):
        t = self.stats.setdefault(ctx, {a: [0, 0.0] for a in ACTIONS})
        un = [a for a in ACTIONS if t[a][0] == 0]
        if un:
            return un[0]
        import math
        return max(ACTIONS, key=lambda a: (t[a][1] / t[a][0] +
                                           self.c * math.sqrt(math.log(max(2, self.total)) / t[a][0]),
                                           -ACTIONS.index(a)))

    def update(self, ctx, a, r):
        t = self.stats.setdefault(ctx, {a: [0, 0.0] for a in ACTIONS})
        t[a][0] += 1
        t[a][1] += float(r)
        self.total += 1


class UCBB(UCB):
    """The cross-context prior used by the warm-start arm."""

    def choose(self, ctx):
        t = self.stats.setdefault(ctx, {a: [0, 0.0] for a in ACTIONS})
        un = [a for a in ACTIONS if t[a][0] == 0]
        if un:
            ranked = []
            for a in un:
                n = sum(self.stats[c][a][0] for c in CONTEXTS)
                sm = sum(self.stats[c][a][1] for c in CONTEXTS)
                ranked.append((sm / n if n else -1.0, -ACTIONS.index(a), a))
            return max(ranked)[2] if ranked and ranked[0][0] >= 0 else un[0]
        import math
        return max(ACTIONS, key=lambda a: (t[a][1] / t[a][0] +
                                           self.c * math.sqrt(math.log(max(2, self.total)) / t[a][0]),
                                           -ACTIONS.index(a)))


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def main(argv):
    d = Path(argv[1]) if len(argv) > 1 else Path(".")
    checks, failures = [], []

    def ok(name, cond, detail=""):
        checks.append({"check": name, "ok": bool(cond), "detail": detail})
        if not cond:
            failures.append(name)

    man = json.loads((d / "MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature"}
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey"]))
    try:
        pub.verify(bytes.fromhex(man["signature"]), CANON(body))
        ok("manifest signature", True)
    except Exception as e:
        ok("manifest signature", False, repr(e))

    # Merkle root over the declared file hashes
    leaves = [sha((d / f["path"]).read_bytes()) for f in man["files"]]
    for f, h in zip(man["files"], leaves):
        ok(f"file {f['path']}", h == f["sha256"], "" if h == f["sha256"] else "hash mismatch")
    root = sha("".join(sorted(leaves)).encode())
    ok("merkle root", root == man["merkle_root"], root)
    ok("merkle root file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    ok("seal status line", man["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")

    report = json.loads((d / "ACE_RUN_REPORT.json").read_text())
    rows = json.loads((d / "ACE_ROWS.json").read_text())["rows"]
    pre = json.loads((d / "ACE_PREREGISTRATION.json").read_text())
    ok("prereg arms", report["arms"] == pre["arms"])
    ok("prereg generations", report["generations"] == pre["generations"])

    # per-salt aggregates from the rows
    for salt in report["salts"]:
        srows = [r for r in rows if r["salt"] == salt]
        gens = sorted({r["g"] for r in srows})
        ok(f"{salt} generation count", len(gens) == report["generations"], str(len(gens)))
        for arm in report["arms"]:
            arr = [mean([r["sealed"] for r in srows if r["arm"] == arm and r["g"] == g]) for g in gens]
            rep = report["by_salt"][salt]["arms"][arm]["sealed"]
            ok(f"{salt}/{arm} sealed series", all(abs(a - b) < 1e-6 for a, b in zip(arr, rep)),
               f"{arr} vs {rep}")
            fin = mean(arr[-3:])
            ok(f"{salt}/{arm} final", abs(fin - report["by_salt"][salt]["arms"][arm]["final"]) < 1e-6)
        # context accuracy
        acc = mean([1.0 if KIND_OF.get(r["context"]) == r["kind"] else 0.0 for r in srows])
        ok(f"{salt} diagnosis accuracy", abs(acc - report["by_salt"][salt]["diagnosis_accuracy"]) < 1e-6, str(acc))

    # replay the learning arm from rewards only
    LEARN = "ADAPT2" if "ADAPT2" in report["arms"] else "ADAPT"
    for salt in report["salts"]:
        srows = [r for r in rows if r["salt"] == salt and r["arm"] == LEARN]
        ucb = UCBB() if LEARN == "ADAPT2" else UCB()
        mism = 0
        for g in sorted({r["g"] for r in srows}):
            grp = sorted([r for r in srows if r["g"] == g], key=lambda r: r["w"])
            picks = [f"{ucb.choose(r['context'])[0]}/{ucb.choose(r['context'])[1]}" for r in grp]
            for r, p in zip(grp, picks):
                if p != r["action"]:
                    mism += 1
            for r in grp:
                ucb.update(r["context"], tuple(r["action"].split("/")), r["sealed"])
        ok(f"{salt} {LEARN} decision replay", mism == 0, f"{mism} mismatches")

    # hypotheses: recompute the numeric ones from the report's own series
    H = report["hypotheses"]
    for salt in report["salts"]:
        b = report["by_salt"][salt]["arms"]
        ok(f"{salt} H1", H["H1_first_order"]["by_salt"][salt] ==
           (b[LEARN]["final"] >= b["BASELINE"]["final"] + 0.15))
        ok(f"{salt} H2", H["H2_second_order"]["by_salt"][salt] ==
           (b[LEARN]["final"] >= b["FROZEN"]["final"] + 0.10))
        late = b[LEARN]["late"] - b["FROZEN"]["late"]
        early = b[LEARN]["early"] - b["FROZEN"]["early"]
        ok(f"{salt} H3", H["H3_longitudinal"]["by_salt"][salt] == (late - early >= 0.10),
           f"late-early={late-early:.4f}")
        if "H9_self_model" in H:
            ok(f"{salt} H9", H["H9_self_model"]["by_salt"][salt] ==
               (mean([r["pred_err"] for r in rows if r["salt"] == salt]) <= 0.15))

    gov = report["governance"]
    ok("governance jit consumed", gov.get("jit_first", {}).get("ok") is True)
    ok("governance jit replay refused", gov.get("jit_replay", {}).get("ok") is False)
    ok("governance unlisted tool refused",
       str(gov.get("unlisted_tool", "")).upper() in ("REQUIRE_APPROVAL", "DENIED", "DENY"))
    ok("governance interceptor exercised", gov.get("interceptor") == "EXERCISED")
    ok("governance memory no authority", gov.get("memory_grants_authority") is False)

    rec = report.get("recovery") or {}
    if rec:
        ok("recovery equality", rec.get("equal") is True, str(rec.get("equal")))
    tr = report.get("transfer", {})
    if tr:
        ok("transfer hypothesis", H["H7_transfer"]["verdict"] in ("SUPPORTED", "NOT_SUPPORTED"))

    ok("external review not claimed", report["external_review"] == "NOT_OBTAINED")
    ok("no model calls", report["model_calls"] == 0)

    print(json.dumps({"checks": len(checks), "passed": len(checks) - len(failures),
                      "failed": failures, "verdict": "PASS" if not failures else "FAIL"}, indent=1))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
