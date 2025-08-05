-- Create the openmetadata_user and database for OpenMetadata
CREATE ROLE openmetadata_role;
CREATE USER openmetadata_user WITH PASSWORD 'openmetadata_password';
GRANT openmetadata_role TO openmetadata_user;

-- Create database
CREATE DATABASE openmetadata_db OWNER openmetadata_user;

GRANT ALL PRIVILEGES ON DATABASE openmetadata_db TO openmetadata_user;
GRANT ALL PRIVILEGES ON DATABASE openmetadata_db TO openmetadata_role; 