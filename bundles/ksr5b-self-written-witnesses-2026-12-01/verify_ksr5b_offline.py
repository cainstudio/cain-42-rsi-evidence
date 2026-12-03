#!/usr/bin/env python3
"""Standalone verifier for KSR-5B (no CAIN imports). Re-executes every stored candidate fix against the
shipped visible + hidden tests (bubblewrap sandbox if available), then recomputes every pass rate,
hypothesis and the verdict. Usage: python3 -I verify_ksr5b_offline.py [bundle_dir]"""
import hashlib, json, math, shutil, subprocess, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def h(b): return hashlib.sha256(b).hexdigest()
def merkle(hs):
    L = sorted(hs)
    while len(L) > 1:
        if len(L) % 2: L.append(L[-1])
        L = [h((L[i] + L[i+1]).encode()) for i in range(0, len(L), 2)]
    return L[0] if L else h(b"")
BW = ["bwrap", "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64", "--symlink", "usr/bin", "/bin",
      "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--unshare-all", "--die-with-parent", "--chdir", "/tmp"]
PROG = ("import sys\nns={'__name__':'ksr_target'}\nsrc=sys.stdin.read().split('\\n#<<SPLIT>>\\n',1)\n"
        "try:\n exec(compile(src[0],'<c>','exec'),ns)\n exec(compile(src[1],'<t>','exec'),ns)\n print('__PASS__')\n"
        "except BaseException as e:\n print('__FAIL__')\n")
def run(mod, test):
    cmd = (BW + ["/usr/bin/python3"] if shutil.which("bwrap") else [sys.executable]) + ["-I", "-c", PROG]
    try:
        r = subprocess.run(cmd, input=mod + "\n#<<SPLIT>>\n" + test, capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        return False
    return r.stdout.strip().endswith("__PASS__")

def paired(a, b):
    d = [x - y for x, y in zip(a, b)]; n = len(d); m = sum(d) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1)); se = sd / math.sqrt(n)
    p = (0.0 if m > 0 else 1.0) if se == 0 else 0.5 * math.erfc((m / se) / math.sqrt(2))
    return m, p, [m - 1.96 * se, m + 1.96 * se]

def main():
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    res = []
    def ck(n, ok): res.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n)
    if not shutil.which("bwrap"): print("WARN bwrap not found: candidates run in a plain subprocess (they are model-written code)")
    m = json.loads((d / "MANIFEST.json").read_text()); sig = bytes.fromhex(m.pop("signature_hex"))
    try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(m["public_key_hex"])).verify(sig, canon(m)); ok = True
    except Exception: ok = False
    ck("manifest signature", ok)
    present = {p.name for p in d.iterdir() if p.is_file()} - {"MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json"}
    ck("file set", present == set(m["files"]))
    ck("file hashes", all((d / f).exists() and h((d / f).read_bytes()) == v for f, v in m["files"].items()))
    ck("merkle root", merkle(list(m["files"].values())) == m["merkle_root"] == (d / "MERKLE_ROOT.txt").read_text().strip())
    pre = json.loads((d / "PREREGISTRATION.json").read_text()); ph = pre.pop("prereg_sha256")
    ck("prereg hash", h(json.dumps(pre, sort_keys=True).encode()) == ph)
    salts = json.loads((d / "SALTS_REVEALED.json").read_text())["salts"]
    ck("salt commitment", h(json.dumps(salts).encode()) == pre["salt_commitment"])
    rows = json.loads((d / "KSR5B_ROWS.json").read_text()); rep = json.loads((d / "KSR5B_RESULT.json").read_text())
    ck("rows hash bound", h((d / "KSR5B_ROWS.json").read_bytes()) == rep["rows_sha256"])
    T = json.loads((d / "TASKS.json").read_text()); C = json.loads((d / "CANDIDATES.json").read_text())
    keymap = {"G0": "code0", "BLIND2": "blind2", "SELF": "self", "LIB": "lib"}
    regrade_ok = True; sha_ok = True
    for r in rows:
        k = f"{r['salt'][:8]}_{r['task_id']}"; t = T[k]; c = C[k]
        for arm, ck_ in keymap.items():
            sha_ok &= h(c[ck_].encode()) == r["sha"][{"code0": "code0", "blind2": "blind2", "self": "self", "lib": "lib"}[ck_]]
            g = int(run(c[ck_], t["visible_test"]) and run(c[ck_], t["hidden_test"]))
            regrade_ok &= g == r[arm]
    ck("candidate hashes match rows", sha_ok)
    ck(f"re-executed {len(rows)*4} candidate gradings match rows", regrade_ok)
    col = lambda k: [r[k] for r in rows]
    ck("pass rates", all(round(sum(col(k)) / len(rows), 4) == rep["pass_rate"][k] for k in keymap))
    H = rep["hypotheses"]; ps = {}
    for name, (a, b) in (("H1_SELF_gt_BLIND2", ("SELF", "BLIND2")), ("H2_SELF_gt_G0", ("SELF", "G0"))):
        mm, p, ci = paired(col(a), col(b)); ps[name] = (mm, p)
        ck(f"{name} mean/CI", round(mm, 4) == H[name]["mean_diff"] and [round(x, 4) for x in ci] == H[name]["ci95"])
    order = sorted(ps, key=lambda k: ps[k][1]); sup = {}
    for i, k in enumerate(order):
        ph_ = min(1.0, max(ps[order[j]][1] * (len(order) - j) for j in range(i + 1)))
        sup[k] = ph_ < 0.05 and ps[k][0] >= pre.get("sesoi", 0.15) if "sesoi" in pre else ph_ < 0.05 and ps[k][0] >= 0.15
        ck(f"{k} holm + supported", abs(ph_ - H[k]["p_holm"]) < 1e-9 and sup[k] == H[k]["supported"])
    v = "SELF_WRITTEN_WITNESSES_SUPPORTED" if all(sup.values()) else "PARTIAL" if any(sup.values()) else "NOT_SUPPORTED"
    ck("verdict recomputed", v == rep["verdict"])
    L = json.loads((d / "API_LEDGER.json").read_text())
    ck("spend within approved cap", L["spent_usd"] <= pre["hard_cap_usd"] and abs(L["spent_usd"] - rep["api_usd_this_run"]) < 1e-6)
    ex = json.loads((d / "EXPLORATORY_PARSED_SUBSET.json").read_text())
    trunc = [k for k, c in C.items() if c["self_witness"].lstrip().startswith("```")]
    ck("exploratory truncation list", sorted(trunc) == sorted(ex["truncated_witness_tasks"]))
    ck("self rescues vs G0 (all tasks)", sum(1 for r in rows if r["SELF"] > r["G0"]) == ex["self_rescues_vs_g0_all"])
    n = sum(res); print(f"{n}/{len(res)} checks passed"); return 0 if n == len(res) else 1

if __name__ == "__main__":
    sys.exit(main())
