# Reproduce E162 statistics

`python3 -I verify_e162_offline.py .` recomputes every paired statistic in transfer_experiment_results.json from raw_scores_public.json, checks the preregistration and selection freezes, the salt commitments, every file hash, the Merkle root and the Ed25519 signature, and that the hypothesis verdicts and the final report agree. The research implementation stays in the IP vault; an outside party can re-derive all statistics but cannot rerun the vaulted G2_e159 champion. EXTERNAL_REPRODUCTION: NOT COMPLETED.
