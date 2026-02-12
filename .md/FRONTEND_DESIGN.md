# 🎨 FRONTEND UI DESIGN - ChatGPT Style

## 🎯 Design Vision

**Inspiration:** ChatGPT interface + OpenAI Agent Builder  
**Style:** Clean, modern, minimal, dark mode support  
**Layout:** Side navigation + Main content area with top tabs

---

## 📐 Layout Structure

```
┌─────────────────────────────────────────────────────────────┐
│  [Logo]  AI Platform                                   [User]│
├──────────┬──────────────────────────────────────────────────┤
│          │  [My Agents] [Create Agent] [Agent Templates]    │
│  SIDE    ├──────────────────────────────────────────────────┤
│  NAV     │                                                   │
│          │                                                   │
│  • Home  │                                                   │
│  • Agents│           MAIN CONTENT AREA                      │
│  • Temps │        (Swaps based on top tab)                  │
│  • Exec  │                                                   │
│  • Schema│                                                   │
│          │                                                   │
│  ─────── │                                                   │
│          │                                                   │
│  Sessions│                                                   │
│  • Sess1 │                                                   │
│  • Sess2 │                                                   │
│          │                                                   │
└──────────┴──────────────────────────────────────────────────┘
```

---

## 🧩 Component Breakdown

### 1. Side Navigation (Left Panel)

**Width:** 260px (collapsible to 60px)  
**Background:** Dark gray (#1a1a1a) or light (#f7f7f7)

**Sections:**

#### Top Section - Main Navigation
```
┌─────────────────┐
│ 🏠 Dashboard    │
│ 🤖 My Agents    │
│ 📋 Templates    │
│ ▶️  Executions  │
│ 📊 Schema       │
└─────────────────┘
```

#### Bottom Section - Active Sessions
```
┌─────────────────┐
│ SESSIONS        │
│ ─────────────   │
│ • Agent #1      │
│ • Agent #2      │
│ • Template X    │
└─────────────────┘
```

**Features:**
- Hover effects
- Active state highlighting
- Session management (create, delete)
- Collapsible sidebar

---

### 2. Top Navigation Tabs (Main Area)

**Height:** 48px  
**Style:** Underline tabs (like ChatGPT)

```
┌──────────────────────────────────────────────────────┐
│  My Agents  |  Create Agent  |  Agent Templates      │
│  ──────────                                           │
└──────────────────────────────────────────────────────┘
```

**Behavior:**
- Only one tab active at a time
- Smooth transitions between tabs
- Tab state persists in URL (e.g., `/agents?tab=my-agents`)

---

### 3. Tab Content Areas

#### Tab 1: My Agents

**Layout:** Grid or List view (toggle button)

**Grid View:**
```
┌────────────┐  ┌────────────┐  ┌────────────┐
│ 📊 Agent 1 │  │ 📈 Agent 2 │  │ 🔍 Agent 3 │
│            │  │            │  │            │
│ Sales Rpt  │  │ Inventory  │  │ Fraud Det  │
│ Report     │  │ Analysis   │  │ Analysis   │
│            │  │            │  │            │
│ Last run:  │  │ Last run:  │  │ Last run:  │
│ 2h ago     │  │ 5h ago     │  │ 1d ago     │
└────────────┘  └────────────┘  └────────────┘
```

**List View:**
```
┌──────────────────────────────────────────────────────┐
│ 📊 Sales Report Agent                    [Run] [⋮]  │
│    Report • Last run: 2h ago • Active               │
├──────────────────────────────────────────────────────┤
│ 📈 Inventory Analysis                    [Run] [⋮]  │
│    Analysis • Last run: 5h ago • Active             │
└──────────────────────────────────────────────────────┘
```

**On Click:** Opens split view (50/50):

```
┌───────────────────────┬───────────────────────┐
│  CHAT INTERFACE       │  WORKFLOW GRAPH       │
│                       │                       │
│  User: Run report     │  ┌─────────────┐     │
│  Agent: Running...    │  │ 1. Clarify  │     │
│                       │  └──────┬──────┘     │
│  [Results shown]      │         │            │
│                       │  ┌──────▼──────┐     │
│  User: Change date    │  │ 2. Build SQL│     │
│  Agent: Updated...    │  └──────┬──────┘     │
│                       │         │            │
│  [Type message...]    │  ┌──────▼──────┐     │
│                       │  │ 3. Execute  │     │
│                       │  └─────────────┘     │
└───────────────────────┴───────────────────────┘
```

**Features:**
- Search/filter agents
- Sort by: Name, Last Run, Type
- Quick actions: Run, Edit, Delete, Duplicate
- Status indicators: Active, Draft, Archived

---

#### Tab 2: Create Agent

**Layout:** Step-by-step wizard OR conversational chat

**Option A - Wizard:**
```
┌──────────────────────────────────────────────────────┐
│  Step 1 of 4: Choose Starting Point                 │
│                                                      │
│  ○ Start from Template                              │
│  ○ Start from Scratch                               │
│  ○ Clone Existing Agent                             │
│                                                      │
│                          [Cancel]  [Next →]         │
└──────────────────────────────────────────────────────┘
```

**Option B - Conversational (RECOMMENDED):**
```
┌──────────────────────────────────────────────────────┐
│  AI Assistant                                        │
│                                                      │
│  Hi! I'll help you create an agent. What would you  │
│  like to analyze?                                    │
│                                                      │
│  User: I want to track sales performance             │
│                                                      │
│  Great! I found these templates:                     │
│  • Sales Performance Dashboard (Retail)              │
│  • Revenue Analysis (SaaS)                           │
│                                                      │
│  Or I can build a custom agent. Which would you     │
│  prefer?                                             │
│                                                      │
│  [Type your response...]                             │
└──────────────────────────────────────────────────────┘
```

---

#### Tab 3: Agent Templates

**Layout:** Same grid/list as "My Agents"

**Grid View with Filters:**
```
┌─────────────────────────────────────────────────────┐
│  Industry: [All ▼]  Category: [All ▼]  [🔍 Search] │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐   │
│  │ 📊 Sales   │  │ 📈 Invntry │  │ 🔍 Fraud   │   │
│  │ Dashboard  │  │ Monitor    │  │ Detector   │   │
│  │            │  │            │  │            │   │
│  │ Retail     │  │ Retail     │  │ Fintech    │   │
│  │ [Use]      │  │ [Use]      │  │ [Use]      │   │
│  └────────────┘  └────────────┘  └────────────┘   │
└─────────────────────────────────────────────────────┘
```

**On Click:** Opens template detail + clone interface:

```
┌───────────────────────┬───────────────────────┐
│  TEMPLATE DETAILS     │  CUSTOMIZATION        │
│                       │                       │
│  Sales Dashboard      │  Let's customize this │
│  Retail / E-commerce  │  template for you.    │
│                       │                       │
│  📊 What it does:     │  User: Change date    │
│  Tracks sales, rev,   │  range to 90 days     │
│  orders, trends       │                       │
│                       │  Agent: Updated! The  │
│  📋 Required:         │  query now looks at   │
│  • orders table       │  last 90 days...      │
│  • products table     │                       │
│  • customers table    │  [Preview Results]    │
│                       │                       │
│  [Use Template]       │  [Type message...]    │
└───────────────────────┴───────────────────────┘
```

---

## 🎨 Design System

### Colors (Dark Mode)
```css
--bg-primary: #1a1a1a
--bg-secondary: #2d2d2d
--bg-tertiary: #3a3a3a
--text-primary: #ececec
--text-secondary: #b4b4b4
--accent: #10a37f (ChatGPT green)
--border: #4d4d4d
```

### Colors (Light Mode)
```css
--bg-primary: #ffffff
--bg-secondary: #f7f7f7
--bg-tertiary: #ececec
--text-primary: #1a1a1a
--text-secondary: #6e6e6e
--accent: #10a37f
--border: #d1d1d1
```

### Typography
```css
--font-family: 'Inter', -apple-system, sans-serif
--font-size-sm: 0.875rem
--font-size-base: 1rem
--font-size-lg: 1.125rem
--font-size-xl: 1.5rem
```

### Spacing
```css
--spacing-xs: 0.5rem
--spacing-sm: 0.75rem
--spacing-md: 1rem
--spacing-lg: 1.5rem
--spacing-xl: 2rem
```

---

## 🛠️ Tech Stack

### Core
- **React 18** with TypeScript
- **Vite** for build tooling
- **React Router** for navigation

### UI Components
- **Tailwind CSS 4** for styling
- **Headless UI** for accessible components
- **Lucide React** for icons
- **Recharts** for visualizations

### State Management
- **TanStack Query** for server state
- **Zustand** for client state (sidebar, theme, etc.)

### Chat Interface
- **React Markdown** for message rendering
- **Syntax Highlighter** for code blocks

---

## 📁 File Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── layout/
│   │   │   ├── Sidebar.tsx
│   │   │   ├── TopNav.tsx
│   │   │   └── MainLayout.tsx
│   │   ├── agents/
│   │   │   ├── AgentGrid.tsx
│   │   │   ├── AgentList.tsx
│   │   │   ├── AgentCard.tsx
│   │   │   └── AgentSplitView.tsx
│   │   ├── templates/
│   │   │   ├── TemplateGrid.tsx
│   │   │   ├── TemplateCard.tsx
│   │   │   └── TemplateDetail.tsx
│   │   ├── chat/
│   │   │   ├── ChatInterface.tsx
│   │   │   ├── MessageList.tsx
│   │   │   └── MessageInput.tsx
│   │   └── workflow/
│   │       ├── WorkflowGraph.tsx
│   │       └── WorkflowNode.tsx
│   ├── pages/
│   │   ├── Dashboard.tsx
│   │   ├── Agents.tsx
│   │   ├── Templates.tsx
│   │   └── CreateAgent.tsx
│   ├── hooks/
│   │   ├── useAgents.ts
│   │   ├── useTemplates.ts
│   │   └── useChat.ts
│   ├── lib/
│   │   ├── api.ts
│   │   └── utils.ts
│   └── App.tsx
├── public/
├── index.html
├── package.json
├── tailwind.config.js
├── tsconfig.json
└── vite.config.ts
```

---

## 🚀 Implementation Plan

### Phase 1: Foundation (Day 1)
- ✅ Setup Vite + React + TypeScript
- ✅ Install dependencies (Tailwind, Router, etc.)
- ✅ Create basic layout (Sidebar + Main area)
- ✅ Implement theme switching (dark/light)

### Phase 2: Navigation (Day 2)
- ✅ Build Sidebar component
- ✅ Build Top Tab navigation
- ✅ Setup routing
- ✅ Session management in sidebar

### Phase 3: My Agents Tab (Day 3)
- ✅ Agent grid/list view
- ✅ Agent card component
- ✅ Split view (Chat + Workflow)
- ✅ Chat interface
- ✅ Workflow graph visualization

### Phase 4: Templates Tab (Day 4)
- ✅ Template grid with filters
- ✅ Template detail view
- ✅ Clone/customization interface
- ✅ Integration with backend API

### Phase 5: Create Agent Tab (Day 5)
- ✅ Conversational agent creation
- ✅ Template selection flow
- ✅ Custom agent builder

### Phase 6: Polish & Testing (Days 6-7)
- ✅ Animations and transitions
- ✅ Error handling
- ✅ Loading states
- ✅ Responsive design
- ✅ E2E testing

---

## 🎯 Key Features

### 1. Split View (Chat + Workflow)
- **50/50 split** (resizable)
- **Chat on left:** Message history, input
- **Workflow on right:** Visual graph of agent steps
- **Synchronized:** Graph updates as chat progresses

### 2. Template Cloning
- **Click template** → Opens detail view
- **Chat interface** to customize
- **Live preview** of changes
- **Confirm** → Creates agent

### 3. Session Management
- **Sidebar shows active sessions**
- **Click session** → Resume conversation
- **Create new session** → Start fresh
- **Delete session** → Clean up

---

## ✅ Next Steps

1. **Setup frontend project** (Vite + React + TS)
2. **Build layout components** (Sidebar, TopNav)
3. **Implement tab navigation**
4. **Create agent grid/list views**
5. **Build split view with chat + workflow**
6. **Integrate with backend APIs**

---

## 📝 Notes

- **No @openai/apps-sdk-ui** - Building custom components instead
- **ChatGPT-inspired** - Clean, minimal, focused
- **Dark mode first** - With light mode support
- **Responsive** - Works on desktop (primary) and tablet
- **Accessible** - WCAG 2.1 AA compliant

Should I proceed with setting up the frontend project?
