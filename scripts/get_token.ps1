# Get Access Token from Keycloak
# Run this script to get a fresh access token

Write-Host "Getting access token from Keycloak..." -ForegroundColor Cyan

$response = Invoke-RestMethod -Uri "http://localhost:8080/realms/ai-platform/protocol/openid-connect/token" -Method Post -Body @{
    client_id = "backend-client"
    client_secret = "se2j641SeUdDLDOW4r5wFSSBy6bljrXI"
    username = "testadmin"
    password = "Test123!"
    grant_type = "password"
} -ContentType "application/x-www-form-urlencoded"

Write-Host ""
Write-Host "SUCCESS! Access Token Retrieved!" -ForegroundColor Green
Write-Host ""
Write-Host "================================================================" -ForegroundColor Gray
Write-Host "ACCESS TOKEN:" -ForegroundColor Yellow
Write-Host $response.access_token -ForegroundColor White
Write-Host "================================================================" -ForegroundColor Gray
Write-Host ""
Write-Host "Token Type: $($response.token_type)" -ForegroundColor Cyan
Write-Host "Expires In: $($response.expires_in) seconds" -ForegroundColor Cyan
Write-Host ""
Write-Host "Token copied to clipboard!" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Open: http://localhost:8000/docs" -ForegroundColor White
Write-Host "  2. Click 'Authorize' button (top right)" -ForegroundColor White
Write-Host "  3. Paste the token (Ctrl+V)" -ForegroundColor White
Write-Host "  4. Click 'Authorize' then 'Close'" -ForegroundColor White
Write-Host "  5. Test the APIs!" -ForegroundColor White
Write-Host ""

# Copy to clipboard
$response.access_token | Set-Clipboard

# Save token to variable for easy access
$global:TOKEN = $response.access_token

Write-Host "Token saved to `$TOKEN variable for use in other commands" -ForegroundColor Magenta
Write-Host ""
