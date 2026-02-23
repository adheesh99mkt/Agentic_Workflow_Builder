# Configure Keycloak SMTP for ai-platform realm
# Edit the variables below for your email provider

# ── CHANGE THESE ──────────────────────────────────────────────
$SMTP_HOST     = "sandbox.smtp.mailtrap.io"   # or smtp.gmail.com, smtp.office365.com etc.
$SMTP_PORT     = "587"
$SMTP_FROM     = "noreply@yourdomain.com"
$SMTP_FROM_NAME = "AI Platform"
$SMTP_USER     = "your_smtp_username"
$SMTP_PASSWORD = "your_smtp_password"
$SMTP_SSL      = $false   # true for port 465 (SSL), false for port 587 (STARTTLS)
$SMTP_STARTTLS = $true    # true for port 587
# ──────────────────────────────────────────────────────────────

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
    smtpServer = @{
        host            = $SMTP_HOST
        port            = $SMTP_PORT
        from            = $SMTP_FROM
        fromDisplayName = $SMTP_FROM_NAME
        auth            = "true"
        user            = $SMTP_USER
        password        = $SMTP_PASSWORD
        ssl             = if ($SMTP_SSL)      { "true" } else { "false" }
        starttls        = if ($SMTP_STARTTLS) { "true" } else { "false" }
        replyTo         = $SMTP_FROM
        replyToDisplayName = $SMTP_FROM_NAME
    }
    verifyEmail = $true
} | ConvertTo-Json -Depth 5

Invoke-RestMethod `
    -Uri "http://localhost:8080/admin/realms/ai-platform" `
    -Method PUT -Headers $headers -Body $body

Write-Host "SMTP configured successfully!" -ForegroundColor Green
Write-Host "Host: $SMTP_HOST : $SMTP_PORT" -ForegroundColor Cyan
Write-Host "From: $SMTP_FROM" -ForegroundColor Cyan
Write-Host ""
Write-Host "Test it: Keycloak Admin -> ai-platform -> Realm Settings -> Email -> Test connection" -ForegroundColor Yellow
