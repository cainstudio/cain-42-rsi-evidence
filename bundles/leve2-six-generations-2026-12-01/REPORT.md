# LEV-E2 — six generations

Verdict: `NOT_SUPPORTED`; hypotheses 11/12.

Human order curve — salt 1: [0.9306, 1.0833, 2.4444, 2.4444, 2.4444, 2.2639, 2.6111]; salt 2: [0.9167, 1.0972, 2.25, 2.25, 2.25, 2.2361, 2.4306].

Experience-guided curve — salt 1: [0.9306, 2.4167, 2.6667, 2.6806, 2.6806, 2.6806, 2.6806]; salt 2: [0.9167, 2.1944, 2.4167, 2.4306, 2.4306, 2.4306, 2.4306].

Random-order curve — salt 1: [0.9306, 1.0833, 0.9444, 1.0972, 0.8333, 1.0556, 2.6111]; salt 2: [0.9167, 1.2917, 1.4583, 2.5139, 2.4722, 2.4444, 2.4306].

Guided order discovered: ['material', 'abandon', 'tq'] / ['material', 'abandon', 'tq']. Oracle (any order): 2.6944 / 2.5139.

All arms run one campaign per generation at the same 4,800-evaluation cap on the same worlds. The endpoint is the next generation's improvement, not the process's own score. The library is operator-declared: this measures discovering the order, not inventing the mechanisms.
