# AI Platform - Comprehensive Setup and Deployment Guide

This document outlines the complete setup for the AI Platform, covering all aspects of configuration, default data seeding, and deployment procedures.

## Overview

The AI Platform is designed with a comprehensive initialization system that handles:
- Role-menu access and permissions
- Default master table value seeding
- Other table insertions required before application start
- Complete default data population for a fresh start

## Components

### 1. Comprehensive Setup Script
The `backend/setup_comprehensive.py` script handles all initial seeding and configuration:

- **Master Roles**: Creates 4 system roles (platform_admin, consumer_admin, workspace_admin, workspace_user)
- **Master Permissions**: Seeds 31 permission entries with proper access controls
- **Menu System**: Sets up 14 menu items across 5 categories
- **Themes & Layouts**: Creates 9 theme variants and 6 layout variants
- **Builders**: Initializes 3 builder types (Report, Analyst, Domain Expert)
- **Default Workspace**: Creates the platform workspace with proper configurations
- **Role Mappings**: Establishes both permission and menu access controls per role

### 2. Docker Orchestration
The `docker-compose.yml` file orchestrates all required services:

- **PostgreSQL**: Primary database with persistent storage
- **Redis**: Cache and session management
- **Keycloak**: Identity and access management
- **Backend**: Main application with automatic seeding
- **Frontend**: Optional web interface

### 3. Deployment Scripts
Two deployment scripts are provided:

- **deploy.sh**: Unix/Linux/Mac deployment script
- **deploy.bat**: Windows deployment script

Both scripts handle:
- Prerequisites checking
- Configuration file generation
- Service orchestration
- Health checks and readiness verification

## Seeded Data Structure

### Master Roles (Hierarchy Levels)
| Role | Level | Description |
|------|-------|-------------|
| platform_admin | 1 | Super administrator with all permissions |
| consumer_admin | 2 | Consumer-level administrator |
| workspace_admin | 3 | Workspace-level administrator |
| workspace_user | 4 | Regular workspace user |

### Permissions by Role
- **platform_admin**: All 31 permissions
- **consumer_admin**: 26 permissions (most system access)
- **workspace_admin**: 24 permissions (workspace management)
- **workspace_user**: 10 permissions (basic access)

### Menu Categories
1. **Home**: Dashboard access
2. **Studio**: Agent and template management
3. **Developer**: Database and API configuration
4. **Administration**: User and workspace management
5. **Profile**: Personal settings and theme management

## Deployment Process

### Prerequisites
- Docker Desktop (with WSL2 on Windows)
- Docker Compose v2+

### Quick Start
```bash
# On Windows
.\deploy.bat

# On Unix/Linux/Mac
chmod +x deploy.sh
./deploy.sh
```

### Manual Deployment
```bash
# 1. Build services
docker compose build

# 2. Start services
docker compose up -d

# 3. Monitor startup
docker compose logs -f
```

## Fresh Database Reset

To completely reset the system:
```bash
# Stop services
docker compose down

# Remove volumes (this deletes all data)
docker volume prune

# Restart deployment
./deploy.sh  # or deploy.bat on Windows
```

## Configuration Files

### Keycloak Realm
The `keycloak-realm.json` file defines:
- 4 predefined roles matching the application roles
- 2 clients (backend and frontend)
- Proper OAuth2/OpenID Connect configurations

### Database Initialization
The `init.sql` file creates:
- Keycloak database and user
- Required PostgreSQL extensions

### Environment Variables
Configuration is managed through:
- `.env` file for secrets
- Docker Compose environment section
- Application settings in `backend/config.py`

## Service Endpoints

After successful deployment:

| Service | URL | Credentials |
|---------|-----|-------------|
| Keycloak Admin | http://localhost:8081 | admin/admin |
| Backend API | http://localhost:8000 | OAuth2 protected |
| Backend Docs | http://localhost:8000/docs | Swagger UI |
| Frontend | http://localhost:3000 | User authentication |

## Automatic Seeding Process

On application startup, the following occurs automatically:

1. **Database Initialization**: Tables are created if they don't exist
2. **Migration Checks**: Any pending migrations are applied
3. **Data Seeding**: Default roles, permissions, and configurations are populated
4. **Menu Setup**: Dynamic menu system is configured with proper access controls
5. **Builder Registration**: Available builder engines are registered

The seeding process is **idempotent**, meaning it can run multiple times safely without duplicating data.

## Troubleshooting

### Common Issues
- **Port Conflicts**: Ensure ports 5432, 6379, 8080, 8000, 3000 are free
- **Insufficient Resources**: Ensure Docker has adequate memory (8GB+ recommended)
- **Network Issues**: Check firewall settings for the listed ports

### Verification Commands
```bash
# Check service status
docker compose ps

# View logs
docker compose logs backend
docker compose logs keycloak

# Test API connectivity
curl http://localhost:8000/health
```

## Production Considerations

For production deployment, consider:

- Using environment-specific configuration files
- Implementing proper SSL certificates
- Setting up backup procedures for PostgreSQL
- Configuring monitoring and alerting
- Securing Keycloak credentials properly
- Using production-grade passwords and secrets