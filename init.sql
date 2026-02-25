-- Create databases 
CREATE DATABASE keycloak_db; 
CREATE USER keycloak_user WITH PASSWORD 'keycloak_password'; 
GRANT ALL PRIVILEGES ON DATABASE keycloak_db TO keycloak_user; 
 
-- Enable extensions 
CREATE EXTENSION IF NOT EXISTS "uuid-ossp"; 
