@echo off
REM Deployment Batch Script for AI Platform on Windows
REM Handles complete setup and deployment of the application with all services

echo 🚀 Starting AI Platform Deployment...

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not installed. Please install Docker Desktop first.
    pause
    exit /b 1
)

REM Check if Docker Compose is installed
docker compose version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker Compose is not installed. Please install Docker Compose.
    pause
    exit /b 1
)

echo [INFO] Docker and Docker Compose are available.

REM Create necessary directories if they don't exist
if not exist "keycloak\themes" mkdir keycloak\themes
if not exist "frontend" mkdir frontend

REM Create a basic Keycloak realm configuration if it doesn't exist
if not exist "keycloak-realm.json" (
    echo [INFO] Creating Keycloak realm configuration...
    echo {"^
  "id": "ai-platform",^
  "realm": "ai-platform",^
  "displayName": "AI Platform",^
  "enabled": true,^
  "sslRequired": "external",^
  "registrationAllowed": false,^
  "loginWithEmailAllowed": true,^
  "duplicateEmailsAllowed": false,^
  "resetPasswordAllowed": true,^
  "editUsernameAllowed": false,^
  "bruteForceProtected": true,^
  "permanentLockout": false,^
  "maxFailureWaitSeconds": 900,^
  "minimumQuickLoginWaitSeconds": 60,^
  "waitIncrementSeconds": 60,^
  "quickLoginCheckMilliSeconds": 1000,^
  "maxDeltaTimeSeconds": 43200,^
  "failureFactor": 30,^
  "roles": {^
    "realm": [^
      {^
        "name": "platform_admin",^
        "description": "Platform Administrator",^
        "composite": false,^
        "clientRole": false,^
        "containerId": "ai-platform"^
      },^
      {^
        "name": "consumer_admin",^
        "description": "Consumer Administrator",^
        "composite": false,^
        "clientRole": false,^
        "containerId": "ai-platform"^
      },^
      {^
        "name": "workspace_admin",^
        "description": "Workspace Administrator",^
        "composite": false,^
        "clientRole": false,^
        "containerId": "ai-platform"^
      },^
      {^
        "name": "workspace_user",^
        "description": "Workspace User",^
        "composite": false,^
        "clientRole": false,^
        "containerId": "ai-platform"^
      }^
    ]^
  },^
  "clients": [^
    {^
      "clientId": "backend-client",^
      "name": "Backend Client",^
      "description": "Backend Service Client",^
      "rootUrl": "",^
      "adminUrl": "",^
      "baseUrl": "",^
      "surrogateAuthRequired": false,^
      "enabled": true,^
      "alwaysDisplayInConsole": false,^
      "clientAuthenticatorType": "client-secret",^
      "secret": "backend-secret",^
      "redirectUris": [^
        "http://localhost:8000/*",^
        "http://127.0.0.1:8000/*"^
      ],^
      "webOrigins": [^
        "+"^
      ],^
      "notBefore": 0,^
      "bearerOnly": false,^
      "consentRequired": false,^
      "standardFlowEnabled": true,^
      "implicitFlowEnabled": false,^
      "directAccessGrantsEnabled": true,^
      "serviceAccountsEnabled": true,^
      "publicClient": false,^
      "frontchannelLogout": true,^
      "protocol": "openid-connect",^
      "attributes": {^
        "saml.assertion.signature": "false",^
        "saml.multivalued.roles": "false",^
        "saml.force.post.binding": "false",^
        "saml.encrypt": "false",^
        "oauth2.device.authorization.grant.enabled": "false",^
        "backchannel.logout.revoke.offline.tokens": "false",^
        "saml.server.signature": "false",^
        "saml.server.signature.keyinfo.ext": "false",^
        "use.refresh.tokens": "true",^
        "oidc.ciba.grant.enabled": "false",^
        "backchannel.logout.session.required": "true",^
        "client.credentials.use.secret": "true",^
        "require.pushed.authorization.requests": "false",^
        "saml.client.signature": "false",^
        "saml.allow.ecp.flow": "false",^
        "token.response.type.bearer.lower-case": "false"^
      },^
      "authenticationFlowBindingOverrides": {},^
      "fullScopeAllowed": true,^
      "nodeReRegistrationTimeout": -1,^
      "defaultClientScopes": [^
        "web-origins",^
        "acr",^
        "roles",^
        "profile",^
        "email"^
      ],^
      "optionalClientScopes": [^
        "address",^
        "phone",^
        "offline_access",^
        "microprofile-jwt"^
      ]^
    },^
    {^
      "clientId": "frontend-client",^
      "name": "Frontend Client",^
      "description": "Frontend Application Client",^
      "rootUrl": "http://localhost:3000",^
      "adminUrl": "http://localhost:3000",^
      "baseUrl": "http://localhost:3000",^
      "surrogateAuthRequired": false,^
      "enabled": true,^
      "alwaysDisplayInConsole": false,^
      "clientAuthenticatorType": "client-secret",^
      "secret": "frontend-secret",^
      "redirectUris": [^
        "http://localhost:3000/*",^
        "http://127.0.0.1:3000/*"^
      ],^
      "webOrigins": [^
        "http://localhost:3000",^
        "http://127.0.0.1:3000"^
      ],^
      "notBefore": 0,^
      "bearerOnly": false,^
      "consentRequired": false,^
      "standardFlowEnabled": true,^
      "implicitFlowEnabled": false,^
      "directAccessGrantsEnabled": true,^
      "serviceAccountsEnabled": false,^
      "publicClient": true,^
      "frontchannelLogout": true,^
      "protocol": "openid-connect",^
      "attributes": {^
        "saml.assertion.signature": "false",^
        "saml.multivalued.roles": "false",^
        "saml.force.post.binding": "false",^
        "saml.encrypt": "false",^
        "oauth2.device.authorization.grant.enabled": "false",^
        "backchannel.logout.revoke.offline.tokens": "false",^
        "saml.server.signature": "false",^
        "saml.server.signature.keyinfo.ext": "false",^
        "use.refresh.tokens": "true",^
        "oidc.ciba.grant.enabled": "false",^
        "backchannel.logout.session.required": "true",^
        "client.credentials.use.secret": "true",^
        "require.pushed.authorization.requests": "false",^
        "saml.client.signature": "false",^
        "saml.allow.ecp.flow": "false",^
        "token.response.type.bearer.lower-case": "false"^
      },^
      "authenticationFlowBindingOverrides": {},^
      "fullScopeAllowed": true,^
      "nodeReRegistrationTimeout": -1,^
      "defaultClientScopes": [^
        "web-origins",^
        "acr",^
        "roles",^
        "profile",^
        "email"^
      ],^
      "optionalClientScopes": [^
        "address",^
        "phone",^
        "offline_access",^
        "microprofile-jwt"^
      ]^
    }^
  ]^
}> keycloak-realm.json
    echo [SUCCESS] Keycloak realm configuration created.
)

REM Create a basic init.sql file if it doesn't exist
if not exist "init.sql" (
    echo [INFO] Creating database initialization script...
    echo -- Create databases > init.sql
    echo CREATE DATABASE keycloak_db; >> init.sql
    echo CREATE USER keycloak_user WITH PASSWORD 'keycloak_password'; >> init.sql
    echo GRANT ALL PRIVILEGES ON DATABASE keycloak_db TO keycloak_user; >> init.sql
    echo. >> init.sql
    echo -- Enable extensions >> init.sql
    echo CREATE EXTENSION IF NOT EXISTS "uuid-ossp"; >> init.sql
    echo [SUCCESS] Database initialization script created.
)

REM Create a basic frontend placeholder if the directory is empty
if not exist "frontend\Dockerfile" (
    echo [INFO] Creating basic frontend placeholder...
    echo FROM nginx:alpine > frontend\Dockerfile
    echo COPY . /usr/share/nginx/html >> frontend\Dockerfile
    echo EXPOSE 80 >> frontend\Dockerfile
    echo CMD ["nginx", "-g", "daemon off;"] >> frontend\Dockerfile
    echo ^<h1^>AI Platform Frontend Placeholder^</h1^> > frontend\index.html
    echo [SUCCESS] Basic frontend placeholder created.
)

REM Create a basic backend Dockerfile if it doesn't exist
if not exist "Dockerfile.backend" (
    echo [INFO] Creating backend Dockerfile...
    echo FROM python:3.11-slim > Dockerfile.backend
    echo. >> Dockerfile.backend
    echo WORKDIR /app >> Dockerfile.backend
    echo. >> Dockerfile.backend
    echo ^-- Install system dependencies >> Dockerfile.backend
    echo RUN apt-get update ^&^& apt-get install -y \ >> Dockerfile.backend
    echo     gcc \ >> Dockerfile.backend
    echo     g++ \ >> Dockerfile.backend
    echo     ^&^& rm -rf /var/lib/apt/lists/* >> Dockerfile.backend
    echo. >> Dockerfile.backend
    echo ^-- Copy requirements and install Python dependencies >> Dockerfile.backend
    echo COPY backend/requirements.txt . >> Dockerfile.backend
    echo RUN pip install --no-cache-dir -r requirements.txt >> Dockerfile.backend
    echo. >> Dockerfile.backend
    echo ^-- Copy application code >> Dockerfile.backend
    echo COPY . . >> Dockerfile.backend
    echo. >> Dockerfile.backend
    echo WORKDIR /app >> Dockerfile.backend
    echo. >> Dockerfile.backend
    echo ^-- Expose port >> Dockerfile.backend
    echo EXPOSE 8000 >> Dockerfile.backend
    echo. >> Dockerfile.backend
    echo ^-- Run the application >> Dockerfile.backend
    echo CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"] >> Dockerfile.backend
    echo [SUCCESS] Backend Dockerfile created.
)

REM Stop any existing containers
echo [INFO] Stopping existing containers...
docker compose down --remove-orphans 2>nul

REM Pull the latest images
echo [INFO] Pulling latest images...
docker compose pull

REM Build the services
echo [INFO] Building services...
docker compose build

REM Start the services
echo [INFO] Starting services...
docker compose up -d

REM Wait for services to be healthy
echo [INFO] Waiting for services to be healthy...

REM Wait for PostgreSQL to be ready
echo [INFO] Waiting for PostgreSQL to be ready...
set timeout=60
set count=0
:postgres_loop
if %count% lss %timeout% (
    docker compose exec postgres pg_isready >nul 2>&1
    if %errorlevel% equ 0 (
        echo [SUCCESS] PostgreSQL is ready!
        goto :keycloak_wait
    )
    timeout /t 5 /nobreak >nul
    set /a count=count+5
    goto :postgres_loop
)
echo [ERROR] PostgreSQL did not become ready in time!
pause
exit /b 1

:keycloak_wait
REM Wait for Keycloak to be ready
echo [INFO] Waiting for Keycloak to be ready...
set timeout=120
set count=0
:keycloak_loop
if %count% lss %timeout% (
    powershell -Command "try { Invoke-RestMethod -Uri http://localhost:8080/health/ready -Method Get -TimeoutSec 5; exit 0 } catch { exit 1 }" >nul 2>&1
    if %errorlevel% equ 0 (
        echo [SUCCESS] Keycloak is ready!
        goto :backend_wait
    )
    timeout /t 10 /nobreak >nul
    set /a count=count+10
    goto :keycloak_loop
)
echo [ERROR] Keycloak did not become ready in time!
pause
exit /b 1

:backend_wait
REM Wait for Backend to be ready
echo [INFO] Waiting for Backend to be ready...
set timeout=180
set count=0
:backend_loop
if %count% lss %timeout% (
    powershell -Command "try { Invoke-RestMethod -Uri http://localhost:8000/health -Method Get -TimeoutSec 5; exit 0 } catch { exit 1 }" >nul 2>&1
    if %errorlevel% equ 0 (
        echo [SUCCESS] Backend is ready!
        goto :services_check
    )
    timeout /t 10 /nobreak >nul
    set /a count=count+10
    goto :backend_loop
)
echo [ERROR] Backend did not become ready in time!
pause
exit /b 1

:services_check
echo [INFO] Checking service statuses...
docker compose ps

echo.
echo [SUCCESS] ✅ AI Platform deployed successfully!
echo.
echo [INFO] Services are now running:
echo   - PostgreSQL: localhost:5432
echo   - Redis: localhost:6379
echo   - Keycloak: http://localhost:8080
echo   - Backend API: http://localhost:8000
echo   - Frontend: http://localhost:3000
echo.
echo [INFO] Next steps:
echo   1. Access Keycloak admin console at http://localhost:8080 (admin/admin)
echo   2. Access the backend API at http://localhost:8000/docs
echo   3. Access the frontend at http://localhost:3000
echo.
echo [INFO] To stop the services: docker compose down
echo [INFO] To view logs: docker compose logs -f
pause