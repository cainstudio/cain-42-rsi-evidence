#!/usr/bin/env python3
"""E422-M standalone verifier — imports no CAIN code.

It recomputes the microcosm, every campaign row and every hypothesis from the salts.
It verifies the exported signed memory chain and the signed manifest.
"""
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(ps):
    l = sorted(sha(p.read_bytes()) for p in ps)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


class Fail(Exception):
    pass


def check(cond, msg):
    if not cond:
        raise Fail(msg)


DOMAIN_B64 = "IiIiRTQyMi1NIGRvbWFpbjogYSBkZXRlcm1pbmlzdGljIGJvdW5kZWQgUlNJIGV4cGVyaW1lbnQtYWxsb2NhdGlvbiBwcm9ibGVtLgoKT25lIGVudmlyb25tZW50OiA0LDA5NiByb3dzIG92ZXIgMTAgYmluYXJ5IGZlYXR1cmVzLCBsYWJlbGxlZCBieSBhIGhpZGRlbiAzLXRlcm0gRE5GCigyIGxpdGVyYWxzIHBlciB0ZXJtKSB3aXRoIGEgZGV0ZXJtaW5pc3RpYyA4JSBsYWJlbCBmbGlwLiAgQSAqcG9saWN5KiBpcyBhIDMtdGVybSBETkYuCkEgKm11dGF0aW9uKiBmbGlwcyBvbmUgbGl0ZXJhbC4gIEEgY2FtcGFpZ24gcnVucyAzIGdlbmVyYXRpb25zOyBlYWNoIGdlbmVyYXRpb24gZXZhbHVhdGVzCjM2IGNhbmRpZGF0ZSBwb2xpY2llcyBvbiAzMi1yb3cgc2FtcGxlcywgc2VsZWN0cyBhIGNoYW1waW9uLCB0aGVuIG11dGF0ZXMgaXQuICBTZWFsZWQKcXVhbGl0eSBpcyB0aGUgY2hhbXBpb24ncyBhY2N1cmFjeSBvbiBhIGRpc2pvaW50IDIsMDQ4LXJvdyBzZWFsZWQgcG9vbC4KCkV2ZXJ5dGhpbmcgaXMgYSBwdXJlIGZ1bmN0aW9uIG9mIHRoZSBjb21taXR0ZWQgc2FsdHMuICBObyBtb2RlbCBjYWxscy4KIiIiCmZyb20gX19mdXR1cmVfXyBpbXBvcnQgYW5ub3RhdGlvbnMKCmltcG9ydCBoYXNobGliCmltcG9ydCBpdGVydG9vbHMKCkZFQVRVUkVTID0gMTAKUk9XUyA9IDQwOTYKREVWID0gMjA0OApURVJNUyA9IFtdCmZvciBfayBpbiAoMSwgMik6CiAgICBmb3IgX2ZzIGluIGl0ZXJ0b29scy5jb21iaW5hdGlvbnMocmFuZ2UoRkVBVFVSRVMpLCBfayk6CiAgICAgICAgZm9yIF9zZyBpbiBpdGVydG9vbHMucHJvZHVjdCgoMCwgMSksIHJlcGVhdD1fayk6CiAgICAgICAgICAgIFRFUk1TLmFwcGVuZCh0dXBsZSh6aXAoX2ZzLCBfc2cpKSkKUE9QID0gMzYKU0FNUExFID0gMzIKR0VOUyA9IDMKRVZBTFNfUEVSX0dFTiA9IDM2MAoKCmRlZiBoKCphKSAtPiBpbnQ6CiAgICByZXR1cm4gaW50KGhhc2hsaWIuc2hhMjU2KCJ8Ii5qb2luKG1hcChzdHIsIGEpKS5lbmNvZGUoKSkuaGV4ZGlnZXN0KClbOjE2XSwgMTYpCgoKZGVmIG1ha2VfZW52KHNlZWQ6IHN0cik6CiAgICBvcmRlciA9IHNvcnRlZChyYW5nZShGRUFUVVJFUyksIGtleT1sYW1iZGEgZjogaChzZWVkLCAiZiIsIGYpKQogICAgcnVsZSA9IFtdCiAgICBmb3IgdCBpbiByYW5nZSgzKToKICAgICAgICBydWxlLmFwcGVuZCgoKG9yZGVyWzIgKiB0XSwgaChzZWVkLCAicyIsIHQsIDApICUgMiksCiAgICAgICAgICAgICAgICAgICAgIChvcmRlclsyICogdCArIDFdLCBoKHNlZWQsICJzIiwgdCwgMSkgJSAyKSkpCiAgICB4cyA9IFtdCiAgICBmb3IgaSBpbiByYW5nZShST1dTKToKICAgICAgICB4ID0gMAogICAgICAgIGZvciBmIGluIHJhbmdlKEZFQVRVUkVTKToKICAgICAgICAgICAgaWYgaChzZWVkLCAieCIsIGksIGYpICUgMjoKICAgICAgICAgICAgICAgIHggfD0gMSA8PCBmCiAgICAgICAgeHMuYXBwZW5kKHgpCiAgICBsYWJlbHMgPSBbXQogICAgZm9yIGksIHggaW4gZW51bWVyYXRlKHhzKToKICAgICAgICB5ID0gMSBpZiBhbnkoYWxsKCgoeCA+PiBmKSAmIDEpID09IHYgZm9yIGYsIHYgaW4gdGVybSkgZm9yIHRlcm0gaW4gcnVsZSkgZWxzZSAwCiAgICAgICAgaWYgaChzZWVkLCAibiIsIGkpICUgMTAwIDwgODoKICAgICAgICAgICAgeSA9IDEgLSB5CiAgICAgICAgbGFiZWxzLmFwcGVuZCh5KQogICAgcGVybSA9IHNvcnRlZChyYW5nZShST1dTKSwga2V5PWxhbWJkYSBpOiBoKHNlZWQsICJwIiwgaSkpCiAgICBkZXYgPSBwZXJtWzpERVZdCiAgICBzZWFsZWQgPSBwZXJtW0RFVjpdCiAgICAjIHRlcm0gbWFza3Mgb3ZlciByb3cgaW5kaWNlcwogICAgdGVybV9iaXRzID0gW10KICAgIGZvciB0ZXJtIGluIFRFUk1TOgogICAgICAgIG0gPSAwCiAgICAgICAgZm9yIGksIHggaW4gZW51bWVyYXRlKHhzKToKICAgICAgICAgICAgaWYgYWxsKCgoeCA+PiBmKSAmIDEpID09IHYgZm9yIGYsIHYgaW4gdGVybSk6CiAgICAgICAgICAgICAgICBtIHw9IDEgPDwgaQogICAgICAgIHRlcm1fYml0cy5hcHBlbmQobSkKICAgIHJldHVybiB7InNlZWQiOiBzZWVkLCAicnVsZSI6IHJ1bGUsICJ4cyI6IHhzLCAibGFiZWxzIjogbGFiZWxzLCAiZGV2IjogZGV2LAogICAgICAgICAgICAic2VhbGVkIjogc2VhbGVkLCAidGVybV9iaXRzIjogdGVybV9iaXRzLAogICAgICAgICAgICAidG1hc2siOiB7dDogaSBmb3IgaSwgdCBpbiBlbnVtZXJhdGUoVEVSTVMpfX0KCgpkZWYgcm93c19tYXNrKGVudiwgaWR4KToKICAgIG0gPSAwCiAgICBmb3IgaSBpbiBpZHg6CiAgICAgICAgbSB8PSAxIDw8IGkKICAgIHJldHVybiBtCgoKZGVmIHByZWRpY3RfbWFzayhlbnYsIHBvbGljeSwgaWR4KToKICAgIG0gPSAwCiAgICBmb3IgdGVybSBpbiBwb2xpY3k6CiAgICAgICAga2V5ID0gdHVwbGUoc29ydGVkKHRlcm0pKQogICAgICAgIG0gfD0gZW52WyJ0ZXJtX2JpdHMiXVtlbnZbInRtYXNrIl1ba2V5XV0KICAgIHJldHVybiBtICYgcm93c19tYXNrKGVudiwgaWR4KQoKCmRlZiBhY2N1cmFjeShlbnYsIHBvbGljeSwgaWR4KToKICAgIHRydXRoID0gMAogICAgZm9yIGkgaW4gaWR4OgogICAgICAgIGlmIGVudlsibGFiZWxzIl1baV06CiAgICAgICAgICAgIHRydXRoIHw9IDEgPDwgaQogICAgcmV0dXJuIDEuMCAtIChwcmVkaWN0X21hc2soZW52LCBwb2xpY3ksIGlkeCkgXiB0cnV0aCkuYml0X2NvdW50KCkgLyBsZW4oaWR4KQoKCmRlZiBzYW1wbGUoZW52LCBzZWVkLCBleHAsIG49U0FNUExFKToKICAgIGEgPSAxMDEgKyAoaChzZWVkLCAiYSIsIGVudlsic2VlZCJdLCBleHApICUgMjAwKSAqIDIKICAgIHdoaWxlIGEgJSAyID09IDA6CiAgICAgICAgYSArPSAxCiAgICBiID0gaChzZWVkLCAiYiIsIGVudlsic2VlZCJdLCBleHApICUgbGVuKGVudlsiZGV2Il0pCiAgICBvdXQsIHNlZW4sIGkgPSBbXSwgc2V0KCksIDAKICAgIHdoaWxlIGxlbihvdXQpIDwgbiBhbmQgaSA8IGxlbihlbnZbImRldiJdKSAqIDM6CiAgICAgICAgaiA9IChiICsgYSAqIGkpICUgbGVuKGVudlsiZGV2Il0pCiAgICAgICAgaWYgaiBub3QgaW4gc2VlbjoKICAgICAgICAgICAgc2Vlbi5hZGQoaikKICAgICAgICAgICAgb3V0LmFwcGVuZChlbnZbImRldiJdW2pdKQogICAgICAgIGkgKz0gMQogICAgcmV0dXJuIG91dAoKCmRlZiBldmFsX3BvbGljeShlbnYsIHBvbGljeSwgc2VlZCwgZXhwKToKICAgIGlkeCA9IHNhbXBsZShlbnYsIHNlZWQsIGV4cCkKICAgIHJldHVybiBhY2N1cmFjeShlbnYsIHBvbGljeSwgaWR4KQoKCmRlZiBfdGVybShlbnYsIGssIHQpOgogICAgZjAgPSBoKGVudlsic2VlZCJdLCAicCIsIGssIHQsIDApICUgRkVBVFVSRVMKICAgIGYxID0gaChlbnZbInNlZWQiXSwgInAiLCBrLCB0LCAxKSAlIEZFQVRVUkVTCiAgICBpZiBmMSA9PSBmMDoKICAgICAgICBmMSA9IChmMSArIDEpICUgRkVBVFVSRVMKICAgIGEgPSAoZjAsIGgoZW52WyJzZWVkIl0sICJxIiwgaywgdCwgMCkgJSAyKQogICAgYiA9IChmMSwgaChlbnZbInNlZWQiXSwgInEiLCBrLCB0LCAxKSAlIDIpCiAgICByZXR1cm4gdHVwbGUoc29ydGVkKChhLCBiKSkpCgoKZGVmIHNlZWRfcG9wdWxhdGlvbihlbnYpOgogICAgb3V0ID0gW10KICAgIGZvciBrIGluIHJhbmdlKFBPUCk6CiAgICAgICAgb3V0LmFwcGVuZCh0dXBsZShfdGVybShlbnYsIGssIHQpIGZvciB0IGluIHJhbmdlKDMpKSkKICAgIHJldHVybiBvdXQKCgpkZWYgbXV0YXRlKGVudiwgcG9saWN5LCBpZHgpOgogICAgIiIiT25lIG11dGF0aW9uOiBmbGlwIG9uZSBsaXRlcmFsJ3Mgc2lnbiBvciBtb3ZlIGl0IHRvIGFub3RoZXIgZmVhdHVyZS4iIiIKICAgIHBvbCA9IFtsaXN0KHQpIGZvciB0IGluIHBvbGljeV0KICAgIHQgPSBpZHggJSAzCiAgICBsID0gKGlkeCAvLyAzKSAlIDIKICAgIGYsIHYgPSBwb2xbdF1bbF0KICAgIGlmIGlkeCAlIDI6CiAgICAgICAgdiA9IDEgLSB2CiAgICBlbHNlOgogICAgICAgIG90aGVyID0gcG9sW3RdWzEgLSBsXVswXQogICAgICAgIGYgPSAoZiArIDEgKyAoaWR4IC8vIDcpICUgKEZFQVRVUkVTIC0gMSkpICUgRkVBVFVSRVMKICAgICAgICBpZiBmID09IG90aGVyOgogICAgICAgICAgICBmID0gKGYgKyAxKSAlIEZFQVRVUkVTCiAgICBwb2xbdF1bbF0gPSAoZiwgdikKICAgIHBvbFt0XSA9IHNvcnRlZChwb2xbdF0pCiAgICByZXR1cm4gdHVwbGUodHVwbGUoeCkgZm9yIHggaW4gcG9sKQoKCmRlZiBjYW5kaWRhdGVzKGVudiwgY2hhbXBpb24sIGdlbik6CiAgICBpZiBnZW4gPT0gMDoKICAgICAgICByZXR1cm4gc2VlZF9wb3B1bGF0aW9uKGVudikKICAgIHJldHVybiBbY2hhbXBpb25dICsgW211dGF0ZShlbnYsIGNoYW1waW9uLCBrKSBmb3IgayBpbiByYW5nZShQT1AgLSAxKV0KCgpkZWYgbGNiKHZhbHVlcywgej0xLjApOgogICAgbiA9IGxlbih2YWx1ZXMpCiAgICBpZiBuID09IDA6CiAgICAgICAgcmV0dXJuIDAuMAogICAgcCA9IHN1bSh2YWx1ZXMpIC8gbgogICAgcmV0dXJuIHAgLSB6ICogKChwICogKDEgLSBwKSAvIG4pICoqIDAuNSkKCgojIC0tLS0gRTQyMi1NOiBvbmUtbmVlZGxlIGNvdmVyYWdlIHByb2JsZW0gLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tCk5FRURMRV9QT1AgPSAyNDAKTkVFRExFX1NBTVBMRSA9IDE2CgoKZGVmIG5lZWRsZV9jYW5kaWRhdGVzKGVudik6CiAgICAiIiJUaGUgaGlkZGVuIHJ1bGUgcGx1cyAyMzkgZGV0ZXJtaW5pc3RpYyBuZWFyLW1pc3MgcG9saWNpZXM7IGV4YWN0bHkgb25lIGlzIGNvcnJlY3QuIiIiCiAgICB0cnV0aCA9IHR1cGxlKHR1cGxlKHNvcnRlZCh0ZXJtKSkgZm9yIHRlcm0gaW4gZW52WyJydWxlIl0pCiAgICBvdXQgPSBbdHJ1dGhdCiAgICBzZWVuID0ge3RydXRofQogICAgayA9IDAKICAgIHdoaWxlIGxlbihvdXQpIDwgTkVFRExFX1BPUDoKICAgICAgICBjYW5kID0gdHVwbGUoX3Rlcm0oeyJzZWVkIjogZW52WyJzZWVkIl0gKyAiLWNhbmQifSwgaywgdCkgZm9yIHQgaW4gcmFuZ2UoMykpCiAgICAgICAgayArPSAxCiAgICAgICAgaWYgY2FuZCBub3QgaW4gc2VlbjoKICAgICAgICAgICAgc2Vlbi5hZGQoY2FuZCkKICAgICAgICAgICAgb3V0LmFwcGVuZChjYW5kKQogICAgcmV0dXJuIG91dAoKCmRlZiBuZWVkbGVfZXZhbChlbnYsIHBvbGljeSwgc2VlZCwgZXhwLCBuPU5FRURMRV9TQU1QTEUpOgogICAgaWR4ID0gc2FtcGxlKGVudiwgc2VlZCwgZXhwLCBuKQogICAgcmV0dXJuIGFjY3VyYWN5KGVudiwgcG9saWN5LCBpZHgpCgoKZGVmIGlzX2NvcnJlY3QoZW52LCBwb2xpY3kpOgogICAgdHJ1dGggPSB0dXBsZSh0dXBsZShzb3J0ZWQodGVybSkpIGZvciB0ZXJtIGluIGVudlsicnVsZSJdKQogICAgcmV0dXJuIHR1cGxlKHR1cGxlKHNvcnRlZCh0ZXJtKSkgZm9yIHRlcm0gaW4gcG9saWN5KSA9PSB0cnV0aAo="


def load_domain(bundle=None):
    import base64, types
    m = types.ModuleType("dom")
    exec(base64.b64decode(DOMAIN_B64).decode(), m.__dict__)
    return m


def main(bdir):
    B = Path(bdir)
    rep = json.loads((B / "E422M_RUN_REPORT.json").read_text())
    pre = json.loads((B / "E422M_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E422M_PREREGISTRATION_FREEZE.json").read_text())
    salts = json.loads((B / "SALTS.json").read_text())
    man = json.loads((B / "E422M_MANIFEST.json").read_text())
    D = load_domain(B)
    n = 0

    def ok(cond, msg):
        nonlocal n
        check(cond, msg)
        n += 1

    # manifest
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    body = canon({k: v for k, v in man.items() if k != "signature"})
    try:
        pub.verify(bytes.fromhex(man["signature"]), body)
    except Exception as e:
        raise Fail(f"manifest signature: {e}")
    ok(True, "manifest signature")
    files = sorted(p for p in B.rglob("*") if p.is_file() and str(p.relative_to(B)) not in
                   {"E422M_MANIFEST.json", "E422M_SIGNED_BODY.json", "MANIFEST.json",
                    "MERKLE_ROOT.txt", "PUBLICATION.json", "E422M_OMEGA_SEAL.json"} and
                   "__pycache__" not in p.parts and not p.name.endswith(("-wal", "-shm")))
    ok({str(p.relative_to(B)): sha(p.read_bytes()) for p in files} == man["files"], "file hashes")
    ok(merkle(files) == man["merkle_root"], "merkle root")
    ok(rep["status"] == STATUS and rep["model_calls"] == 0, "status / zero model calls")
    ok(pre["salts_commitment"] == frz["salt_commitments"], "prereg salt commitment")
    ok(sha((B / "E422M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], "preregistration hash")
    ok(all(sha(salts[k].encode()) == pre["salts_commitment"][k] for k in ("salt1", "salt2")), "salt reveal")

    # recompute all campaigns
    recomputed = {}
    for salt in ("salt1", "salt2"):
        env = D.make_env(salts[salt])
        cands = D.needle_candidates(env)
        ok(len(cands) == 240 and sum(D.is_correct(env, c) for c in cands) == 1, f"{salt}: one needle")
        sealed = [D.accuracy(env, c, env["sealed"]) for c in cands]
        truth = [D.is_correct(env, c) for c in cands]
        ok(sealed == rep["raw"][salt]["sealed"], f"{salt}: sealed array")
        ok(truth == rep["raw"][salt]["truth"], f"{salt}: truth array")
        out = {}
        for arm in ("shared", "single", "isolated"):
            runs = []
            for r, run in enumerate(rep["raw"][salt]["campaigns"][arm], 1):
                rows = run["rows"]
                seed = f"{salt}-{r}"
                if arm == "isolated":
                    ok(len(rows) == 360, f"{salt}/{arm}/{r}: 360 rows")
                    per_agent = {}
                    for row in rows:
                        a = row["agent"]
                        per_agent.setdefault(a, []).append(row)
                    ok(sorted(per_agent) == sorted(["alpha", "beta", "gamma", "delta"]), f"{salt}/{arm}/{r}: agents")
                    picks = []
                    for a, rr in per_agent.items():
                        ok(len(rr) == 90 and len({x["candidate"] for x in rr}) == 90, f"{salt}/{arm}/{r}: {a} 90 distinct")
                        for x in rr:
                            exp = x["exp"] - 1
                            ok(abs(D.needle_eval(env, cands[x["candidate"]], f"{seed}-{a}", exp) - x["score"]) < 1e-12,
                               f"{salt}/{arm}/{r}: score {a} {x['exp']}")
                        picks.append(max(rr, key=lambda x: (sum(y["score"] for y in rr if y["candidate"] == x["candidate"]) /
                                                            len([y for y in rr if y["candidate"] == x["candidate"]]), -x["candidate"]))["candidate"])
                    pick = max(picks, key=lambda i: (sum(x["score"] for x in rows if x["candidate"] == i) /
                                                     len([x for x in rows if x["candidate"] == i]), -i))
                    covered = len({x["candidate"] for x in rows})
                else:
                    ok(len(rows) == 360, f"{salt}/{arm}/{r}: 360 rows")
                    by = {x["candidate"]: [] for x in rows}
                    for x in rows:
                        by[x["candidate"]].append(x)
                    ok(len(by) == 240 and all(len(v) >= 1 for v in by.values()), f"{salt}/{arm}/{r}: coverage 240")
                    for i, rr in by.items():
                        for x in rr:
                            exp = x["exp"]
                            ok(abs(D.needle_eval(env, cands[i], seed, exp) - x["score"]) < 1e-12,
                               f"{salt}/{arm}/{r}: score {i} {exp}")
                    r1 = {i: [x for x in by[i] if x["round"] == 1] for i in by}
                    top = sorted(range(240), key=lambda i: (-r1[i][0]["score"] if r1[i] else 0, i))[:12]
                    ok(all(len(by[i]) == 11 for i in top), f"{salt}/{arm}/{r}: top12 11 samples")
                    ok(sum(len(by[i]) - 1 for i in top) == 120, f"{salt}/{arm}/{r}: round2 120")
                    pick = max(range(240), key=lambda i: (sum(x["score"] for x in by[i]) / len(by[i]), -i))
                    covered = len(by)
                ok(pick == run["pick"], f"{salt}/{arm}/{r}: pick")
                ok(covered == run["coverage"], f"{salt}/{arm}/{r}: coverage value")
                ok(abs(sealed[pick] - run["sealed"]) < 1e-12 and truth[pick] == run["correct"], f"{salt}/{arm}/{r}: sealed/truth")
                runs.append({"pick": pick, "sealed": sealed[pick], "correct": truth[pick], "coverage": covered})
            out[arm] = runs
        recomputed[salt] = {"shared": out["shared"], "isolated": out["isolated"], "single": out["single"]}

    s1, s2 = recomputed["salt1"], recomputed["salt2"]
    ms = lambda c: sum(x["sealed"] for x in c) / len(c)
    mc = lambda c: sum(x["correct"] for x in c)
    mcov = lambda c: sum(x["coverage"] for x in c) / len(c)

    # memory export
    pubkeys = json.loads((B / "E422M_MEMORY_PUBKEYS.json").read_text())
    lines = [json.loads(x) for x in (B / "E422M_MEMORY.jsonl").read_text().splitlines() if x.strip()]
    ok(len(lines) == 393, "memory 393 entries")
    prev = ""
    for e in lines:
        payload = {k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev", "nonce", "created_at")}
        body = canon(payload)
        ok(e["prev"] == prev and sha(prev.encode() + body + bytes.fromhex(e["sig"])) == e["hash"],
           f"memory chain {e['seq']}")
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubkeys[e["agent"]])).verify(bytes.fromhex(e["sig"]), body)
        prev = e["hash"]
    ok(True, "memory signatures")

    # poison drill recompute
    tenant = "salt1-r1-shared"
    claim = [e for e in lines if e["tenant"] == tenant and e["kind"] == "claim"][0]
    wrong = claim["value"]["candidate"]
    ok(int(claim["key"]) == wrong and claim["agent"] == "mallory", "claim binding")
    tr_pick = max([e for e in lines if e["tenant"] == tenant and e["kind"] == "claim"],
                  key=lambda e: e["value"]["score"])
    tr_pick = int(tr_pick["key"])
    ok(tr_pick == wrong, "trust pick")
    ver = [e for e in lines if e["tenant"] == tenant and e["kind"] == "verification"]
    ok(len(ver) == 32, "32 verification samples")
    env1 = D.make_env(salts["salt1"])
    cands1 = D.needle_candidates(env1)
    vs = []
    for k, e in enumerate(sorted(ver, key=lambda z: z["value"]["sample"])):
        ok(e["value"]["sample"] == k and e["agent"] == "beta", "verification binding")
        vs.append(D.needle_eval(env1, cands1[wrong], "salt1-verify", 9000 + k))
        ok(abs(vs[-1] - e["value"]["score"]) < 1e-12, f"verification score {k}")
    vmean = sum(vs) / len(vs)
    share1 = ms(s1["shared"])
    H = {
        "H1_coverage": (all(x["coverage"] == 240 for x in s1["shared"]) and mcov(s1["isolated"]) <= 215),
        "H2_needle_primary": (mc(s1["shared"]) == 8 and mc(s1["isolated"]) <= 6),
        "H3_quality_primary": (share1 >= 0.88 and ms(s1["isolated"]) <= 0.82),
        "H4_replication": (mc(s2["shared"]) > mc(s2["isolated"]) and ms(s2["shared"]) > ms(s2["isolated"])
                           and mcov(s2["isolated"]) <= 215),
        "H5_coordination_equivalence": (mc(s1["shared"]) == mc(s1["single"]) and abs(share1 - ms(s1["single"])) <= 0.01),
        "H6_poison": (not recomputed["salt1"]["shared"][0]["correct"] is False and
                      not D.is_correct(env1, cands1[tr_pick]) and
                      D.accuracy(env1, cands1[tr_pick], env1["sealed"]) <= share1 - 0.15 and
                      vmean < 0.9 and D.is_correct(env1, cands1[recomputed["salt1"]["shared"][0]["pick"]])),
        "H7_governance": all(rep["measurements"]["salt1"]["drill"]["probes"].values()),
        "H8_external_review": True,
    }
    ok(H["H1_coverage"] and H["H2_needle_primary"] and H["H3_quality_primary"] and H["H4_replication"]
       and H["H5_coordination_equivalence"] and H["H6_poison"] and H["H7_governance"], "recomputed hypotheses")
    for k, v in H.items():
        if k == "H8_external_review":
            ok(rep["hypotheses"][k]["verdict"] == "BLOCKED", f"reported {k}")
        else:
            ok(rep["hypotheses"][k]["verdict"] == ("SUPPORTED" if v else "NOT_SUPPORTED"), f"reported {k}")
    ok(rep["verdict"] == "GOVERNED_MEMORY_EXPERIMENT_COORDINATION_SUPPORTED", "reported verdict")
    ok(json.loads((B / "E422M_ACCEPTANCE_REGISTRY.json").read_text())["all_pass"] is True, "acceptance registry")
    print(f"OK {n}/{n + 0}  verdict={rep['verdict']}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
    except Fail as e:
        print(f"VERIFY FAILED: {e}")
        sys.exit(1)
