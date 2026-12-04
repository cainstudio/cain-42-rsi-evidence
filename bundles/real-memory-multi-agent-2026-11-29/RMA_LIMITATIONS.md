# RMA limits

- **Real third-party source, not customer data.** scikit-learn's installed package on one host.
- **Facts are syntactic.** Top-level definitions and `Name` loads from Python's AST. Aliased imports,
  `getattr`, dynamic globals and re-exports are not captured; a symbol used only through an attribute
  is not a "use" here.
- **48 of 309 available queries**, chosen deterministically (first per symbol in sorted order).
- **ISOLATED is generous:** each query is scored for the agent owning the use shard *and* the agent
  owning the definition shard, and passes if either answers — and neither can, because each query
  spans two shards by construction.
- **ALL_CONTENT is the honest parity control**, not a competitor: one agent reading all 240 files.
- **Shards are unbalanced** by path hash (48–77 files).
- **Boundary is in-process on loopback**, not the deployed MCPGate cluster.
- **No third-party audit and no external reviewer.**
