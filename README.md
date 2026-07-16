# Project 03 — ML Feature Reliability

## The situation

An ML model can be technically healthy while its inputs quietly become stale or statistically different from the data it learned from.

For a cybersecurity learning platform, that can happen when product behavior changes, new lab types are launched, event instrumentation is updated, or a high-volume integration starts sending different values.

I built this project to show the data-engineering side of production ML:

- Compute features once from governed data
- Keep offline training and online inference definitions aligned
- Detect material drift
- Retrain only when data and evaluation gates justify it
- Preserve enough metadata to explain what happened later

## Feature path

```mermaid
flowchart LR
    EVENTS[BigQuery curated events] --> DBT[dbt feature models]
    DBT --> OFFLINE[BigQuery offline feature table]
    DBT --> PUBLISH[Feature publisher]
    PUBLISH --> ONLINE[Bigtable / Vertex Feature Store]
    OFFLINE --> TRAIN[Training dataset]
    TRAIN --> MODEL[Model training]
    OFFLINE --> DRIFT[Feature drift checks]
    MODEL --> EVAL[Evaluation gate]
    DRIFT --> DECIDE{Retrain?}
    EVAL --> DECIDE
    DECIDE -->|Yes| REGISTER[Register candidate model]
    DECIDE -->|No| HOLD[Keep current model]
    AIRFLOW[Cloud Composer] -. coordinates .-> DBT
    AIRFLOW -. coordinates .-> DRIFT
    AIRFLOW -. coordinates .-> TRAIN
```

## Features in the demo

The sample feature set represents user engagement and lab behavior:

- `labs_started_7d`
- `labs_completed_7d`
- `completion_rate_7d`
- `avg_lab_duration_7d`
- `failed_flag_rate_7d`
- `days_since_last_activity`

Each record carries:

- Entity ID
- Feature timestamp
- Source watermark
- Feature-definition version
- Quality status

## Drift logic

The local demo uses Population Stability Index (PSI) across fixed bins. PSI is not treated as a universal truth; it is one signal.

Retraining requires all of the following:

1. The feature table is fresh.
2. Schema and null-rate checks pass.
3. Drift exceeds the configured threshold for enough important features.
4. A candidate model beats the current model by the required margin.
5. Fairness and operational checks pass.

This prevents a simple cron schedule from promoting a worse model.

## Local demo

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

python -m htb_ml_features.cli \
  --baseline sample_data/baseline.csv \
  --current sample_data/current.csv \
  --report output/drift_report.json

pytest -q
```

## Key design choice: offline/online parity

The feature definition lives in one governed specification. The offline table is built in BigQuery, and the online publisher maps those same feature names and versions into Bigtable or Vertex Feature Store.

I would not allow separate teams to reimplement the same feature independently in training notebooks and online services. That is how silent skew begins.

## Trade-offs

| Decision | Benefit | Cost |
|---|---|---|
| Version every feature definition | Reproducible training and inference | More metadata to manage |
| Gate retraining on data and model evidence | Avoids unnecessary or harmful retraining | More workflow complexity |
| Use BigQuery for offline history | Strong analytics and point-in-time reconstruction | Not an online serving database |
| Publish only necessary features online | Controls cost and ownership | Requires explicit feature selection |
| Keep drift thresholds configurable | Adapts to feature importance | Requires careful tuning and review |
