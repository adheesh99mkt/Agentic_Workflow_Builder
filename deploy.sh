#!/bin/bash
# Deployment Script for AI Platform
# Handles complete setup and deployment of the application with all services

set -e  # Exit on any error

echo "🚀 Starting AI Platform Deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker Desktop first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose."
    exit 1
fi

print_status "Docker and Docker Compose are available."

# Create necessary directories and files if they don't exist
mkdir -p keycloak/themes
mkdir -p frontend

# Create a basic Keycloak realm configuration if it doesn't exist
if [ ! -f keycloak-realm.json ]; then
    print_status "Creating Keycloak realm configuration..."
    cat > keycloak-realm.json << 'EOF'
{
  "id": "ai-platform",
  "realm": "ai-platform",
  "displayName": "AI Platform",
  "enabled": true,
  "sslRequired": "external",
  "registrationAllowed": false,
  "loginWithEmailAllowed": true,
  "duplicateEmailsAllowed": false,
  "resetPasswordAllowed": true,
  "editUsernameAllowed": false,
  "bruteForceProtected": true,
  "permanentLockout": false,
  "maxFailureWaitSeconds": 900,
  "minimumQuickLoginWaitSeconds": 60,
  "waitIncrementSeconds": 60,
  "quickLoginCheckMilliSeconds": 1000,
  "maxDeltaTimeSeconds": 43200,
  "failureFactor": 30,
  "roles": {
    "realm": [
      {
        "name": "platform_admin",
        "description": "Platform Administrator",
        "composite": false,
        "clientRole": false,
        "containerId": "ai-platform"
      },
      {
        "name": "consumer_admin",
        "description": "Consumer Administrator",
        "composite": false,
        "clientRole": false,
        "containerId": "ai-platform"
      },
      {
        "name": "workspace_admin",
        "description": "Workspace Administrator",
        "composite": false,
        "clientRole": false,
        "containerId": "ai-platform"
      },
      {
        "name": "workspace_user",
        "description": "Workspace User",
        "composite": false,
        "clientRole": false,
        "containerId": "ai-platform"
      }
    ]
  },
  "clients": [
    {
      "clientId": "backend-client",
      "name": "Backend Client",
      "description": "Backend Service Client",
      "rootUrl": "",
      "adminUrl": "",
      "baseUrl": "",
      "surrogateAuthRequired": false,
      "enabled": true,
      "alwaysDisplayInConsole": false,
      "clientAuthenticatorType": "client-secret",
      "secret": "backend-secret",
      "redirectUris": [
        "http://localhost:8000/*",
        "http://127.0.0.1:8000/*"
      ],
      "webOrigins": [
        "+"
      ],
      "notBefore": 0,
      "bearerOnly": false,
      "consentRequired": false,
      "standardFlowEnabled": true,
      "implicitFlowEnabled": false,
      "directAccessGrantsEnabled": true,
      "serviceAccountsEnabled": true,
      "publicClient": false,
      "frontchannelLogout": true,
      "protocol": "openid-connect",
      "attributes": {
        "saml.assertion.signature": "false",
        "saml.multivalued.roles": "false",
        "saml.force.post.binding": "false",
        "saml.encrypt": "false",
        "oauth2.device.authorization.grant.enabled": "false",
        "backchannel.logout.revoke.offline.tokens": "false",
        "saml.server.signature": "false",
        "saml.server.signature.keyinfo.ext": "false",
        "use.refresh.tokens": "true",
        "oidc.ciba.grant.enabled": "false",
        "backchannel.logout.session.required": "true",
        "client.credentials.use.secret": "true",
        "require.pushed.authorization.requests": "false",
        "saml.client.signature": "false",
        "saml.allow.ecp.flow": "false",
        "token.response.type.bearer.lower-case": "false"
      },
      "authenticationFlowBindingOverrides": {},
      "fullScopeAllowed": true,
      "nodeReRegistrationTimeout": -1,
      "defaultClientScopes": [
        "web-origins",
        "acr",
        "roles",
        "profile",
        "email"
      ],
      "optionalClientScopes": [
        "address",
        "phone",
        "offline_access",
        "microprofile-jwt"
      ]
    },
    {
      "clientId": "frontend-client",
      "name": "Frontend Client",
      "description": "Frontend Application Client",
      "rootUrl": "http://localhost:3000",
      "adminUrl": "http://localhost:3000",
      "baseUrl": "http://localhost:3000",
      "surrogateAuthRequired": false,
      "enabled": true,
      "alwaysDisplayInConsole": false,
      "clientAuthenticatorType": "client-secret",
      "secret": "frontend-secret",
      "redirectUris": [
        "http://localhost:3000/*",
        "http://127.0.0.1:3000/*"
      ],
      "webOrigins": [
        "http://localhost:3000",
        "http://127.0.0.1:3000"
      ],
      "notBefore": 0,
      "bearerOnly": false,
      "consentRequired": false,
      "standardFlowEnabled": true,
      "implicitFlowEnabled": false,
      "directAccessGrantsEnabled": true,
      "serviceAccountsEnabled": false,
      "publicClient": true,
      "frontchannelLogout": true,
      "protocol": "openid-connect",
      "attributes": {
        "saml.assertion.signature": "false",
        "saml.multivalued.roles": "false",
        "saml.force.post.binding": "false",
        "saml.encrypt": "false",
        "oauth2.device.authorization.grant.enabled": "false",
        "backchannel.logout.revoke.offline.tokens": "false",
        "saml.server.signature": "false",
        "saml.server.signature.keyinfo.ext": "false",
        "use.refresh.tokens": "true",
        "oidc.ciba.grant.enabled": "false",
        "backchannel.logout.session.required": "true",
        "client.credentials.use.secret": "true",
        "require.pushed.authorization.requests": "false",
        "saml.client.signature": "false",
        "saml.allow.ecp.flow": "false",
        "token.response.type.bearer.lower-case": "false"
      },
      "authenticationFlowBindingOverrides": {},
      "fullScopeAllowed": true,
      "nodeReRegistrationTimeout": -1,
      "defaultClientScopes": [
        "web-origins",
        "acr",
        "roles",
        "profile",
        "email"
      ],
      "optionalClientScopes": [
        "address",
        "phone",
        "offline_access",
        "microprofile-jwt"
      ]
    }
  ]
}
EOF
    print_success "Keycloak realm configuration created."
fi

# Create a basic init.sql file if it doesn't exist
if [ ! -f init.sql ]; then
    print_status "Creating database initialization script..."
    cat > init.sql << 'EOF'
-- Create databases
CREATE DATABASE keycloak_db;
CREATE USER keycloak_user WITH PASSWORD 'keycloak_password';
GRANT ALL PRIVILEGES ON DATABASE keycloak_db TO keycloak_user;

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
EOF
    print_success "Database initialization script created."
fi

# Create a basic frontend placeholder if the directory is empty
if [ ! -f frontend/Dockerfile ] && [ -z "$(ls -A frontend 2>/dev/null)" ]; then
    print_status "Creating basic frontend placeholder..."
    cat > frontend/Dockerfile << 'EOF'
FROM nginx:alpine
COPY . /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
EOF
    touch frontend/index.html
    echo "<h1>AI Platform Frontend Placeholder</h1>" > frontend/index.html
    print_success "Basic frontend placeholder created."
fi

# Create a basic backend Dockerfile if it doesn't exist
if [ ! -f Dockerfile.backend ]; then
    print_status "Creating backend Dockerfile..."
    cat > Dockerfile.backend << 'EOF'
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

WORKDIR /app

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
EOF
    print_success "Backend Dockerfile created."
fi

# Stop any existing containers
print_status "Stopping existing containers..."
docker compose down --remove-orphans || true

# Pull the latest images
print_status "Pulling latest images..."
docker compose pull

# Build the services
print_status "Building services..."
docker compose build

# Start the services
print_status "Starting services..."
docker compose up -d

# Wait for services to be healthy
print_status "Waiting for services to be healthy..."

# Wait for PostgreSQL to be ready
timeout=60
count=0
while [ $count -lt $timeout ]; do
    if docker compose exec postgres pg_isready > /dev/null 2>&1; then
        print_success "PostgreSQL is ready!"
        break
    fi
    sleep 5
    ((count += 5))
done

if [ $count -ge $timeout ]; then
    print_error "PostgreSQL did not become ready in time!"
    exit 1
fi

# Wait for Keycloak to be ready
timeout=120
count=0
while [ $count -lt $timeout ]; do
    if docker compose exec keycloak curl -sf http://localhost:8081/health/ready > /dev/null 2>&1; then
        print_success "Keycloak is ready!"
        break
    fi
    sleep 10
    ((count += 10))
done

if [ $count -ge $timeout ]; then
    print_error "Keycloak did not become ready in time!"
    exit 1
fi

# Wait for Backend to be ready
timeout=180
count=0
while [ $count -lt $timeout ]; do
    if curl -sf http://localhost:8000/health > /dev/null 2>&1; then
        print_success "Backend is ready!"
        break
    fi
    sleep 10
    ((count += 10))
done

if [ $count -ge $timeout ]; then
    print_error "Backend did not become ready in time!"
    exit 1
fi

print_status "Checking service statuses..."
docker compose ps

print_success "✅ AI Platform deployed successfully!"
echo ""
print_status "Services are now running:"
echo "  - PostgreSQL: localhost:5432"
echo "  - Redis: localhost:6379"
echo "  - Keycloak: http://localhost:8081"
echo "  - Backend API: http://localhost:8000"
echo "  - Frontend: http://localhost:3000"
echo ""
print_status "Next steps:"
echo "  1. Access Keycloak admin console at http://localhost:8081 (admin/admin)"
echo "  2. Access the backend API at http://localhost:8000/docs"
echo "  3. Access the frontend at http://localhost:3000"
echo ""
print_status "To stop the services: docker compose down"
echo "To view logs: docker compose logs -f"