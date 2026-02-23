# Full realm setup for ai-platform
# Reconstructs clients, roles, and admin user from app configuration

$ErrorActionPreference = "Stop"

Write-Host "=== Setting up ai-platform realm ===" -ForegroundColor Green

# Get admin token
$tokenBody = @{
    client_id = "admin-cli"
    username = "admin"
    password = "admin123"
    grant_type = "password"
}
$tokenResponse = Invoke-RestMethod `
    -Uri "http://localhost:8080/realms/master/protocol/openid-connect/token" `
    -Method Post -Body $tokenBody -ContentType "application/x-www-form-urlencoded"

$token = $tokenResponse.access_token
$h = @{ Authorization = "Bearer $token"; "Content-Type" = "application/json" }
$baseUrl = "http://localhost:8080/admin/realms/ai-platform"

function Invoke-KC {
    param($Uri, $Method = "GET", $Body = $null)
    try {
        if ($Body) {
            return Invoke-RestMethod -Uri $Uri -Method $Method -Headers $h -Body ($Body | ConvertTo-Json -Depth 10)
        } else {
            return Invoke-RestMethod -Uri $Uri -Method $Method -Headers $h
        }
    } catch {
        $code = $_.Exception.Response.StatusCode.value__
        if ($code -eq 409) {
            Write-Host "  (already exists, skipping)" -ForegroundColor Yellow
        } else {
            Write-Host "  ERROR $code`: $($_.Exception.Message)" -ForegroundColor Red
        }
        return $null
    }
}

# ──────────────────────────────────────────────────────────────
# 1. Create realm roles
# ──────────────────────────────────────────────────────────────
Write-Host "`n[1] Creating realm roles..." -ForegroundColor Cyan
$roles = @(
    @{ name = "platform_admin";    description = "Platform Administrator - Full access to all workspaces" },
    @{ name = "consumer_admin";    description = "Consumer Administrator - Manages consumer workspace" },
    @{ name = "workspace_admin";   description = "Workspace Administrator - Manages individual workspace" },
    @{ name = "workspace_user";    description = "Workspace User - Basic access within workspace" },
    @{ name = "workspace_analyst"; description = "Workspace Analyst - Data analysis access" },
    @{ name = "workspace_viewer";  description = "Workspace Viewer - Read-only access" }
)
foreach ($role in $roles) {
    Write-Host "  Creating role: $($role.name)"
    Invoke-KC -Uri "$baseUrl/roles" -Method POST -Body $role
}

# ──────────────────────────────────────────────────────────────
# 2. Create frontend-client (public, PKCE)
# ──────────────────────────────────────────────────────────────
Write-Host "`n[2] Creating frontend-client..." -ForegroundColor Cyan
$frontendClient = @{
    clientId                  = "frontend-client"
    name                      = "Frontend Client"
    description               = "React frontend application"
    enabled                   = $true
    publicClient              = $true
    standardFlowEnabled       = $true
    implicitFlowEnabled       = $false
    directAccessGrantsEnabled = $true
    serviceAccountsEnabled    = $false
    protocol                  = "openid-connect"
    redirectUris              = @(
        "http://localhost:3000/*",
        "http://localhost:5173/*",
        "http://localhost:4173/*"
    )
    webOrigins                = @(
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:4173"
    )
    attributes                = @{
        "pkce.code.challenge.method" = "S256"
    }
    defaultClientScopes       = @("openid", "profile", "email", "roles")
}
Invoke-KC -Uri "$baseUrl/clients" -Method POST -Body $frontendClient
Write-Host "  frontend-client created" -ForegroundColor Green

# ──────────────────────────────────────────────────────────────
# 3. Create backend-client (confidential)
# ──────────────────────────────────────────────────────────────
Write-Host "`n[3] Creating backend-client..." -ForegroundColor Cyan
$backendClient = @{
    clientId                  = "backend-client"
    name                      = "Backend Client"
    description               = "FastAPI backend application"
    enabled                   = $true
    publicClient              = $false
    secret                    = "se2j641SeUdDLDOW4r5wFSSBy6bljrXI"
    standardFlowEnabled       = $true
    directAccessGrantsEnabled = $true
    serviceAccountsEnabled    = $true
    protocol                  = "openid-connect"
    redirectUris              = @("http://localhost:8000/*")
    webOrigins                = @("http://localhost:8000")
    defaultClientScopes       = @("openid", "profile", "email", "roles")
}
Invoke-KC -Uri "$baseUrl/clients" -Method POST -Body $backendClient
Write-Host "  backend-client created" -ForegroundColor Green

# ──────────────────────────────────────────────────────────────
# 4. Create default platform admin user
# ──────────────────────────────────────────────────────────────
Write-Host "`n[4] Creating platform admin user..." -ForegroundColor Cyan
$adminUser = @{
    username      = "admin@platform.com"
    email         = "admin@platform.com"
    firstName     = "Platform"
    lastName      = "Admin"
    enabled       = $true
    emailVerified = $true
    credentials   = @(@{
        type      = "password"
        value     = "admin123"
        temporary = $false
    })
}
Invoke-KC -Uri "$baseUrl/users" -Method POST -Body $adminUser

# Assign platform_admin role to the user
$user = (Invoke-KC -Uri "$baseUrl/users?username=admin@platform.com" -Method GET)[0]
$roleObj = Invoke-KC -Uri "$baseUrl/roles/platform_admin" -Method GET
if ($user -and $roleObj) {
    Invoke-KC -Uri "$baseUrl/users/$($user.id)/role-mappings/realm" -Method POST -Body @($roleObj)
    Write-Host "  platform_admin role assigned to admin@platform.com" -ForegroundColor Green
}

# ──────────────────────────────────────────────────────────────
# 5. Update realm settings (token lifespans, login settings)
# ──────────────────────────────────────────────────────────────
Write-Host "`n[5] Updating realm settings..." -ForegroundColor Cyan
$realmSettings = @{
    accessTokenLifespan             = 1800
    ssoSessionIdleTimeout           = 1800
    ssoSessionMaxLifespan           = 36000
    registrationAllowed             = $true
    registrationEmailAsUsername     = $true
    loginWithEmailAllowed           = $true
    duplicateEmailsAllowed          = $false
    verifyEmail                     = $false
    resetPasswordAllowed            = $true
}
Invoke-KC -Uri "$baseUrl" -Method PUT -Body $realmSettings
Write-Host "  Realm settings updated" -ForegroundColor Green

# ──────────────────────────────────────────────────────────────
# Final summary
# ──────────────────────────────────────────────────────────────
Write-Host "`n=== SETUP COMPLETE ===" -ForegroundColor Green
Write-Host ""
Write-Host "Realm:    ai-platform"
Write-Host "Clients:  frontend-client (public), backend-client (confidential)"
Write-Host "Secret:   se2j641SeUdDLDOW4r5wFSSBy6bljrXI"
Write-Host "Roles:    platform_admin, consumer_admin, workspace_admin, workspace_user, workspace_analyst, workspace_viewer"
Write-Host "Admin:    admin@platform.com / admin123 (platform_admin role)"
Write-Host ""
Write-Host "Keycloak Admin UI: http://localhost:8080  (admin / admin123)"
