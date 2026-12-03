# RSI-ASCENT — third-rung plateau and the fifth rung

Verdict: `RSI_FIFTH_RUNG_SUPPORTED` (7/7)

Frozen 0.5000; M0 0.6105; 2x meta-step 0.6105 (plateau); M1 0.6361; fresh-task gain over M0 +0.0272.

M0 reselects a policy from a small noisy development sample each campaign; 2x samples adds zero. M1 carries prior campaigns' evidence in one governed memory and selects by a shrunk posterior. Shuffled history removes the gain, and 2x current samples does not reproduce it. Replicated on two salts.
