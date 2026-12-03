# Limitations — IOCP-1

- three capabilities from constructed or benchmark microcosms; not customer workloads
- single host; the service is loopback-only and not mounted on any public host
- the offline reference and the governed path share the same in-process code; parity tests the wrapper, not the algorithm
- the second process is on the same host and the same administrator
- KPI1-KPI5 are read from sealed records written by the same team; no external reviewer
- one run; no repeated-run variance is claimed
- KPI values are read from sealed bundles written by the same team; the auditor recomputes the arithmetic from the embedded inputs, it does not re-run those studies.
- The dispatch service is loopback-only; no public mount was attempted, so 'integrated' here means wired into the production interceptor and issuer, not deployed.
- The refusal drills and the restart drill run on one host inside one run.
- D1: the preregistration was written after the first successful run (see PREREGISTRATION.json).
