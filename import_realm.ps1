# Import Keycloak realm
$ErrorActionPreference = "Stop"

# Get admin token
$tokenBody = @{
    client_id = "admin-cli"
    username = "admin"
    password = "admin123"
    grant_type = "password"
}

$tokenResponse = Invoke-RestMethod `
    -Uri "http://localhost:8080/realms/master/protocol/openid-connect/token" `
    -Method Post `
    -Body $tokenBody `
    -ContentType "application/x-www-form-urlencoded"

$token = $tokenResponse.access_token
$headers = @{
    Authorization = "Bearer $token"
    "Content-Type" = "application/json"
}

# Check if realm already exists
try {
    $existing = Invoke-RestMethod -Uri "http://localhost:8080/admin/realms/ai-platform" -Method Get -Headers $headers
    Write-Host "Realm 'ai-platform' already exists!"
} catch {
    # Realm doesn't exist, create it
    $realmJson = Get-Content "C:\sgs-adheesh\Agentic_Workflow_Builder\keycloak\realm.json" -Raw

    try {
        Invoke-RestMethod -Uri "http://localhost:8080/admin/realms" -Method Post -Headers $headers -Body $realmJson
        Write-Host "SUCCESS: Realm 'ai-platform' created!"
    } catch {
        $statusCode = $_.Exception.Response.StatusCode
        Write-Host "Failed to create realm. Status: $statusCode"
        Write-Host $_.Exception.Message
    }
}

# List all realms
Write-Host "`nAll realms:"
$realms = Invoke-RestMethod -Uri "http://localhost:8080/admin/realms" -Method Get -Headers $headers
$realms | ForEach-Object { Write-Host " -" $_.realm }
