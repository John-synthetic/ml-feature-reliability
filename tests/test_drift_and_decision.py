from htb_ml_features.drift import population_stability_index, classify_psi
from htb_ml_features.decision import RetrainingInputs, decide


def test_identical_distributions_have_zero_psi():
    values = [0.1, 0.2, 0.4, 0.8]
    psi = population_stability_index(values, values, [0.0, 0.25, 0.5, 1.0])
    assert psi == 0.0
    assert classify_psi(psi) == "stable"


def test_shifted_distribution_has_material_drift():
    baseline = [0.1] * 8 + [0.4] * 2
    current = [0.4] * 2 + [0.9] * 8
    psi = population_stability_index(
        baseline,
        current,
        [0.0, 0.25, 0.5, 1.0],
    )
    assert psi >= 0.25
    assert classify_psi(psi) == "material_drift"


def test_candidate_is_promoted_only_when_every_gate_passes():
    decision = decide(
        RetrainingInputs(
            feature_table_fresh=True,
            schema_checks_pass=True,
            material_drift_features=3,
            minimum_drift_features=2,
            candidate_metric=0.84,
            current_metric=0.80,
            minimum_improvement=0.02,
            fairness_checks_pass=True,
        )
    )
    assert decision.promote_candidate is True
    assert decision.reasons == []


def test_stale_features_block_promotion():
    decision = decide(
        RetrainingInputs(
            feature_table_fresh=False,
            schema_checks_pass=True,
            material_drift_features=3,
            minimum_drift_features=2,
            candidate_metric=0.84,
            current_metric=0.80,
            minimum_improvement=0.02,
            fairness_checks_pass=True,
        )
    )
    assert decision.promote_candidate is False
    assert "feature_table_stale" in decision.reasons
