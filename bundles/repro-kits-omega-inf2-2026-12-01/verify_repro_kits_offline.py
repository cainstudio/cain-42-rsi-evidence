#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
b = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
m = json.loads((b / "MANIFEST.json").read_text())
idx = json.loads((b / "INDEX.json").read_text())
ok = total = 0
def chk(n, c):
    global ok, total
    total += 1; ok += int(bool(c))
    print(f"[{'PASS' if c else 'FAIL'}] {n}")
chk("index_nonempty", len(idx.get("kits", [])) >= 18)
chk("external_repro_honest_zero", idx.get("independent_external_reproductions") == 0)
all_h = all((b / fn).exists() and hashlib.sha256((b / fn).read_bytes()).hexdigest() == h for fn, h in m["files"].items())
chk("all_kit_hashes_match", all_h)
leaves = sorted(hashlib.sha256((b / fn).read_bytes()).hexdigest() for fn in sorted(m["files"].keys()))
while len(leaves) > 1:
    if len(leaves) % 2: leaves.append(leaves[-1])
    leaves = [hashlib.sha256((leaves[i] + leaves[i + 1]).encode()).hexdigest() for i in range(0, len(leaves), 2)]
chk("merkle_root_match", leaves[0] == (b / "MERKLE_ROOT.txt").read_text().strip())
print(f"{ok}/{total} checks passed")
raise SystemExit(0 if ok == total else 1)
