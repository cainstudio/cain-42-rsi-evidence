# Precision 0 → 1.0 on real files

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

On 40 real signing keys and 240 real scikit-learn source files, the naive `sk-` rule had
**precision 0.0 and recall 0.0** (0/40 keys, 1/240 source files).
The repaired rule — PEM private-key header, AWS key id, or keyword assignment with Shannon entropy
≥ 3.5 — had **precision 1.0 and recall 1.0** (40/40 keys, 0/240 source).
The boundary refused `/etc/shadow`, **a real SSH private key**, an unlisted tool, and a replay.
