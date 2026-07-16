from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RetrainingInputs:
    feature_table_fresh: bool
    schema_checks_pass: bool
    material_drift_features: int
    minimum_drift_features: int
    candidate_metric: float
    current_metric: float
    minimum_improvement: float
    fairness_checks_pass: bool


@dataclass(frozen=True)
class RetrainingDecision:
    promote_candidate: bool
    reasons: list[str]


def decide(inputs: RetrainingInputs) -> RetrainingDecision:
    reasons: list[str] = []

    if not inputs.feature_table_fresh:
        reasons.append("feature_table_stale")
    if not inputs.schema_checks_pass:
        reasons.append("schema_or_quality_checks_failed")
    if inputs.material_drift_features < inputs.minimum_drift_features:
        reasons.append("insufficient_material_drift")
    if inputs.candidate_metric - inputs.current_metric < inputs.minimum_improvement:
        reasons.append("candidate_improvement_below_threshold")
    if not inputs.fairness_checks_pass:
        reasons.append("fairness_checks_failed")

    return RetrainingDecision(
        promote_candidate=not reasons,
        reasons=reasons,
    )
