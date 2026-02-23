# Apply ai-platform-theme to the ai-platform realm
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
    loginTheme   = "ai-platform-theme"
    accountTheme = "ai-platform-theme"
    emailTheme   = "ai-platform-theme"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://localhost:8080/admin/realms/ai-platform" `
    -Method PUT -Headers $headers -Body $body

Write-Host "Theme 'ai-platform-theme' applied to realm 'ai-platform'" -ForegroundColor Green
Write-Host "Login page: http://localhost:8080/realms/ai-platform/account" -ForegroundColor Cyan
