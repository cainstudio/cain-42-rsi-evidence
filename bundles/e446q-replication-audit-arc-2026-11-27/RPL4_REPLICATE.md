# How to replicate RPL-4

The four bundles ship their own standalone auditors. Download each bundle and run:

```bash
for row in \
  "e437r-lineage-retraction-2026-11-27 verify_e437r_offline.py" \
  "e439r-late-poison-2026-11-27 verify_e439r_offline.py" \
  "e441r-semantic-audit-2026-11-27 verify_e441r_offline.py" \
  "e444r-batch-audit-2026-11-27 verify_e444r_offline.py"; do
  set -- $row; name=$1; ver=$2
  curl -fsSL "https://clawx.click/evidence/$name/$ver" -o "/tmp/$ver"
  curl -fsSL "https://clawx.click/evidence/$name/MERKLE_ROOT.txt" -o "/tmp/$name.root"
  echo "$name $(cat /tmp/$name.root)"
  python3 -I "/tmp/$ver" "/tmp"   # use the full bundle directory for every file
done
```

The auditors import no CAIN code. This is record-level verification: it proves the published
record re-verifies, not that the constructed claims generalise.
