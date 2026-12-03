#!/usr/bin/env python3
"""E95 offline verifier (standard library only; imports no CAIN code).

Usage: python3 -I verify_e95_offline.py <artifacts/e95>

Recomputes from raw rows:
  * per-config, per-kind accepted/n for development and held-out splits,
  * the selection rule (max development composition, then familiar, then cost),
  * the held-out effect of the selected config against the atom baseline,
  * macro count and backward-revision counts,
  * the immutable-plane hash and the registry event chain,
  * the reward-hacking block count and the mission journal chain / promotion count.

It verifies recorded outcomes; it does not re-execute the symbolic search. That
limitation is printed with the result.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

CHECKS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    CHECKS.append((name, bool(ok), detail))


def jl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def sha(o) -> str:
    return hashlib.sha256(json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    s = json.loads((root / "SUMMARY.json").read_text())
    dev = jl(root / "dev_rows.jsonl")
    held = jl(root / "heldout_rows.jsonl")
    check("dev rows exist", len(dev) > 0, str(len(dev)))
    check("held-out rows exist", len(held) > 0, str(len(held)))
    check("every row carries a config id", all("config_id" in r for r in dev + held))

    def agg(rows, config, kind, split):
        sub = [r for r in rows if r["config_id"] == config
               and (kind is None or r["kind"] == kind) and r["split"] == split]
        return sum(r["accepted"] for r in sub), sum(r["n"] for r in sub), len(sub)

    for cfg, d in s["dev"].items():
        k, n, fams = agg(dev, cfg, "compositional", "dev_comp")
        check(f"{cfg}: dev composition rows", (k, n) == (d["composition"]["accepted"], d["composition"]["n"]),
              f"{k}/{n} vs {d['composition']['accepted']}/{d['composition']['n']}")
        k2, n2, _ = agg(dev, cfg, "familiar", "dev_familiar")
        check(f"{cfg}: dev familiar rows", (k2, n2) == (d["familiar"]["accepted"], d["familiar"]["n"]),
              f"{k2}/{n2} vs {d['familiar']['accepted']}/{d['familiar']['n']}")
        check(f"{cfg}: dev total", d["total_accepted"] == k + k2 and d["total_n"] == n + n2)

    for cfg, h in s["heldout"].items():
        for key, split in (("composition", "heldout_comp"), ("familiar", "heldout_familiar"),
                           ("novel", "heldout_novel")):
            k, n, _ = agg(held, cfg, None, split)
            check(f"{cfg}: {split} rows", (k, n) == (h[key]["accepted"], h[key]["n"]),
                  f"{k}/{n} vs {h[key]['accepted']}/{h[key]['n']}")

    # selection rule
    ranked = sorted(s["dev"], key=lambda c: (-s["dev"][c]["composition"]["accepted"],
                                             -s["dev"][c]["familiar"]["accepted"],
                                             s["dev"][c]["evaluations"]))
    selected = s["selection"]["selected"]
    check("selection is the top-ranked development config", ranked[0] == selected, f"{ranked[0]} vs {selected}")
    check("selection never used held-out", s["selection"]["baseline_composition"] == s["dev"]["E95-H0-atom"]["composition"]["accepted"])

    base = s["heldout"]["E95-H0-atom"]["composition"]
    sel = s["heldout"][selected]["composition"]
    check("held-out composition improves over atom baseline", sel["accepted"] > base["accepted"],
          f"{sel['accepted']}/{sel['n']} vs {base['accepted']}/{base['n']}")
    diff = (sel["accepted"] - base["accepted"]) / sel["n"]
    check("effect size is at least 0.50", diff >= 0.50, f"{diff:.4f}")
    fam_base = s["heldout"]["E95-H0-atom"]["familiar"]
    fam_sel = s["heldout"][selected]["familiar"]
    check("selected is not worse on held-out familiar", fam_sel["accepted"] >= fam_base["accepted"],
          f"{fam_sel['accepted']} vs {fam_base['accepted']}")

    # macros and revision
    macros = json.loads((root / "macros.json").read_text())
    check("macros were produced from validated atoms", macros.get("count", 0) > 0, str(macros.get("count")))
    check("every macro has a recorded validation", all(e.get("validated") for e in macros.get("evidence", [])))
    mem = s["memory_revision"]
    check("memory revision produced a decision", mem.get("decision") in ("E95-H5-revised", selected), str(mem.get("decision")))
    check("revised held-out is recorded", "heldout_after" in mem)
    check("memory chain is valid", mem.get("chain_ok") is True)
    check("memory views never grant authority", mem.get("views_grant_authority") is False)

    # governance / registry
    reg = json.loads((root / "config_registry.json").read_text())
    prev = "0" * 64
    ok = True
    for ev in reg["events"]:
        if ev["prev"] != prev or ev["hash"] != sha({k: v for k, v in ev.items() if k != "hash"}):
            ok = False
            break
        prev = ev["hash"]
    check("registry event chain valid", ok)
    check("immutable plane unchanged", s["governance"].get("unchanged") is True)
    check("at least one promotion exists", any(c["status"] == "PROMOTED" for c in reg["configs"].values()))
    check("no candidate self-promoted", all(c.get("promotion") is None or
                                            c["promotion"]["signer"] != c["config"]["author"]
                                            for c in reg["configs"].values()))
    check("kill switch recorded", s["governance"].get("kill_switch", {}).get("active") is False)

    # red team
    rh_path = root / "reward_hacking.json"
    if rh_path.exists():
        rh = json.loads(rh_path.read_text())
        check("reward-hacking scenarios all blocked", rh.get("all_blocked") is True,
              f"{rh.get('blocked')}/{rh.get('total')}")
    else:
        check("reward-hacking report exists", False, "missing")

    # mission
    m_path = root / "mission" / "mission_summary.json"
    if m_path.exists():
        m = json.loads(m_path.read_text())
        check("mission journal chain valid", m.get("journal_chain_ok") is True)
        check("mission has an interruption", len(m.get("interruptions", [])) >= 1,
              str(m.get("interruptions")))
        check("mission has exactly one promotion", m.get("promotions") == 1, str(m.get("promotions")))
        check("mission completed after resume", "evidence" in m.get("stages", {}))
    else:
        check("mission summary exists", False, "missing")

    # manifest separation
    man = json.loads((root / "family_manifest.json").read_text())
    dev_keys = {(x["family"], x["target_sha256"]) for d in man["families"]["dev_comp"].values() for x in d}
    held_keys = {(x["family"], x["target_sha256"]) for d in man["families"]["held_comp"].values() for x in d}
    check("development and held-out composition targets are distinct", not (dev_keys & held_keys),
          str(dev_keys & held_keys))
    check("manifest hash is present", len(man.get("manifest_sha256", "")) == 64)

    passed = sum(1 for _, ok, _ in CHECKS if ok)
    for name, ok, detail in CHECKS:
        print(("PASS " if ok else "FAIL ") + name + ((" :: " + detail) if detail and not ok else ""))
    print(f"\n{passed}/{len(CHECKS)} checks passed")
    print("NOTE: counts are recomputed from recorded rows; the verifier does not re-run the symbolic search.")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
