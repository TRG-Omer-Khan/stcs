-- Create the airflow_user and database for Airflow
CREATE ROLE airflow_role;
CREATE USER airflow_user WITH PASSWORD 'airflow_pass';
GRANT airflow_role TO airflow_user;

-- Create database
CREATE DATABASE airflow_db OWNER airflow_user;
-- Connect to airflow_db
\c airflow_db

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO airflow_role;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO airflow_role;

ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO airflow_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO airflow_role;

 -- Enable the pg_stat_statements extension required by OpenMetadata
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- Grant usage permission on the extension's view to our application user/role
GRANT SELECT ON pg_stat_statements TO airflow_role;