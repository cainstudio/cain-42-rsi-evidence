# QRG Limitations

- Constructed selection microcosm: a run is a 40-trial Bernoulli sample, not a model call; the study measures quorum admission, not the research procedures.
- The registry nodes are real SQLite files on one host; the drill exercises three nodes, not a WAN cluster.
- A partition is modelled as a fixed split of the registry nodes and the attacker's roots; the network and consensus protocol are not simulated.
- SINGLE models a split copy of the one node; a real single node would simply be down on one side.
- PARTITION availability is reported for a colony on the majority and on the minority side separately.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

- The nodes are SQLite files in one process, not a WAN cluster; a real quorum protocol (Raft/PBFT) is not implemented.
- The partition is a fixed node/root split; network partitions that heal are not modelled.
- The majority side still captures in a few percent of worlds: a quorum makes split-brain impossible, not the majority side safe.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
