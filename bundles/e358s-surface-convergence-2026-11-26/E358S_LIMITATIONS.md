# E358-S — Limitations

- HTTP surface check, not a re-execution of the sealed bundles
- a concurrent publish can change a surface between samples
- the HF Space root 302-redirects to /index.html; the check follows redirects
- three samples 10 s apart catch a stale surface, not a multi-hour outage
- 0 model calls; $0 API; one host; external reviewer NOT OBTAINED; no third-party audit
