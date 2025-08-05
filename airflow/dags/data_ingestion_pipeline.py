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
    'retry_delay': timedelta(minutes=5),
}

env_vars = {
    'OPENMETADATA_JWT': '{{ var.value.OPENMETADATA_BOT_JWT }}'
}

with DAG(
    dag_id='data_ingestion_pipeline',
    default_args=default_args,
    description='Data ingestion pipeline for Trino test platform',
    schedule_interval=None,  # Manual trigger only
    catchup=False,
    tags=['data-ingestion', 'openmetadata', 'postgresql'],
) as dag:
    
    # Task 1: Generate and insert sample data
    generate_sample_data = BashOperator(
        task_id='generate_sample_data',
        bash_command="""
        echo "--- Starting data generation ---"
        echo "--- Current working directory: $(pwd) ---"
        echo "--- Installing dependencies ---"
        pip install -r /dbt/scripts/requirements.txt
        echo "--- Running data generation script ---"
        python /dbt/scripts/generate_sample_data.py
        echo "--- Data generation completed ---"
        """,
        retries=2,
        retry_delay=timedelta(minutes=1),
    )
    
    # Task 2: Update business glossary in OpenMetadata
    update_business_glossary = BashOperator(
        task_id='update_business_glossary',
        bash_command="""
        echo "--- Updating business glossary in OpenMetadata ---"
        python /dbt/scripts/openmetadata_api.py --glossary
        """,
        env=env_vars,
        retries=2,
        retry_delay=timedelta(minutes=1),
    )
    
    # Task 3: Update table metadata in OpenMetadata
    update_table_metadata = BashOperator(
        task_id='update_table_metadata',
        bash_command="""
        echo "--- Updating table metadata in OpenMetadata ---"
        python /dbt/scripts/openmetadata_api.py --table-metadata
        """,
        env=env_vars,
        retries=2,
        retry_delay=timedelta(minutes=1),
    )
    
    # Task 4: Link glossary terms to assets in OpenMetadata
    link_glossary_to_assets = BashOperator(
        task_id='link_glossary_to_assets',
        bash_command="""
        echo "--- Linking glossary terms to assets in OpenMetadata ---"
        python /dbt/scripts/openmetadata_api.py --link-assets
        """,
        env=env_vars,
        retries=2,
        retry_delay=timedelta(minutes=1),
    )
    
    # Task 5: Verify metadata synchronization in OpenMetadata
    verify_metadata_sync = BashOperator(
        task_id='verify_metadata_sync',
        bash_command="""
        echo "--- Verifying metadata synchronization in OpenMetadata ---"
        python /dbt/scripts/openmetadata_api.py --verify
        """,
        env=env_vars,
        retries=2,
        retry_delay=timedelta(minutes=1),
    )
    
    # Task dependencies - linear flow
    generate_sample_data >> update_business_glossary >> update_table_metadata >> link_glossary_to_assets >> verify_metadata_sync 