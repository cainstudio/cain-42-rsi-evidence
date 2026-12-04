# E327 — Limitations

- Live HTTP at generated_at; a concurrent publish can change the surface after it.
- The three sites inject a nav/header, so page identity is the <main> body; snapshots and HF pages are byte-compared.
- Current E3xx claims only; legacy claims are out of scope.
- No independent third-party fetch; no third-party audit; external reviewer NOT OBTAINED; no model calls.
