# Disable email verification in Keycloak (SMTP not configured)
$tokenBody = @{
    client_id  = "admin-cli"
    username   = "admin"
    password   = "admin123"
    grant_type = "password"
}
$token = (Invoke-RestMethod `
    -Uri "http://localhost:8080/realms/master/protocol/openid-connect/token" `
    -Method Post -Body $tokenBody -ContentType "application/x-www-form-urlencoded").access_token

$headers = @{
    Authorization  = "Bearer $token"
    "Content-Type" = "application/json"
}

$body = @{
    verifyEmail          = $false
    registrationAllowed  = $true
    loginWithEmailAllowed = $true
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://localhost:8080/admin/realms/ai-platform" `
    -Method PUT -Headers $headers -Body $body

Write-Host "Email verification disabled (SMTP not configured)" -ForegroundColor Green
Write-Host "Users can log in immediately after signup without email verification" -ForegroundColor Cyan
