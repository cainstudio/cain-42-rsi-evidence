# CIC-1 limitations (do not override)

- Constructed boolean families (six features, 2% label noise); four fixed mechanisms; two salts on one host.
- **H2 failed on one salt**: the development gate refused `F0_LINEAR` (dev gain 0.0417, below the
  preregistered 0.05 bar) even though the sealed GEN1 arm scores 1.0000 there. The descendant then used its default, exactly as designed
  (fail closed). Penalising that as "lost inheritance" is the preregistered rule; the conditional fact
  (every *admitted* family is reproduced exactly) is reported as exploratory, not as a pass.
- The admission gate uses a point estimate on a dev sample; a 5-point bar on 240 rows can refuse a
  capability that is far better on sealed data. This is the measured lesson and the next experiment.
- Composition is sequential-residual (A, then B on `y XOR A`) over a **declared** feature split. The split
  is given to the compiler; discovering the split is not solved here.
- The transfer family (F3) shares the generator with development; it is an unseen *family*, not an
  external benchmark.
- Restart is a fresh interpreter over one SQLite file on the same host, not a reboot.
- Engine withheld; the auditor recomputes every mean, hypothesis and the registry chain from the exported
  rows, it does not re-execute the mechanisms.
- External review **NOT OBTAINED**. 0 model calls, $0. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**