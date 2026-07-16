from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class DriftResult:
    feature: str
    psi: float
    level: str


def population_stability_index(
    baseline: list[float],
    current: list[float],
    bins: list[float],
    epsilon: float = 1e-6,
) -> float:
    if not baseline or not current:
        raise ValueError("baseline and current must not be empty")
    if sorted(bins) != bins or len(bins) < 2:
        raise ValueError("bins must be sorted and contain at least two boundaries")

    base_counts = _histogram(baseline, bins)
    curr_counts = _histogram(current, bins)

    base_total = sum(base_counts)
    curr_total = sum(curr_counts)
    psi = 0.0

    for base_count, curr_count in zip(base_counts, curr_counts):
        base_pct = max(base_count / base_total, epsilon)
        curr_pct = max(curr_count / curr_total, epsilon)
        psi += (curr_pct - base_pct) * math.log(curr_pct / base_pct)

    return psi


def classify_psi(value: float) -> str:
    if value < 0.10:
        return "stable"
    if value < 0.25:
        return "watch"
    return "material_drift"


def _histogram(values: list[float], bins: list[float]) -> list[int]:
    counts = [0 for _ in range(len(bins) - 1)]
    for value in values:
        placed = False
        for index in range(len(bins) - 1):
            lower = bins[index]
            upper = bins[index + 1]
            is_last = index == len(bins) - 2
            if lower <= value < upper or (is_last and value == upper):
                counts[index] += 1
                placed = True
                break
        if not placed:
            raise ValueError(f"value {value} falls outside configured bins")
    return counts
