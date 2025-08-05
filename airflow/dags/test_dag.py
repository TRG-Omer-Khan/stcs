from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

# DAG configuration
default_args = {
    'owner': 'data-team',
    'depends_on_past': False,
    'start_date': datetime(2025, 7, 9),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

with DAG(
    dag_id='test_dag',
    default_args=default_args,
    description='Simple test DAG to verify Airflow is working',
    schedule_interval=None,  # Manual trigger only
    catchup=False,
    tags=['test'],
) as dag:
    
    # Simple test task
    test_task = BashOperator(
        task_id='test_task',
        bash_command="""
        echo "--- Test DAG is working! ---"
        echo "--- Current timestamp: $(date) ---"
        echo "--- Airflow is operational ---"
        """,
    ) 