# 🧪 AI Agent Builder: Comprehensive Test Plan

This document outlines the end-to-end testing strategy for the **AI Agentic Workflow Builder**. It covers onboarding, security, data mapping, and the core AI agent creation journey.

---

## 🏗️ Phase 1: Onboarding & Workspace Setup
**Objective**: Ensure new users can successfully register, create a workspace (workspace), and reach the dashboard.

| Test Case | Steps | Expected Result |
| :--- | :--- | :--- |
| **New User Signup** | 1. Access `/login`. <br> 2. Complete Keycloak registration. | User is authenticated and redirected to `/onboarding`. |
| **Workspace Creation** | 1. Enter Workspace Name (e.g., "Acme Corp"). <br> 2. Enter Workspace Slug (e.g., "acme"). <br> 3. Click "Complete Setup". | 1. Workspace is created in DB. <br> 2. User record is linked to Workspace. <br> 3. UI redirects to Dashboard immediately. |
| **Duplicate Slug Prevention** | 1. Attempt to create a workspace with an existing slug (e.g., "acme"). | Error message: "Workspace name (slug) already taken". |

---

## 📊 Phase 2: Data Schema & Introspection
**Objective**: Verify the "Map" of the database is correctly captured for the AI.

| Test Case | Steps | Expected Result |
| :--- | :--- | :--- |
| **Auto-Scan (Local DB)** | 1. Navigate to "Data Schema" page. <br> 2. Enter Local DB config (Host: `localhost`, DB: `ai_platform`). <br> 3. Click "Scan Database Now". | Table list populates with `users`, `workspaces`, `agents` etc. |
| **Manual Schema Import** | 1. Click "Manual Import". <br> 2. Paste the SQL-generated JSON metadata. <br> 3. Save. | Schema is updated without a network connection. Version increments to `v2`. |
| **RDS Timeout Recovery** | 1. Attempt to scan a powered-off RDS instance. | Error message shows: "Connection timed out after 30s. Ensure your IP is whitelisted..." |

---

## 🤖 Phase 3: AI Agent Creation (Core Feature)
**Objective**: Test the "Chief Architect" logic that converts language into a functional agent blueprint.

### 1. Natural Language Creation (Scratch)
*   **Prompt**: "Create an agent that finds the top 5 users who created the most agents in the last 30 days."
*   **Steps**: 
    1. Navigate to `/agents/create`.
    2. Select "Report Engine".
    3. Enter the prompt.
*   **Expectation**:
    - AI extracts Intent (Entities: `users`, `agents`).
    - AI generates SQL `SELECT u.email, COUNT(a.id) ...`.
    - AI suggests a **Bar Chart** or **Table**.

### 2. Template-Based Creation (Industry Standards)
*   **Steps**:
    1. Navigate to "Templates" gallery.
    2. Pick "Sales Summary Report".
    3. Click "Use Template".
*   **Expectation**:
    - UI opens the "Refinement Chat" pre-filled with template logic.
    - User can ask "Add a filter for revenue > 1000".
    - AI updates the blueprint live.

---

## ⚡ Phase 4: Agent Execution & Visualization
**Objective**: Verify the generated "Blueprint" actually runs and shows data.

| Test Case | Steps | Expected Result |
| :--- | :--- | :--- |
| **Run Report Agent** | 1. Click "Run" on a Report Agent. | Data table appears with correctly formatted columns. |
| **Visualization Check** | 1. View an Agent with "Line Chart" defined. | A beautiful ReCharts line chart renders. |
| **Execution Logs** | 1. Check "Execution History". | Logs show `pending` -> `running` -> `completed` with row counts. |

---

## 🔐 Phase 5: RBAC & Security
**Objective**: Ensure multi-workspace isolation and role limits.

| Test Case | Steps | Expected Result |
| :--- | :--- | :--- |
| **Cross-Workspace Leakage** | 1. Try to access `/api/v1/agents/{id}` from a different workspace. | Backend returns `404 Not Found` (RLS enforced). |
| **Admin Route Check** | 1. Log in as `workspace_viewer`. <br> 2. Try to access `/workspaces` or `/roles`. | User is redirected to Dashboard (Protected Route). |
| **Delete Permission**| 1. `workspace_user` tries to delete an agent. | Button is hidden or API returns `403 Forbidden`. |

---

## 🛠️ Debugging & Tools
*   **Backend Logs**: Watch for `Introspecting database...` or `Executing SQL...`.
*   **Database Check**: Run `SELECT * FROM agents;` to see the JSON blueprints.
*   **Keycloak**: Check User Attributes for `workspace_id` mapping.

---
*Created by Antigravity AI for Agentic Workflow Builder*
