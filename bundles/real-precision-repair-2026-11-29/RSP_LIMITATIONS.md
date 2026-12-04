# RSP limits

- **Our keys, not a third party's.** The positives are a frozen private copy of this host's 40 signing
  keys, taken before the run so key rotation cannot change the measurement. They are never published.
- **Labels by role, not by content.** A file is a positive because it is a signing key by role; the
  detector finds it by header. The label is a human decision, documented here.
- **Negatives are 240 of scikit-learn's 677 Python files**; other real corpora are not tested.
- **v2 has no precision**: it produced no hits at all, so precision is undefined (0/0), not perfect.
- **A hit is not proof of a live credential**; values are never read out or stored.
- **The frozen specimen is private.** A reviewer on another host cannot re-run the positive half
  without equivalent key material; the negative half is public source.
- **In-process loopback boundary**, not the deployed MCPGate cluster.
- **No third-party audit and no external reviewer.**
