# Frontend Setup Guide - OpenAI Apps SDK UIheg3

## 🎯 Perfect Solution: @openai/apps-sdk-ui

here not only chatgpt appearance just explore the library package.

OpenAI's official UI package is **perfect** for our AI Platform because:
- ✅ Built specifically for ChatGPT applications
- ✅ Pre-built React components (accessible, beautiful)
- ✅ Tailwind 4 integration with design tokens
- ✅ Can render directly in ChatGPT conversations
- ✅ Official OpenAI support and examples

---

## 📦 Installation

```bash
cd frontend

# Install OpenAI Apps SDK UI
npm install @openai/apps-sdk-ui

# Install peer dependencies
npm install react@18 react-dom@18
npm install tailwindcss@4

# Install additional utilities
npm install @tanstack/react-query axios
npm install react-router-dom
```

---

## 🏗️ Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── agents/
│   │   │   ├── AgentList.tsx
│   │   │   ├── AgentCard.tsx
│   │   │   ├── CreateAgentWizard.tsx
│   │   │   └── AgentTemplateSelector.tsx
│   │   ├── executions/
│   │   │   ├── ExecutionList.tsx
│   │   │   ├── ExecutionResults.tsx
│   │   │   └── DataVisualization.tsx
│   │   ├── layout/
│   │   │   ├── Header.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── MainLayout.tsx
│   │   └── shared/
│   │       ├── Button.tsx (from @openai/apps-sdk-ui)
│   │       ├── Card.tsx (from @openai/apps-sdk-ui)
│   │       └── Table.tsx (from @openai/apps-sdk-ui)
│   ├── pages/
│   │   ├── Dashboard.tsx
│   │   ├── Agents.tsx
│   │   ├── Templates.tsx
│   │   └── Executions.tsx
│   ├── services/
│   │   └── api.ts
│   ├── hooks/
│   │   ├── useAgents.ts
│   │   ├── useTemplates.ts
│   │   └── useExecutions.ts
│   ├── App.tsx
│   └── main.tsx
├── tailwind.config.js
├── package.json
└── vite.config.ts
```

---

## 🎨 Tailwind Configuration

**tailwind.config.js:**
```javascript
import { tailwindPreset } from '@openai/apps-sdk-ui/tailwind';

export default {
  presets: [tailwindPreset],
  content: [
    './index.html',
    './src/**/*.{js,ts,jsx,tsx}',
    './node_modules/@openai/apps-sdk-ui/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      // Add custom theme extensions
    },
  },
  plugins: [],
};
```

---

## 🚀 Quick Start Components

### 1. Agent List Component

**src/components/agents/AgentList.tsx:**
```typescript
import { Card, Button, Badge } from '@openai/apps-sdk-ui';
import { useAgents } from '../../hooks/useAgents';

export function AgentList() {
  const { agents, isLoading } = useAgents();

  if (isLoading) return <div>Loading...</div>;

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {agents.map((agent) => (
        <Card key={agent.id} className="p-4">
          <div className="flex justify-between items-start mb-2">
            <h3 className="font-semibold">{agent.name}</h3>
            <Badge variant={agent.status === 'active' ? 'success' : 'default'}>
              {agent.status}
            </Badge>
          </div>
          <p className="text-sm text-gray-600 mb-4">{agent.description}</p>
          <Button variant="primary" size="sm">
            Execute Agent
          </Button>
        </Card>
      ))}
    </div>
  );
}
```

### 2. Template Selector Component

**src/components/agents/AgentTemplateSelector.tsx:**
```typescript
import { Card, Button, Badge } from '@openai/apps-sdk-ui';
import { useTemplates } from '../../hooks/useTemplates';

export function AgentTemplateSelector({ onSelect }) {
  const { templates, categories } = useTemplates();

  return (
    <div>
      <h2 className="text-2xl font-bold mb-4">Choose a Template</h2>
      
      {/* Category filters */}
      <div className="flex gap-2 mb-6">
        {categories.map((cat) => (
          <Badge key={cat} variant="outline">
            {cat}
          </Badge>
        ))}
      </div>

      {/* Template grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {templates.map((template) => (
          <Card key={template.id} className="p-4 hover:shadow-lg transition">
            <div className="flex justify-between items-start mb-2">
              <h3 className="font-semibold">{template.name}</h3>
              <Badge>{template.engine_type}</Badge>
            </div>
            <p className="text-sm text-gray-600 mb-4">
              {template.description}
            </p>
            <div className="flex gap-2">
              {template.tags.map((tag) => (
                <Badge key={tag} variant="secondary" size="sm">
                  {tag}
                </Badge>
              ))}
            </div>
            <Button 
              variant="primary" 
              className="mt-4 w-full"
              onClick={() => onSelect(template)}
            >
              Use Template
            </Button>
          </Card>
        ))}
      </div>
    </div>
  );
}
```

### 3. Execution Results Component

**src/components/executions/ExecutionResults.tsx:**
```typescript
import { Card, Table, Badge } from '@openai/apps-sdk-ui';

export function ExecutionResults({ execution }) {
  const { data, insights, risk_score } = execution;

  return (
    <div className="space-y-6">
      {/* Summary Card */}
      <Card className="p-6">
        <h2 className="text-xl font-bold mb-4">Execution Summary</h2>
        <div className="grid grid-cols-3 gap-4">
          <div>
            <p className="text-sm text-gray-600">Status</p>
            <Badge variant="success">Success</Badge>
          </div>
          <div>
            <p className="text-sm text-gray-600">Rows</p>
            <p className="text-2xl font-bold">{data.row_count}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Execution Time</p>
            <p className="text-2xl font-bold">{data.execution_time_ms}ms</p>
          </div>
        </div>
      </Card>

      {/* Insights (for Analysis agents) */}
      {insights && (
        <Card className="p-6">
          <h3 className="text-lg font-semibold mb-4">Insights</h3>
          <ul className="space-y-2">
            {insights.map((insight, i) => (
              <li key={i} className="flex items-start gap-2">
                <span className="text-blue-500">•</span>
                <span>{insight}</span>
              </li>
            ))}
          </ul>
        </Card>
      )}

      {/* Risk Score (for Analysis agents) */}
      {risk_score && (
        <Card className="p-6">
          <h3 className="text-lg font-semibold mb-4">Risk Assessment</h3>
          <div className="flex items-center gap-4">
            <div className="text-4xl font-bold">{risk_score.score}</div>
            <Badge 
              variant={
                risk_score.level === 'high' ? 'danger' : 
                risk_score.level === 'medium' ? 'warning' : 
                'success'
              }
            >
              {risk_score.level} Risk
            </Badge>
          </div>
        </Card>
      )}

      {/* Data Table */}
      <Card className="p-6">
        <h3 className="text-lg font-semibold mb-4">Results</h3>
        <Table>
          <Table.Header>
            <Table.Row>
              {data.columns.map((col) => (
                <Table.HeaderCell key={col}>{col}</Table.HeaderCell>
              ))}
            </Table.Row>
          </Table.Header>
          <Table.Body>
            {data.rows.map((row, i) => (
              <Table.Row key={i}>
                {data.columns.map((col) => (
                  <Table.Cell key={col}>{row[col]}</Table.Cell>
                ))}
              </Table.Row>
            ))}
          </Table.Body>
        </Table>
      </Card>
    </div>
  );
}
```

---

## 🔌 API Integration

**src/services/api.ts:**
```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token interceptor
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const agentsAPI = {
  list: () => api.get('/agents'),
  get: (id: string) => api.get(`/agents/${id}`),
  create: (data: any) => api.post('/agents', data),
  delete: (id: string) => api.delete(`/agents/${id}`),
};

export const templatesAPI = {
  list: (params?: any) => api.get('/templates', { params }),
  get: (id: string) => api.get(`/templates/${id}`),
  instantiate: (id: string) => api.post(`/templates/${id}/instantiate`),
};

export const executionsAPI = {
  list: () => api.get('/executions'),
  get: (id: string) => api.get(`/executions/${id}`),
  create: (data: any) => api.post('/executions', data),
};

export default api;
```

---

## 🪝 React Hooks

**src/hooks/useTemplates.ts:**
```typescript
import { useQuery } from '@tanstack/react-query';
import { templatesAPI } from '../services/api';

export function useTemplates(category?: string) {
  const { data, isLoading, error } = useQuery({
    queryKey: ['templates', category],
    queryFn: () => templatesAPI.list({ category }),
  });

  return {
    templates: data?.data.templates || [],
    categories: data?.data.categories || [],
    isLoading,
    error,
  };
}
```

---

## 🎨 Design Tokens (from @openai/apps-sdk-ui)

The package provides:
- **Colors:** Primary, secondary, success, warning, danger
- **Typography:** Font families, sizes, weights
- **Spacing:** Consistent spacing scale
- **Shadows:** Elevation system
- **Borders:** Radius, widths
- **Dark Mode:** Automatic dark mode support

---

## 📚 Resources

### Official Documentation
- **GitHub:** https://github.com/openai/openai-apps-sdk-ui
- **Examples:** https://github.com/openai/openai-apps-sdk-examples
- **Docs:** https://openai.github.io/openai-apps-sdk-ui/

### Components Available
- Button, Card, Badge, Table
- Input, Select, Checkbox, Radio
- Modal, Dialog, Tooltip
- Tabs, Accordion, Dropdown
- Alert, Toast, Progress
- And many more...

---

## 🚀 Getting Started

```bash
# 1. Navigate to frontend
cd frontend

# 2. Install dependencies
npm install @openai/apps-sdk-ui react@18 tailwindcss@4

# 3. Configure Tailwind (see above)

# 4. Start development server
npm run dev

# 5. Open browser
# http://localhost:5173
```

---

## ✅ Benefits for Our Platform

1. **Professional UI:** OpenAI-quality components out of the box
2. **Fast Development:** Pre-built components = faster shipping
3. **Accessibility:** Built on Radix primitives (WCAG compliant)
4. **Consistency:** Design tokens ensure consistent look
5. **ChatGPT Integration:** Can render widgets in ChatGPT
6. **Dark Mode:** Automatic support
7. **Responsive:** Mobile-first design
8. **TypeScript:** Full type safety

---

**Recommendation:** ✅ USE @openai/apps-sdk-ui
**Reason:** Perfect fit for AI Platform + ChatGPT integration
**Time to MVP:** 2-3 days with this package vs 1-2 weeks from scratch
