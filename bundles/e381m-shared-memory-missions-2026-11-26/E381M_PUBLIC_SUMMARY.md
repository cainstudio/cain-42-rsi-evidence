# E381-M — One Governed Shared Memory Across Missions

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `GOVERNED_SHARED_MEMORY_MISSIONS_SUPPORTED`.**

Three agents work two missions in one trust domain (M1: atlas, borealis; M2: borealis, cetus). Every
agent sees every other agent's actions, records and results across **both** missions, with verified
writes, visible uncertainty, tenant isolation and no authority from memory.

| measure | value |
|---|---|
| records | **16** (2 missions x 2 agents x 4 kinds) |
| every domain agent reads | **16/16** (8/8 per mission) |
| cross-mission handoff | cetus (M2 only) sees atlas's **4** M1 records |
| tenant isolation | outsider sees **0**; its cross-tenant write refused |
| authority from memory | **3/3** probes refused; every hit `grants_authority:false` |
| forgery / replay / tamper | **BAD_SIGNATURE** / **NONCE_REPLAY** / **detected** |
| contradiction | both values shown, **unresolved** |
| model calls | **0** |
