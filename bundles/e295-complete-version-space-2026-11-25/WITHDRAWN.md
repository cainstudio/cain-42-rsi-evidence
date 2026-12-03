# E295-CVS (complete version space) — WITHDRAWN BEFORE PUBLICATION

**Namespace note:** this withdrawal applies ONLY to the complete-version-space study (`e295-complete-version-space-2026-11-25`). The public `/e295.html` page and claim `C-E295` are a **different, concurrent study** (canonical index v4, status INTEGRATION) and are **not** withdrawn.

**Status: WITHDRAWN. Do not cite as evidence.**

The preregistered candidate filter selected only terms that cover at least one **observed** positive row:

    candidate = {term : term & negatives == 0 and term & positives != 0}

That filter is **unsound for the question E295 asked**. A true 3-term rule can contain a term that covers no
observed positive (because the other two terms already cover every observed positive); that term is exactly the one
the 40-row audit missed. Excluding it guaranteed the wrong claim would be the unique survivor. The 6 false accepts
therefore survived by construction, not because complete version space fails.

A sound enumeration must include terms that cover no observed positive. **E296** does exactly that
(`cain/cain2027/e296/`, "sound enumeration includes terms that cover no observed positive") and reports
**144/144 accepted-correct, 0 false accepts, at 34.10 labels versus 384.00 for a full audit**. E296 is the correct
result on this question; E295 is superseded.

The sealed bundle and OMEGA-000000256 are retained (evidence is never deleted, only superseded), but E295 has **no
page, no claim, no homepage block, and no replication-kit entry**.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
