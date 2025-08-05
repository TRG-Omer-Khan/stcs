from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

with DAG(
    dag_id='dbt_run',
    start_date=datetime(2025, 7, 8), # Best practice to use a recent, non-dynamic start date
    schedule_interval=None,
    catchup=False,
    tags=['dbt'], # Optional: helps organize DAGs
) as dag:
    dbt_run_task = BashOperator(
        task_id='dbt_run_and_debug',  # <-- FIX: Provide a complete, quoted task_id
        bash_command="""
        echo "--- Running as user: $(whoami) ---"
        echo "--- User ID and Group ID: $(id) ---"
        echo "--- Listing contents of /dbt directory ---"
        ls -la /dbt
        echo "--- Now attempting dbt run ---"
        cd /dbt && dbt run --profiles-dir . --debug
        """,
    )