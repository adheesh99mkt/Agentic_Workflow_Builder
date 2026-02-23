# Check what's in the current ai-platform realm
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
$headers = @{ Authorization = "Bearer $token" }

Write-Host "=== CLIENTS in ai-platform realm ===" -ForegroundColor Cyan
$clients = Invoke-RestMethod -Uri "http://localhost:8080/admin/realms/ai-platform/clients" -Method Get -Headers $headers
$clients | ForEach-Object { Write-Host ("  " + $_.clientId + " | public=" + $_.publicClient + " | enabled=" + $_.enabled) }

Write-Host "`n=== USERS in ai-platform realm ===" -ForegroundColor Cyan
$users = Invoke-RestMethod -Uri "http://localhost:8080/admin/realms/ai-platform/users" -Method Get -Headers $headers
if ($users.Count -eq 0) {
    Write-Host "  (no users)"
} else {
    $users | ForEach-Object { Write-Host ("  " + $_.username + " | " + $_.email + " | enabled=" + $_.enabled) }
}

Write-Host "`n=== ROLES in ai-platform realm ===" -ForegroundColor Cyan
$roles = Invoke-RestMethod -Uri "http://localhost:8080/admin/realms/ai-platform/roles" -Method Get -Headers $headers
$roles | ForEach-Object { Write-Host ("  " + $_.name) }
