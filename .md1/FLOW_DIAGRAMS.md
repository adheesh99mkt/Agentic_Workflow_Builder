# 🔐 Authentication Flow Diagrams

## 1. Login Flow (PKCE Authorization Code Flow)

```
┌─────────────┐
│   Browser   │
│  (Frontend) │
└──────┬──────┘
       │
       │ 1. User clicks "Login"
       │
       ▼
┌─────────────────────────────────────────┐
│  Frontend generates PKCE verifier       │
│  - Random string (code_verifier)        │
│  - SHA256 hash (code_challenge)         │
│  - Store verifier in sessionStorage     │
└──────┬──────────────────────────────────┘
       │
       │ 2. Redirect to Keycloak
       │    with code_challenge
       │
       ▼
┌──────────────────┐
│    Keycloak      │
│  Login Page      │
└──────┬───────────┘
       │
       │ 3. User enters credentials
       │
       ▼
┌──────────────────┐
│    Keycloak      │
│  Authenticates   │
└──────┬───────────┘
       │
       │ 4. Redirect back with
       │    authorization code
       │
       ▼
┌─────────────┐
│  /callback  │
│   (Frontend)│
└──────┬──────┘
       │
       │ 5. POST to backend with:
       │    - code
       │    - code_verifier
       │
       ▼
┌──────────────────────────────────────────┐
│  Backend /api/v1/auth/callback           │
│  - Exchanges code for tokens             │
│  - Verifies PKCE (code_verifier)         │
│  - Sets httpOnly cookies                 │
└──────┬───────────────────────────────────┘
       │
       │ 6. Cookies set
       │    - access_token
       │    - refresh_token
       │
       ▼
┌─────────────┐
│  Frontend   │
│  Calls      │
│  /users/me  │
└──────┬──────┘
       │
       │ 7. Cookie automatically sent
       │
       ▼
┌──────────────────────────────────────────┐
│  Backend verifies JWT from cookie        │
│  - Decodes token                         │
│  - Extracts user_id (sub)                │
│  - Looks up user in DB                   │
└──────┬───────────────────────────────────┘
       │
       │ 8. Returns user info
       │
       ▼
┌─────────────┐
│  Frontend   │
│  Logged In  │
└─────────────┘
```

---

## 2. Signup Flow (with Email Verification)

```
┌─────────────┐
│   Browser   │
│  /signup    │
└──────┬──────┘
       │
       │ 1. User fills signup form
       │    - Email
       │    - Password
       │    - Workspace name
       │
       ▼
┌──────────────────────────────────────────┐
│  POST /api/v1/onboarding/signup          │
│                                          │
│  Step 1: Check if workspace exists       │
│  Step 2: Create user in Keycloak         │
│  Step 3: Create workspace in DB             │
│  Step 4: Create user in DB               │
│  Step 5: Send verification email         │
└──────┬───────────────────────────────────┘
       │
       │ 2. User created
       │
       ▼
┌──────────────────┐
│    Keycloak      │
│  - User created  │
│  - Password set  │
│  - Email NOT     │
│    verified yet  │
└──────┬───────────┘
       │
       │ 3. Trigger verification email
       │
       ▼
┌──────────────────────────────────────────┐
│  Email Service                           │
│  keycloak_client.send_verify_email()     │
└──────┬───────────────────────────────────┘
       │
       │ 4. SMTP sends email
       │
       ▼
┌─────────────┐
│  User Email │
│  Inbox      │
└──────┬──────┘
       │
       │ 5. User clicks verification link
       │
       ▼
┌──────────────────┐
│    Keycloak      │
│  Verifies Email  │
│  emailVerified   │
│  = true          │
└──────┬───────────┘
       │
       │ 6. User can now login
       │
       ▼
┌─────────────┐
│  Login Flow │
│  (See above)│
└─────────────┘
```

---

## 3. User Invitation Flow

```
┌─────────────┐
│   Admin     │
│  Dashboard  │
└──────┬──────┘
       │
       │ 1. Admin clicks "Invite User"
       │    - Enter email
       │    - Select role
       │
       ▼
┌──────────────────────────────────────────┐
│  POST /api/v1/users/invite               │
│                                          │
│  Step 1: Check if user exists            │
│  Step 2: Create user in Keycloak         │
│          (NO password set)               │
│  Step 3: Create user in DB               │
│  Step 4: Send invitation email           │
└──────┬───────────────────────────────────┘
       │
       │ 2. User created
       │
       ▼
┌──────────────────┐
│    Keycloak      │
│  - User created  │
│  - NO password   │
│  - Required      │
│    Actions:      │
│    UPDATE_       │
│    PASSWORD      │
│    VERIFY_EMAIL  │
└──────┬───────────┘
       │
       │ 3. Trigger invitation email
       │
       ▼
┌──────────────────────────────────────────┐
│  Email Service                           │
│  keycloak_client.send_update_account()   │
│  - UPDATE_PASSWORD                       │
│  - VERIFY_EMAIL                          │
└──────┬───────────────────────────────────┘
       │
       │ 4. SMTP sends email
       │
       ▼
┌─────────────┐
│  User Email │
│  Inbox      │
└──────┬──────┘
       │
       │ 5. User clicks invitation link
       │
       ▼
┌──────────────────┐
│    Keycloak      │
│  Set Password    │
│  Page            │
└──────┬───────────┘
       │
       │ 6. User sets password
       │
       ▼
┌──────────────────┐
│    Keycloak      │
│  - Password set  │
│  - Email verified│
└──────┬───────────┘
       │
       │ 7. User can now login
       │
       ▼
┌─────────────┐
│  Login Flow │
│  (See above)│
└─────────────┘
```

---

## 4. Request Flow (Authenticated API Call)

```
┌─────────────┐
│   Browser   │
│  (Frontend) │
└──────┬──────┘
       │
       │ 1. Make API request
       │    (Cookie automatically sent)
       │
       ▼
┌──────────────────────────────────────────┐
│  Backend Middleware                      │
│  verify_token()                          │
│                                          │
│  Step 1: Extract token from cookie      │
│  Step 2: Decode JWT (no signature       │
│          verification in dev)            │
│  Step 3: Extract claims:                 │
│          - sub (user_id)                 │
│          - email                         │
│          - roles                         │
└──────┬───────────────────────────────────┘
       │
       │ 2. Token verified
       │
       ▼
┌──────────────────────────────────────────┐
│  get_current_user()                      │
│                                          │
│  Step 1: Query DB for user by            │
│          keycloak_id                     │
│  Step 2: Enhance TokenData with:         │
│          - workspace_id                     │
│          - DB role                       │
└──────┬───────────────────────────────────┘
       │
       │ 3. User context established
       │
       ▼
┌──────────────────────────────────────────┐
│  API Endpoint Handler                    │
│  - Has current_user                      │
│  - Has workspace_id                         │
│  - Can check roles                       │
│  - Can query workspace data                 │
└──────┬───────────────────────────────────┘
       │
       │ 4. Process request
       │
       ▼
┌─────────────┐
│  Response   │
│  to Browser │
└─────────────┘
```

---

## 5. Email Sending Architecture

```
┌──────────────────────────────────────────┐
│  Application Layer                       │
│  - Signup                                │
│  - Invite User                           │
│  - Password Reset                        │
│  - Resend Verification                   │
└──────┬───────────────────────────────────┘
       │
       │ Calls
       │
       ▼
┌──────────────────────────────────────────┐
│  Email Service (email_service.py)        │
│  - send_verification_email()             │
│  - send_invitation_email()               │
│  - send_password_reset_email()           │
│  - resend_verification_email()           │
└──────┬───────────────────────────────────┘
       │
       │ Uses
       │
       ▼
┌──────────────────────────────────────────┐
│  Keycloak Client (keycloak_client.py)    │
│  - admin.send_verify_email()             │
│  - admin.send_update_account()           │
└──────┬───────────────────────────────────┘
       │
       │ Calls
       │
       ▼
┌──────────────────────────────────────────┐
│  Keycloak Server                         │
│  - Generates email from template         │
│  - Includes magic link                   │
└──────┬───────────────────────────────────┘
       │
       │ Sends via
       │
       ▼
┌──────────────────────────────────────────┐
│  SMTP Server                             │
│  - Gmail                                 │
│  - SendGrid                              │
│  - AWS SES                               │
│  - Mailgun                               │
└──────┬───────────────────────────────────┘
       │
       │ Delivers to
       │
       ▼
┌─────────────┐
│  User Email │
│  Inbox      │
└─────────────┘
```

---

## 6. Token Storage & Security

```
┌─────────────────────────────────────────┐
│  PKCE Flow (Recommended - Implemented)  │
│                                         │
│  Frontend:                              │
│  - Generates code_verifier (random)     │
│  - Stores in sessionStorage             │
│  - Sends code_challenge to Keycloak     │
│                                         │
│  Backend:                               │
│  - Exchanges code + verifier for tokens │
│  - Sets httpOnly cookies:               │
│    • access_token (5 min)               │
│    • refresh_token (30 min)             │
│                                         │
│  Security:                              │
│  ✅ Tokens not accessible to JS         │
│  ✅ CSRF protection via SameSite        │
│  ✅ PKCE prevents code interception     │
│  ✅ Short-lived access tokens           │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  Direct Password Grant (Not Recommended)│
│                                         │
│  Frontend:                              │
│  - Sends username + password directly   │
│  - Receives tokens in response          │
│  - Stores in localStorage               │
│                                         │
│  Security Issues:                       │
│  ❌ Tokens accessible to JS (XSS risk)  │
│  ❌ Password exposed to frontend        │
│  ❌ No PKCE protection                  │
│  ⚠️  Only use for internal tools        │
└─────────────────────────────────────────┘
```

---

## 7. Multi-Workspace Architecture

```
┌─────────────┐
│   Request   │
│  (with JWT) │
└──────┬──────┘
       │
       │ 1. Extract workspace_id from:
       │    - JWT claims (if present)
       │    - X-Workspace-ID header
       │    - User's DB record
       │
       ▼
┌──────────────────────────────────────────┐
│  Middleware: get_current_user()          │
│  - Verifies JWT                          │
│  - Looks up user in DB                   │
│  - Extracts workspace_id                    │
└──────┬───────────────────────────────────┘
       │
       │ 2. Set workspace context
       │
       ▼
┌──────────────────────────────────────────┐
│  Database: set_workspace_context()          │
│  SET app.current_workspace_id = 'xxx'       │
└──────┬───────────────────────────────────┘
       │
       │ 3. All queries filtered by workspace
       │
       ▼
┌──────────────────────────────────────────┐
│  Row Level Security (RLS)                │
│  - Automatically filters by workspace_id    │
│  - Users can only see their workspace data  │
└──────┬───────────────────────────────────┘
       │
       │ 4. Return workspace-specific data
       │
       ▼
┌─────────────┐
│  Response   │
└─────────────┘
```

---

## Key Security Features

### ✅ Implemented
- PKCE (Proof Key for Code Exchange)
- httpOnly cookies (XSS protection)
- SameSite cookies (CSRF protection)
- Short-lived access tokens (5 min)
- Refresh token rotation
- Row-level security (multi-workspace isolation)
- Email verification required
- Password complexity requirements (Keycloak)

### ⚠️ Development Mode
- JWT signature verification disabled (for speed)
- Cookies not marked `secure` (no HTTPS required)
- CORS allows all origins

### 🔒 Production Requirements
- Enable JWT signature verification
- Set `secure=True` for cookies (HTTPS only)
- Restrict CORS to specific origins
- Enable rate limiting
- Set up monitoring and alerts
- Use production SMTP service
- Backup Keycloak database regularly
