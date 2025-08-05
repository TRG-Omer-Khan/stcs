-- Create the testdb_user and database for sample data
CREATE ROLE testdb_role;
CREATE USER testdb_user WITH PASSWORD 'testdb_password';
GRANT testdb_role TO testdb_user;

CREATE DATABASE testdb OWNER testdb_user;

-- Connect to the new database to enable the extension
\c testdb

-- Grant usage on the public schema
GRANT USAGE ON SCHEMA public TO testdb_role;
GRANT CREATE ON SCHEMA public TO testdb_role;

-- Grant privileges on all existing tables and sequences
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO testdb_role;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO testdb_role;

-- Ensure future tables/sequences have the right grants
ALTER DEFAULT PRIVILEGES IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO testdb_role;

ALTER DEFAULT PRIVILEGES IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO testdb_role;
  -- Enable the pg_stat_statements extension required by OpenMetadata
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- Grant usage permission on the extension's view to our application user/role
GRANT SELECT ON pg_stat_statements TO testdb_role;