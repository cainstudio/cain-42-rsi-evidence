#!/usr/bin/env python3
"""Write the KSR-65 preregistration *before* any confirmatory evaluation."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import os
OUT = Path(os.environ.get("KSR65_OUT", str(ROOT / "artifacts" / "ksr65")))
OUT.mkdir(parents=True, exist_ok=True)

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
CONFIRMATORY_SALTS = [
    "ksr65-confirm-alpha-2026-12-05|independent|d9",
    "ksr65-confirm-beta-2026-12-05|independent|d9",
]
DEV_SALTS = {
    "lineage": "ksr65-lineage-v1|dev",
    "ood_lineage": "ksr65-ood-lineage-v1|dev",
    "calibration_fit": "ksr65-calib-fit-v1|dev",
    "calibration_tune": "ksr65-calib-tune-v1|dev",
}
GEN_SALTS = {
    str(g): {
        "fit": f"ksr65-dev-g{g}-fit-v1|dev",
        "tune": f"ksr65-dev-g{g}-tune-v1|dev",
        "promote": f"ksr65-dev-g{g}-promote-v1|dev",
    }
    for g in range(1, 6)
}


def commitment(salt: str) -> str:
    return hashlib.sha256(("KSR65|" + salt).encode("utf-8")).hexdigest()


prereg = {
    "schema": "cain42.ksr65.preregistration.v1",
    "study": "KSR-65-CROSS-MECHANISM-RECURSIVE-COMPOUNDING",
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "status_line": STATUS,
    "class": "PREREGISTERED_FACTORIAL_AND_MULTIGENERATIONAL_EVALUATION",
    "confirmatory_salts_committed": [
        {"salt": s, "commitment_sha256": commitment(s)} for s in CONFIRMATORY_SALTS
    ],
    "confirmatory_salts_revealed": False,
    "dev_salts": DEV_SALTS,
    "generation_salts": GEN_SALTS,
    "design": {
        "generations": 5,
        "families_dev": ["linear", "pair", "triple", "bool", "mixed", "regime"],
        "families_ood": ["novel"],
        "families_confirmatory": [
            "linear", "pair", "triple", "bool", "mixed", "regime", "novel"
        ],
        "missions_per_family": {
            "fit": 5,
            "tune": 5,
            "promote": 12,
            "lineage": 8,
            "ood_lineage": 12,
            "calibration": 6,
            "confirmatory": 12,
        },
        "tasks_per_mission": 6,
        "per_task_evaluation_budget": 2,
        "candidate_budget_per_generation": 8,
        "max_promotions_per_generation": 2,
        "split": {"train": [0, 90], "validation": [90, 140], "test": [140, 170]},
        "independent_generator": {
            "dimension": 9,
            "feature_scale": 1.12,
            "label_noise": 0.07,
            "rng": "python random.Random seeded by SHA-256",
            "different_formula_set": True,
        },
        "matched_resources": (
            "Every arm receives the same missions, the same per-task validation "
            "budget (2 mechanism evaluations), and the same candidate budget (8 per "
            "generation; 48 total for RANDOM_COMMITTED). No arm sees test labels for "
            "selection."
        ),
    },
    "hypotheses": [
        {
            "id": "H1",
            "statement": "A cross-mechanism bridge primitive (nested synthesis over representation-derived literals) beats both of its parent mechanisms on the mixed/triple families.",
            "prediction": "direction positive, SESOI 0.05",
        },
        {
            "id": "H2",
            "statement": "The recursive chain beats the strongest fixed gen-0 combination on fresh independent confirmatory worlds.",
            "prediction": "CHAIN - FIXED_COMBINATION >= 0.05 with 95% CI lower > 0",
        },
        {
            "id": "H3",
            "statement": "The last generation's new discoveries improve descendants over pure inheritance.",
            "prediction": "CHAIN - INHERIT_ONLY > 0 with 95% CI lower > 0",
        },
        {
            "id": "H4",
            "statement": "Adaptation and synthesis interact: the value of adaptive selection is larger when the synthesis branch is available.",
            "prediction": "factorial A x S interaction > 0",
        },
        {
            "id": "H5",
            "statement": "New bridge capabilities transfer to an independently generated OOD family that was never used for discovery.",
            "prediction": "CHAIN - FIXED_COMBINATION >= 0.05 on the novel family",
        },
        {
            "id": "H6",
            "statement": "Per-generation contributions do not have to increase; the study tests constant, accelerating, superadditive, multiplicative, saturation and regression outcomes without forcing a curve.",
            "prediction": "classification reported, no directional requirement",
        },
        {
            "id": "H7",
            "statement": "Meta-allocation of the candidate budget improves validated discovery efficiency relative to a fixed allocation.",
            "prediction": "CHAIN vs NO_META, positive or informative null",
        },
    ],
    "primary_endpoint": {
        "metric": "mission balanced accuracy (mean over 6 tasks per mission)",
        "contrast": "CHAIN - FIXED_COMBINATION",
        "data": "two fresh independent confirmatory salt sets, 12 missions per family per salt",
        "test": "paired two-sided t on mission scores; direction positive",
        "sesoi": 0.05,
        "alpha": 0.05,
        "power": 0.80,
    },
    "secondary_contrasts": [
        "CHAIN vs RESET",
        "CHAIN vs FIXED_ADAPTATION",
        "CHAIN vs FIXED_SYNTHESIS",
        "CHAIN vs FIXED_REPRESENTATION",
        "CHAIN vs INHERIT_ONLY",
        "CHAIN vs ADAPTIVE_ONLY",
        "CHAIN vs SYNTHESIS_ONLY",
        "CHAIN vs REPRESENTATION_ONLY",
        "CHAIN vs NO_META",
        "CHAIN vs RANDOM_COMMITTED",
        "CHAIN vs ORACLE (upper bound, not a significance test)",
    ],
    "promotion_rule": {
        "tune_gain_min": 0.004,
        "promotion_gain_min": 0.008,
        "promotion_p_one_sided_max": 0.15,
        "negative_transfer_veto": "reject if any family drops more than 0.05 and overall gain < 0.03",
        "note": "Promotion uses fresh generation data, never the confirmatory salts. Final claims use only the confirmatory contrasts.",
    },
    "analysis_plan": {
        "paired_unit": "mission",
        "multiple_comparison": "Holm-Bonferroni over the 12 non-oracle CHAIN contrasts",
        "effect_size": "Cohen's dz = mean paired difference / sd paired difference",
        "power": "MDE80 reported for every contrast; underpowered contrasts are labelled",
        "factorial": "2x2x2 on final assets: adaptation (A), synthesis (S), representation (R); main effects, two-way and three-way interactions",
        "per_rung": "paired delta between generation g and g-1 on a fixed lineage suite and on an OOD lineage suite; OLS trend with 90% CI",
        "classification_precedence": [
            "REGRESSION if any delta has 90% CI upper < 0",
            "ACCELERATING if trend slope 90% CI lower > 0 and last delta > first delta",
            "SUPERADDITIVE if a factorial interaction is positive with 90% CI lower > 0 and observed combined exceeds the additive prediction",
            "SATURATION if the last two deltas are within +/-0.01 of zero",
            "CONSTANT if all deltas lie within +/-0.01 of their mean and the trend CI includes 0",
            "MULTIPLICATIVE if every consecutive delta ratio > 1.05",
            "DIMINISHING_OR_MIXED otherwise",
        ],
    },
    "gates": {
        "G0": "historical evidence audited",
        "G1": "three capability branches reproduced on fresh data",
        "G2": "cross-mechanism composition implemented",
        "G3": "new mechanism or primitive discovered and promoted",
        "G4": "composition beats its strongest component baselines",
        "G5": "cross-mechanism interaction effect measured",
        "G6": "multigenerational inheritance verified",
        "G7": "new discoveries improve descendant performance",
        "G8": "CHAIN beats strongest fixed combination",
        "G9": "incremental per-rung contributions measured",
        "G10": "generalization to unseen generators",
        "G11": "independent reproduction",
    },
    "stopping_and_negative_results": (
        "All five generations run regardless of outcome. Failed promotions are kept in "
        "the failure memory. A flat, saturating or negative curve is reported as such. "
        "No seed is dropped."
    ),
    "authorization": {
        "external_publication": "DENIED_BY_DEFAULT",
        "required_token": "CAIN_PUBLISH_AUTHORIZATION",
        "note": (
            "The evidence package may be prepared and committed locally. Pushing to a "
            "remote is an external action and remains blocked unless a valid "
            "authorization token is present and checked by the governance layer."
        ),
    },
    "deviations_policy": "Any deviation is written to KSR65_DEVIATIONS.json before the final report.",
}

path = OUT / "KSR65_PREREGISTRATION.json"
path.write_text(json.dumps(prereg, indent=1))
print(path)
print(json.dumps({"commitments": prereg["confirmatory_salts_committed"]}, indent=1))
