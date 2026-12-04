# CCM limitations

- Constructed permutation microcosm: 96 candidate behaviours (40 useful), 24 sealed four-step tasks.
- Four real OS processes on one host sharing one SQLite WAL file; not a multi-host service.
- SQLite runs WAL + `synchronous=NORMAL`. Process crashes keep committed data; an OS crash or power loss may lose the last commits. Durability under power loss is **not** claimed.
- The kill is a SIGKILL of one worker after the colony has started; a host failure is not modelled.
- The claim is a row in a SQLite table; it is not a distributed lease (see QRG/GBD for quorum admission).
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
