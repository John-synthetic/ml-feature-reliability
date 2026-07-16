from __future__ import annotations

from datetime import datetime, timedelta

try:
    from airflow import DAG
    from airflow.operators.bash import BashOperator
    from airflow.operators.python import BranchPythonOperator
except ImportError:
    DAG = None


def choose_retraining_path(**context):
    report = context["ti"].xcom_pull(task_ids="evaluate_retraining_gate")
    return "train_candidate" if report.get("retrain") else "hold_current_model"


if DAG:
    with DAG(
        dag_id="ml_feature_retraining",
        start_date=datetime(2026, 1, 1),
        schedule="0 6 * * *",
        catchup=False,
        default_args={
            "retries": 2,
            "retry_delay": timedelta(minutes=10),
        },
        tags=["ml", "features", "drift"],
    ) as dag:
        build_features = BashOperator(
            task_id="build_features",
            bash_command="cd /opt/airflow/dbt && dbt build --select user_engagement_features",
        )

        publish_online = BashOperator(
            task_id="publish_online",
            bash_command="python jobs/publish_online_features.py --run-date {{ ds }}",
        )

        evaluate_retraining_gate = BashOperator(
            task_id="evaluate_retraining_gate",
            bash_command="python jobs/evaluate_retraining_gate.py --run-date {{ ds }}",
            do_xcom_push=True,
        )

        branch = BranchPythonOperator(
            task_id="branch_on_evidence",
            python_callable=choose_retraining_path,
        )

        train_candidate = BashOperator(
            task_id="train_candidate",
            bash_command="python jobs/train_vertex_candidate.py --run-date {{ ds }}",
        )

        hold_current_model = BashOperator(
            task_id="hold_current_model",
            bash_command="echo 'No evidence-based retraining required'",
        )

        evaluate_and_promote = BashOperator(
            task_id="evaluate_and_promote",
            bash_command="python jobs/evaluate_and_promote.py --run-date {{ ds }}",
        )

        build_features >> publish_online >> evaluate_retraining_gate >> branch
        branch >> train_candidate >> evaluate_and_promote
        branch >> hold_current_model
