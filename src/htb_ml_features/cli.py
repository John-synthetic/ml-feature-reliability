from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from .drift import population_stability_index, classify_psi


def load_feature(path: Path, feature: str) -> list[float]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    return [float(row[feature]) for row in rows]


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate feature drift locally")
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    feature_bins = {
        "completion_rate_7d": [0.0, 0.25, 0.5, 0.75, 1.0],
        "failed_flag_rate_7d": [0.0, 0.1, 0.25, 0.5, 1.0],
        "days_since_last_activity": [0.0, 1.0, 3.0, 7.0, 30.0],
    }

    report = {}
    for feature, bins in feature_bins.items():
        psi = population_stability_index(
            load_feature(args.baseline, feature),
            load_feature(args.current, feature),
            bins,
        )
        report[feature] = {
            "psi": round(psi, 6),
            "level": classify_psi(psi),
        }

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
