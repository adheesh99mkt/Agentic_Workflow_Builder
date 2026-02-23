-- Docker initialization script
-- Creates Keycloak database and user
-- The main ai_platform_db is created automatically by POSTGRES_USER/POSTGRES_DB env vars

-- Create Keycloak dedicated user and database
CREATE USER keycloak_user WITH PASSWORD 'keycloak_password';
CREATE DATABASE keycloak_db OWNER keycloak_user;
GRANT ALL PRIVILEGES ON DATABASE keycloak_db TO keycloak_user;
