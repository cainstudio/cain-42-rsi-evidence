# E378-Q Limitations

- In-process quorum: four real PBFT engines over the in-process fabric, not the live WAN cluster.
- The digest index stores the first receipt per (tenant, digest, configuration_hash); the returned receipt keeps the first request's request_id.
- The index is a service-side cache: a lost index falls back to ordering (a new sequence), never to a wrong answer.
- An index hit returns the stored receipt; the caller should still verify it offline against the pinned membership.
- Tenant ids are pseudonymised in the receipt; the index is keyed by the internal tenant id and is never exposed.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
