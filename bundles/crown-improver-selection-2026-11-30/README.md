# CROWN: does a better way of choosing improvers keep producing better improvers?

Three preregistered, sealed studies on one constructed domain (deceptive trap functions, GA-genome improvers),
2 committed salts x 6 lineages x 6 generations each, sealed held-out tasks scored only by the lab.

| Study | Question | Primary result | Compounding |
|---|---|---|---|
| CROWN-1 | Clade (descendant) selection vs own-score selection, 72 dev runs/gen | -0.048 [-0.075, -0.022] NOT_SUPPORTED | none |
| CROWN-1b | same at 3x budget (216 dev runs/gen) | -0.053 [-0.104, -0.002] NOT_SUPPORTED | none |
| CROWN-2 | Claude Opus 5.5 proposer vs random mutation, 72 dev runs/gen | +0.115 [+0.085, +0.144] SUPPORTED | advantage SHRINKS: slope -0.049 [-0.062, -0.036] |

CROWN-2 cost $1.68 over 72 API calls (plus one $0.015 smoke call). Claude saw only dev scores; it never saw sealed tasks.
Its system prompt described the objective (prior knowledge random mutation does not have).
The gain is a better first guess, not a proposer that improves with its memory.

Verify: `python3 -I verify_crown_offline.py .` (stdlib only; engine source withheld, its SHA-256 is in each preregistration).
Limits: constructed domain; finite operator-declared genome space; one host; same team wrote study and verifier; no external reproduction.
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
