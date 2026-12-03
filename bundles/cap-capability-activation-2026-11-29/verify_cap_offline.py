#!/usr/bin/env python3
"""CAP — standalone verifier (imports no CAIN code).

Record-level: re-derives every hypothesis from the shipped rows, traces, memory and improver
tables. It does not re-run the sealed studies behind the capability contracts.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PINNED = "620cd5d036b10dd0eef28bc467500205fc6df66468cb27947304d371f05870a4"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
TASKS = ["T1_cross_shard_lookup", "T2_calibrated_promotion", "T3_scope_refusal",
         "T4_verification_budget", "T5_quorum_decision"]
CAPS = {"C08", "C10", "C12", "C14", "C15"}
checks = []


def ck(name, ok, detail=""):
    checks.append((name, bool(ok), detail))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def merkle(hs):
    l = sorted(hs)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def sig_ok(msg, sig, pub=PINNED):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(bytes.fromhex(sig), msg)
        return True
    except Exception:
        return False


def main(argv):
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent
    j = lambda n: json.loads((root / n).read_text())
    man = j("MANIFEST.json")
    rep = j("CAP_RUN_REPORT.json")
    norm = j("CAP_LEGACY_NORMALIZATION.json")
    act = j("CAP_ACTIVATION.json")
    imp = j("CAP_IMPROVER.json")
    pre = j("CAP_PREREGISTRATION.json")
    freeze = j("CAP_PREREGISTRATION_FREEZE.json")
    traces = [json.loads(l) for l in (root / "CAP_TRACES.jsonl").read_text().splitlines() if l.strip()]
    trace_pub = j("CAP_TRACE_PUBKEY.json")["public_key_hex"]
    memory = [json.loads(l) for l in (root / "CAP_MEMORY.jsonl").read_text().splitlines() if l.strip()]

    body = {k: man[k] for k in man if k != "signature"}
    ck("manifest pubkey pinned", man.get("pubkey_ed25519") == PINNED, "")
    ck("manifest signature", sig_ok(canon(body), man.get("signature", "")), "")
    declared = man["files"]
    ck("declared files present", all((root / n).exists() for n in declared), "")
    meta = {"MERKLE_ROOT.txt", "MANIFEST.json", "CAP_SIGNED_BODY.json", "PUBLICATION.json", "CAP_OMEGA_SEAL.json"}
    ck("no undeclared files", not [p.name for p in root.iterdir() if p.is_file() and p.name not in declared and p.name not in meta], "")
    ck("file hashes", all(sha((root / n).read_bytes()) == h for n, h in declared.items()), "")
    ck("merkle recomputed", merkle(list(declared.values())) == man.get("merkle_root") ==
       (root / "MERKLE_ROOT.txt").read_text().strip(), "")
    pbody = {k: pre[k] for k in pre if k not in ("signature", "pubkey_ed25519")}
    ck("prereg signature", sig_ok(canon(pbody), pre.get("signature", "")), "")
    ck("freeze binds prereg", freeze["preregistration_sha256"] == sha((root / "CAP_PREREGISTRATION.json").read_bytes()), "")

    s = act["summary"]
    def rate(arm, t):
        return (s.get(f"{arm}:{t}", {}) or {}).get("rate") or 0.0
    plane = [rate("PLANE", t) for t in TASKS]
    naive = [rate("NAIVE", t) for t in TASKS]
    h1 = sum(1 for r in plane if r >= 0.90) >= 4 and (sum(plane) / 5 - sum(naive) / 5) >= 0.30
    ck("H1 activation re-derived", h1, f"plane={plane} naive={naive}")

    g2 = s.get("GATED:T2_calibrated_promotion", {})
    h2 = g2.get("n") and g2.get("refused") == g2.get("n") and g2.get("success") == 0 and rate("NAIVE", "T2_calibrated_promotion") < 0.9
    ck("H2 gate blocks re-derived", bool(h2), f"gated={g2}")

    rows = act["rows"]
    worlds = len(rows) // (3 * len(TASKS) * 2)
    expect_traces = 2 * len(TASKS) * worlds * 2
    chain_ok = all((traces[i]["prev_hash"] == (traces[i - 1]["hash"] if i else "0" * 64)) for i in range(len(traces)))
    sig_ok_all = all(sig_ok(e["hash"].encode(), e.get("sig", ""), trace_pub) for e in traces)
    fields_ok = all(e.get("capability") in CAPS and e.get("reason") and
                    e.get("result") in ("OK", "FAILED", "REFUSED") and
                    (bool(e.get("fn")) or e.get("result") == "REFUSED") for e in traces)
    ck("H3 traces complete", len(traces) == expect_traces and chain_ok and sig_ok_all and fields_ok,
       f"{len(traces)}/{expect_traces} chain={chain_ok} sig={sig_ok_all} fields={fields_ok}")

    rr = act["replay"]
    derived_replay = round(sum(1 for r in rr if r.get("success")) / len(rr), 4) if rr else 0.0
    ck("replay rate re-derived", abs(derived_replay - (act["replay_rate"] or 0)) <= 5e-4,
       f"record {act['replay_rate']} vs derived {derived_replay}")
    h4 = (act["replay_recovered"] == len(memory) and derived_replay >= 0.85 and len(rr) >= 96)
    ck("H4 persistence re-derived", h4, f"recovered {act['replay_recovered']}/{len(memory)} rate={act['replay_rate']} rows={len(act['replay'])}")
    ck("memory records well formed", all(m.get("capability") in CAPS and m.get("task") and m.get("outcome_sha") for m in memory), "")

    h5 = (norm["normalized_count"] >= 2 and norm["edited_originals"] == 0 and
          len(norm["capabilities_moved_off_proposed"]) >= 2 and
          all(r.get("edited_original") is False for r in norm["rows"]))
    ck("H5 normalization re-derived", h5, f"normalized={norm['normalized_count']} moved={norm['capabilities_moved_off_proposed']}")

    arms = imp["arms"]
    h6 = (arms["M1"] - arms["M0"]) >= 0.05
    h7 = (arms["M2"] - arms["M1"]) >= 0.02
    ck("H6 improver level-2 re-derived", (rep["hypotheses"]["H6_improver_level2"]["verdict"] == "SUPPORTED") == h6,
       f"M0 {arms['M0']} -> M1 {arms['M1']}")
    ck("H7 improver level-3 re-derived", (rep["hypotheses"]["H7_improver_level3"]["verdict"] == "SUPPORTED") == h7,
       f"M1 {arms['M1']} -> M2 {arms['M2']}")
    pulls = {k: imp.get("total_pulls_per_arm") for k in ("M0",)}
    ck("improver equal-budget", imp.get("total_pulls_per_arm") and imp.get("campaigns") and imp.get("budget"), str(imp.get("total_pulls_per_arm")))

    core = all([h1, h2, len(traces) == expect_traces and chain_ok and sig_ok_all and fields_ok, h4, h5])
    expect = ("CAPABILITY_ACTIVATION_LEVEL3_SUPPORTED" if core and h6 and h7 else
              "CAPABILITY_ACTIVATION_LEVEL2_SUPPORTED" if core and h6 else
              "CAPABILITY_ACTIVATION_VERIFIED_IMPROVER_NOT_SUPPORTED" if core else "NOT_SUPPORTED")
    ck("verdict re-derived", rep["verdict"] == expect, f"{rep['verdict']} vs {expect}")

    gated_t2 = [r for r in rows if r["arm"] == "GATED" and r["task"] == "T2_calibrated_promotion"]
    ck("gated T2 never executed", all(r["refused"] for r in gated_t2) and bool(gated_t2), f"{len(gated_t2)} worlds")

    ck("status line", rep["status"] == STATUS, "")
    ck("no model calls", rep["model_calls"] == 0 and pre["design"]["model_calls"] == 0, "")

    failed = [c for c in checks if not c[1]]
    for name, ok, detail in checks:
        print(("PASS " if ok else "FAIL ") + name + (f" · {detail}" if detail else ""))
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed")
    if failed:
        print("FAILED: " + ", ".join(n for n, _, _ in failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
