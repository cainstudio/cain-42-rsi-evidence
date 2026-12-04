# Limitations — IOCP-3

- one constructed benchmark family (CLADDER combo_a dev rows) and one held-out family (unseen_b)
- the campaign is operator-declared (7 operator sets, 3 rounds); it is a governed loop, not a new search algorithm
- the overhead number includes solver time; the control plane's own share is not isolated
- single host, loopback boundary, one salt; no external reviewer
- the kill drill is one SIGKILL, not a soak
