/* eslint-disable @typescript-eslint/no-unused-vars */
import React, { useState, useCallback, useEffect, useRef } from 'react';
import {
  Palette, ChevronLeft, ChevronRight, Eye, Check, X,
  ToggleLeft, ToggleRight, Copy, RefreshCw, Maximize2,
  LayoutDashboard, Bot, FileCode, Play, Users, Shield,
  Building2, Briefcase, Database, Sparkles, Server,
  Layout, Minimize2, Rows3, CheckSquare,
} from 'lucide-react';
import { useAuthStore } from '../lib/auth';
import { cn } from '../lib/utils';
import { themeService, WorkspaceThemeItem } from '../services/themeService';

// ─────────────────────────────────────────────────────────────────────────────
// TYPES
// ─────────────────────────────────────────────────────────────────────────────
type TemplateId = 'classic' | 'minimal' | 'enterprise' | 'modern' | 'compact';
type SlideId =
  | 'dashboard' | 'agents' | 'templates' | 'executions'
  | 'users' | 'roles' | 'consumers' | 'workspaces' | 'schema';

interface HSL { h: number; s: number; l: number }

// ─────────────────────────────────────────────────────────────────────────────
// COLOR UTILITIES
// ─────────────────────────────────────────────────────────────────────────────
function hexToHSL(hex: string): HSL | null {
  const clean = hex.startsWith('#') ? hex.slice(1) : hex;
  if (!/^[0-9a-fA-F]{6}$/.test(clean)) return null;
  const r = parseInt(clean.slice(0, 2), 16) / 255;
  const g = parseInt(clean.slice(2, 4), 16) / 255;
  const b = parseInt(clean.slice(4, 6), 16) / 255;
  const max = Math.max(r, g, b), min = Math.min(r, g, b);
  let h = 0, s = 0;
  const l = (max + min) / 2;
  if (max !== min) {
    const d = max - min;
    s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
    switch (max) {
      case r: h = ((g - b) / d + (g < b ? 6 : 0)) / 6; break;
      case g: h = ((b - r) / d + 2) / 6; break;
      case b: h = ((r - g) / d + 4) / 6; break;
    }
  }
  return { h: Math.round(h * 360), s: Math.round(s * 100), l: Math.round(l * 100) };
}

function hslToHex(h: number, s: number, l: number): string {
  const sl = s / 100, ll = l / 100;
  const a = sl * Math.min(ll, 1 - ll);
  const f = (n: number) => {
    const k = (n + h / 30) % 12;
    const c = ll - a * Math.max(Math.min(k - 3, 9 - k, 1), -1);
    return Math.round(255 * c).toString(16).padStart(2, '0');
  };
  return `#${f(0)}${f(8)}${f(4)}`;
}

/** Reads the current --primary CSS var and returns hex */
function readCurrentPrimaryHex(): string {
  const raw = getComputedStyle(document.documentElement)
    .getPropertyValue('--primary').trim();
  const parts = raw.split(' ');
  if (parts.length === 3) {
    return hslToHex(
      parseFloat(parts[0]),
      parseFloat(parts[1]),
      parseFloat(parts[2]),
    );
  }
  return '#1e3a5f';
}

/** Pushes a primary colour into all derived CSS vars */
function applyColorToCSS(h: number, s: number, l: number) {
  const root = document.documentElement;
  root.style.setProperty('--primary', `${h} ${s}% ${l}%`);
  const isLight = l > 55;
  root.style.setProperty('--primary-foreground', isLight ? '222.2 47.4% 11.2%' : '210 40% 98%');
  root.style.setProperty('--ring', `${h} ${s}% ${l}%`);
  const accentL = Math.min(l + 55, 96);
  const accentS = Math.max(s - 25, 5);
  root.style.setProperty('--accent', `${h} ${accentS}% ${accentL}%`);
  root.style.setProperty('--accent-foreground', `${h} ${s}% ${Math.max(l - 10, 8)}%`);
  root.style.setProperty('--secondary', `${h} ${Math.max(s - 35, 4)}% ${Math.min(l + 70, 97)}%`);
  root.style.setProperty('--secondary-foreground', `${h} ${s}% ${Math.max(l - 5, 12)}%`);
}

function resetCSSToDefaults() {
  const root = document.documentElement;
  ['--primary', '--primary-foreground', '--ring', '--accent',
    '--accent-foreground', '--secondary', '--secondary-foreground'].forEach(v =>
    root.style.removeProperty(v)
  );
}

// ─────────────────────────────────────────────────────────────────────────────
// CONSTANTS
// ─────────────────────────────────────────────────────────────────────────────
const TEMPLATES = [
  { id: 'classic'    as TemplateId, name: 'Classic',    desc: 'Sidebar + content — current app style', tag: 'Default' },
  { id: 'minimal'    as TemplateId, name: 'Minimal',    desc: 'Icon-only sidebar, maximised workspace', tag: null },
  { id: 'enterprise' as TemplateId, name: 'Enterprise', desc: 'Top nav bar, data-dense layout',         tag: null },
  { id: 'modern'     as TemplateId, name: 'Modern',     desc: 'Floating card sidebar, generous space',  tag: null },
  { id: 'compact'    as TemplateId, name: 'Compact',    desc: 'Minimal chrome, power-user density',     tag: null },
] as const;

const PAGE_SLIDES: { id: SlideId; name: string }[] = [
  { id: 'dashboard',  name: 'Dashboard'  },
  { id: 'agents',     name: 'Agents'     },
  { id: 'templates',  name: 'Templates'  },
  { id: 'executions', name: 'Executions' },
  { id: 'users',      name: 'Users'      },
  { id: 'roles',      name: 'Roles'      },
  { id: 'consumers',  name: 'Consumers'  },
  { id: 'workspaces', name: 'Workspaces' },
  { id: 'schema',     name: 'Database'   },
];

const PRESET_COLORS = [
  { name: 'Navy',    hex: '#1e3a5f' },
  { name: 'Ocean',   hex: '#0284c7' },
  { name: 'Violet',  hex: '#7c3aed' },
  { name: 'Teal',    hex: '#0d9488' },
  { name: 'Coral',   hex: '#dc2626' },
  { name: 'Forest',  hex: '#166534' },
  { name: 'Slate',   hex: '#475569' },
  { name: 'Amber',   hex: '#b45309' },
];

// ─────────────────────────────────────────────────────────────────────────────
// SKELETON PRIMITIVES
// ─────────────────────────────────────────────────────────────────────────────
const Sk = {
  Line: ({ w = '100%', h = 8, op = 0.12 }: { w?: string | number; h?: number; op?: number }) => (
    <div style={{ width: w, height: h, borderRadius: 999, backgroundColor: `hsl(var(--foreground)/${op})` }} />
  ),
  Rect: ({ w = '100%', h = 16, r = 6, style = {} }: { w?: string | number; h?: number; r?: number; style?: React.CSSProperties }) => (
    <div style={{ width: w, height: h, borderRadius: r, backgroundColor: `hsl(var(--foreground)/0.09)`, ...style }} />
  ),
  Primary: ({ w = '30%', h = 20, r = 6 }: { w?: string | number; h?: number; r?: number }) => (
    <div style={{ width: w, height: h, borderRadius: r, backgroundColor: 'hsl(var(--primary)/0.9)' }} />
  ),
  SidebarItem: ({ active = false }) => (
    <div style={{ display: 'flex', alignItems: 'center', gap: 5, padding: '4px 6px', borderRadius: 6, backgroundColor: active ? 'hsl(var(--primary)/0.14)' : 'transparent' }}>
      <div style={{ width: 10, height: 10, borderRadius: 3, flexShrink: 0, backgroundColor: active ? 'hsl(var(--primary))' : 'hsl(var(--foreground)/0.15)' }} />
      <div style={{ flex: 1, height: 6, borderRadius: 999, backgroundColor: active ? 'hsl(var(--primary)/0.7)' : 'hsl(var(--foreground)/0.1)' }} />
    </div>
  ),
  TableRow: ({ active = false, cols = 4 }: { active?: boolean; cols?: number }) => (
    <div style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '5px 0', borderBottom: '1px solid hsl(var(--border)/0.4)' }}>
      <div style={{ width: 14, height: 14, borderRadius: 999, flexShrink: 0, backgroundColor: active ? 'hsl(var(--primary)/0.45)' : 'hsl(var(--muted))' }} />
      {Array.from({ length: cols - 1 }, (_, i) => (
        <div key={i} style={{ flex: 1, height: 7, borderRadius: 999, backgroundColor: `hsl(var(--foreground)/${0.07 + i * 0.02})` }} />
      ))}
      <div style={{ width: 32, height: 16, borderRadius: 4, flexShrink: 0, backgroundColor: 'hsl(var(--primary)/0.18)' }} />
    </div>
  ),
  StatCard: ({ accent = false }: { accent?: boolean }) => (
    <div style={{ flex: 1, borderRadius: 8, padding: 8, border: '1px solid hsl(var(--border))', backgroundColor: accent ? 'hsl(var(--primary)/0.07)' : 'hsl(var(--card))' }}>
      <div style={{ width: 18, height: 18, borderRadius: 4, marginBottom: 6, backgroundColor: accent ? 'hsl(var(--primary)/0.35)' : 'hsl(var(--muted))' }} />
      <div style={{ width: '65%', height: 6, borderRadius: 999, marginBottom: 5, backgroundColor: 'hsl(var(--foreground)/0.12)' }} />
      <div style={{ width: '45%', height: 10, borderRadius: 4, backgroundColor: accent ? 'hsl(var(--primary)/0.7)' : 'hsl(var(--foreground)/0.18)' }} />
    </div>
  ),
};

// ─────────────────────────────────────────────────────────────────────────────
// PAGE CONTENT SKELETONS
// ─────────────────────────────────────────────────────────────────────────────
const SkelDashboard = () => (
  <div style={{ padding: 10, display: 'flex', flexDirection: 'column', gap: 8 }}>
    <div style={{ display: 'flex', gap: 6 }}>
      <Sk.StatCard accent /><Sk.StatCard /><Sk.StatCard /><Sk.StatCard />
    </div>
    <div style={{ borderRadius: 8, border: '1px solid hsl(var(--border))', padding: 8, backgroundColor: 'hsl(var(--card))' }}>
      <Sk.Line w="28%" h={7} op={0.14} />
      <div style={{ display: 'flex', alignItems: 'flex-end', gap: 3, height: 44, marginTop: 8 }}>
        {[35, 60, 42, 78, 52, 68, 44, 88, 58, 72, 48, 82].map((v, i) => (
          <div key={i} style={{ flex: 1, borderRadius: '3px 3px 0 0', height: `${v}%`, backgroundColor: i % 3 === 0 ? 'hsl(var(--primary)/0.8)' : 'hsl(var(--primary)/0.28)' }} />
        ))}
      </div>
    </div>
    <div style={{ borderRadius: 8, border: '1px solid hsl(var(--border))', padding: 8, backgroundColor: 'hsl(var(--card))' }}>
      <Sk.Line w="22%" h={7} op={0.14} />
      <div style={{ marginTop: 6 }}>
        {[true, false, false, false].map((a, i) => <Sk.TableRow key={i} active={a} cols={3} />)}
      </div>
    </div>
  </div>
);

const SkelAgents = () => (
  <div style={{ padding: 10, display: 'flex', flexDirection: 'column', gap: 7 }}>
    <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
      <Sk.Rect w="60%" h={22} r={6} />
      <Sk.Primary w="22%" h={22} r={6} />
    </div>
    <div style={{ display: 'flex', gap: 5, borderBottom: '1px solid hsl(var(--border)/0.5)', paddingBottom: 4 }}>
      {['All', 'Active', 'Draft', 'Archived'].map((t, i) => (
        <div key={t} style={{ padding: '2px 8px', borderRadius: 4, fontSize: 7, backgroundColor: i === 0 ? 'hsl(var(--primary)/0.13)' : 'transparent', color: i === 0 ? 'hsl(var(--primary))' : 'hsl(var(--muted-foreground))', borderBottom: i === 0 ? '2px solid hsl(var(--primary))' : '2px solid transparent' }}>{t}</div>
      ))}
    </div>
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 7 }}>
      {[0, 1, 2, 3].map(i => (
        <div key={i} style={{ borderRadius: 8, border: '1px solid hsl(var(--border))', padding: 8, backgroundColor: 'hsl(var(--card))' }}>
          <div style={{ display: 'flex', gap: 5, alignItems: 'center', marginBottom: 5 }}>
            <div style={{ width: 16, height: 16, borderRadius: 4, backgroundColor: `hsl(var(--primary)/${i === 0 ? 0.8 : 0.3})` }} />
            <Sk.Line w="55%" h={7} op={0.15} />
          </div>
          <Sk.Line w="80%" h={5} op={0.09} />
        </div>
      ))}
    </div>
  </div>
);

const SkelUsers = () => (
  <div style={{ padding: 10, display: 'flex', flexDirection: 'column', gap: 7 }}>
    <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
      <Sk.Rect w="55%" h={22} r={6} />
      <Sk.Primary w="28%" h={22} r={6} />
    </div>
    <div style={{ borderRadius: 8, border: '1px solid hsl(var(--border))', overflow: 'hidden', backgroundColor: 'hsl(var(--card))' }}>
      <div style={{ display: 'flex', gap: 6, padding: '6px 8px', backgroundColor: 'hsl(var(--primary)/0.07)' }}>
        {['Name', 'Email', 'Role', 'Status', ''].map((_, i) => (
          <div key={i} style={{ flex: i === 4 ? '0 0 28px' : 1, height: 6, borderRadius: 999, backgroundColor: 'hsl(var(--primary)/0.4)' }} />
        ))}
      </div>
      <div style={{ padding: '0 8px' }}>
        {[true, false, false, false, false].map((a, i) => <Sk.TableRow key={i} active={a} />)}
      </div>
    </div>
  </div>
);

const SkelRoles = () => (
  <div style={{ padding: 10, display: 'flex', flexDirection: 'column', gap: 7 }}>
    <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
      <Sk.Line w="30%" h={10} op={0.15} />
      <Sk.Primary w={60} h={22} r={6} />
    </div>
    {[0.8, 0.4, 0.2].map((op, i) => (
      <div key={i} style={{ borderRadius: 8, border: '1px solid hsl(var(--border))', padding: 8, backgroundColor: 'hsl(var(--card))', display: 'flex', alignItems: 'center', gap: 8 }}>
        <div style={{ width: 24, height: 24, borderRadius: 999, backgroundColor: `hsl(var(--primary)/${op})`, flexShrink: 0 }} />
        <div style={{ flex: 1 }}>
          <Sk.Line w="35%" h={7} op={0.18} />
          <Sk.Line w="65%" h={5} op={0.1} />
        </div>
        <Sk.Rect w={44} h={18} r={4} />
      </div>
    ))}
  </div>
);

const SkelConsumers = () => (
  <div style={{ padding: 10, display: 'flex', flexDirection: 'column', gap: 7 }}>
    <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
      <Sk.Rect w="55%" h={22} r={6} />
      <Sk.Primary w="28%" h={22} r={6} />
    </div>
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 7 }}>
      {[0.7, 0.4, 0.25, 0.15].map((op, i) => (
        <div key={i} style={{ borderRadius: 8, border: '1px solid hsl(var(--border))', padding: 8, backgroundColor: 'hsl(var(--card))' }}>
          <div style={{ display: 'flex', gap: 5, alignItems: 'center', marginBottom: 5 }}>
            <div style={{ width: 20, height: 20, borderRadius: 4, backgroundColor: `hsl(var(--primary)/${op})` }} />
            <Sk.Line w="50%" h={7} op={0.15} />
          </div>
          <Sk.Line w="70%" h={5} op={0.09} />
        </div>
      ))}
    </div>
  </div>
);

const SkelGeneric = () => (
  <div style={{ padding: 10, display: 'flex', flexDirection: 'column', gap: 6 }}>
    <div style={{ display: 'flex', gap: 6, alignItems: 'center', marginBottom: 4 }}>
      <Sk.Line w="30%" h={10} op={0.15} />
      <Sk.Primary w={60} h={22} r={6} />
    </div>
    <div style={{ borderRadius: 8, border: '1px solid hsl(var(--border))', padding: 8, backgroundColor: 'hsl(var(--card))' }}>
      <div style={{ display: 'flex', gap: 6, padding: '4px 0', marginBottom: 2, borderBottom: '1px solid hsl(var(--border)/0.5)' }}>
        {[1, 1, 1, 0.3].map((flex, i) => (
          <div key={i} style={{ flex, height: 6, borderRadius: 999, backgroundColor: 'hsl(var(--primary)/0.35)' }} />
        ))}
      </div>
      {[true, false, false, false, false].map((a, i) => <Sk.TableRow key={i} active={a} cols={3} />)}
    </div>
  </div>
);

const PAGE_CONTENT: Record<SlideId, React.ReactNode> = {
  dashboard:  <SkelDashboard />,
  agents:     <SkelAgents />,
  templates:  <SkelGeneric />,
  executions: <SkelGeneric />,
  users:      <SkelUsers />,
  roles:      <SkelRoles />,
  consumers:  <SkelConsumers />,
  workspaces: <SkelGeneric />,
  schema:     <SkelGeneric />,
};

// ─────────────────────────────────────────────────────────────────────────────
// LAYOUT SKELETON WRAPPERS
// ─────────────────────────────────────────────────────────────────────────────
const ClassicLayout: React.FC<{ slide: SlideId }> = ({ slide }) => (
  <div style={{ display: 'flex', height: '100%', overflow: 'hidden', borderRadius: 10, border: '1px solid hsl(var(--border))' }}>
    {/* Sidebar */}
    <div style={{ width: 88, flexShrink: 0, display: 'flex', flexDirection: 'column', gap: 2, padding: 7, backgroundColor: 'hsl(var(--card))', borderRight: '1px solid hsl(var(--border))' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 5, padding: '3px 4px', marginBottom: 8 }}>
        <div style={{ width: 14, height: 14, borderRadius: 4, backgroundColor: 'hsl(var(--primary))' }} />
        <Sk.Line w="60%" h={7} op={0.2} />
      </div>
      {PAGE_SLIDES.map(s => <Sk.SidebarItem key={s.id} active={s.id === slide} />)}
    </div>
    {/* Main */}
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', backgroundColor: 'hsl(var(--background))' }}>
      <div style={{ height: 30, flexShrink: 0, display: 'flex', alignItems: 'center', padding: '0 10px', gap: 6, backgroundColor: 'hsl(var(--card))', borderBottom: '1px solid hsl(var(--border))' }}>
        <Sk.Line w="22%" h={8} op={0.12} />
        <div style={{ marginLeft: 'auto', width: 18, height: 18, borderRadius: 999, backgroundColor: 'hsl(var(--muted))' }} />
      </div>
      <div style={{ flex: 1, overflow: 'hidden' }}>{PAGE_CONTENT[slide]}</div>
    </div>
  </div>
);

const MinimalLayout: React.FC<{ slide: SlideId }> = ({ slide }) => (
  <div style={{ display: 'flex', height: '100%', overflow: 'hidden', borderRadius: 10, border: '1px solid hsl(var(--border))' }}>
    {/* Icon rail */}
    <div style={{ width: 36, flexShrink: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '8px 0', gap: 5, backgroundColor: 'hsl(var(--card))', borderRight: '1px solid hsl(var(--border))' }}>
      <div style={{ width: 18, height: 18, borderRadius: 5, marginBottom: 6, backgroundColor: 'hsl(var(--primary))' }} />
      {PAGE_SLIDES.map(s => (
        <div key={s.id} style={{ width: 20, height: 20, borderRadius: 5, backgroundColor: s.id === slide ? 'hsl(var(--primary))' : 'hsl(var(--foreground)/0.1)' }} />
      ))}
    </div>
    {/* Wide content */}
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', backgroundColor: 'hsl(var(--background))' }}>
      <div style={{ height: 28, display: 'flex', alignItems: 'center', padding: '0 10px', backgroundColor: 'hsl(var(--card))', borderBottom: '1px solid hsl(var(--border))' }}>
        <Sk.Line w="28%" h={8} op={0.1} />
      </div>
      <div style={{ flex: 1, overflow: 'hidden' }}>{PAGE_CONTENT[slide]}</div>
    </div>
  </div>
);

const EnterpriseLayout: React.FC<{ slide: SlideId }> = ({ slide }) => (
  <div style={{ display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden', borderRadius: 10, border: '1px solid hsl(var(--border))' }}>
    {/* Top nav — primary coloured */}
    <div style={{ height: 32, flexShrink: 0, display: 'flex', alignItems: 'center', padding: '0 10px', gap: 4, backgroundColor: 'hsl(var(--primary))' }}>
      <div style={{ width: 18, height: 14, borderRadius: 3, backgroundColor: 'rgba(255,255,255,0.3)', marginRight: 4 }} />
      {PAGE_SLIDES.slice(0, 7).map(s => (
        <div key={s.id} style={{ padding: '2px 5px', borderRadius: 4, backgroundColor: s.id === slide ? 'rgba(255,255,255,0.22)' : 'transparent', color: 'rgba(255,255,255,0.8)', fontSize: 5, whiteSpace: 'nowrap' }}>
          {s.name.slice(0, 5)}
        </div>
      ))}
      <div style={{ marginLeft: 'auto', width: 18, height: 18, borderRadius: 999, backgroundColor: 'rgba(255,255,255,0.25)' }} />
    </div>
    {/* Sub-tab bar */}
    <div style={{ height: 22, display: 'flex', alignItems: 'center', padding: '0 10px', gap: 4, backgroundColor: 'hsl(var(--card))', borderBottom: '1px solid hsl(var(--border))' }}>
      {['Overview', 'Details', 'Analytics', 'Logs'].map((t, i) => (
        <div key={t} style={{ fontSize: 5, padding: '1px 5px', borderRadius: 3, backgroundColor: i === 0 ? 'hsl(var(--primary)/0.1)' : 'transparent', color: i === 0 ? 'hsl(var(--primary))' : 'hsl(var(--muted-foreground))' }}>{t}</div>
      ))}
    </div>
    <div style={{ flex: 1, overflow: 'hidden', backgroundColor: 'hsl(var(--background))' }}>{PAGE_CONTENT[slide]}</div>
  </div>
);

const ModernLayout: React.FC<{ slide: SlideId }> = ({ slide }) => (
  <div style={{ display: 'flex', height: '100%', overflow: 'hidden', borderRadius: 10, backgroundColor: 'hsl(var(--background))' }}>
    {/* Floating sidebar card */}
    <div style={{ width: 80, flexShrink: 0, display: 'flex', flexDirection: 'column', gap: 2, padding: 6, margin: 6, borderRadius: 10, backgroundColor: 'hsl(var(--card))', boxShadow: '0 2px 8px hsl(var(--foreground)/0.06)' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 4, padding: '3px 4px', marginBottom: 6 }}>
        <div style={{ width: 18, height: 18, borderRadius: 6, backgroundColor: 'hsl(var(--primary))' }} />
      </div>
      {PAGE_SLIDES.map(s => (
        <div key={s.id} style={{ display: 'flex', alignItems: 'center', gap: 4, padding: '4px 5px', borderRadius: 7, backgroundColor: s.id === slide ? 'hsl(var(--primary)/0.11)' : 'transparent' }}>
          <div style={{ width: 10, height: 10, borderRadius: 3, flexShrink: 0, backgroundColor: s.id === slide ? 'hsl(var(--primary))' : 'hsl(var(--foreground)/0.13)' }} />
          <div style={{ flex: 1, height: 5, borderRadius: 999, backgroundColor: s.id === slide ? 'hsl(var(--primary)/0.6)' : 'hsl(var(--foreground)/0.09)' }} />
        </div>
      ))}
    </div>
    {/* Content area */}
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      <div style={{ height: 32, display: 'flex', alignItems: 'center', padding: '0 8px', gap: 5, margin: '6px 6px 4px', borderRadius: 10, backgroundColor: 'hsl(var(--card))', flexShrink: 0 }}>
        <Sk.Line w="25%" h={8} op={0.11} />
        <div style={{ marginLeft: 'auto', width: 18, height: 18, borderRadius: 999, backgroundColor: 'hsl(var(--primary)/0.18)' }} />
      </div>
      <div style={{ flex: 1, overflow: 'hidden', margin: '0 6px 6px', borderRadius: 10, backgroundColor: 'hsl(var(--card))' }}>
        {PAGE_CONTENT[slide]}
      </div>
    </div>
  </div>
);

const CompactLayout: React.FC<{ slide: SlideId }> = ({ slide }) => (
  <div style={{ display: 'flex', height: '100%', overflow: 'hidden', borderRadius: 10, border: '1px solid hsl(var(--border))' }}>
    {/* Ultra-thin sidebar */}
    <div style={{ width: 60, flexShrink: 0, display: 'flex', flexDirection: 'column', backgroundColor: 'hsl(var(--foreground)/0.03)', borderRight: '1px solid hsl(var(--border)/0.5)' }}>
      <div style={{ height: 25, display: 'flex', alignItems: 'center', paddingLeft: 6, borderBottom: '1px solid hsl(var(--border)/0.5)' }}>
        <div style={{ width: 14, height: 14, borderRadius: 3, backgroundColor: 'hsl(var(--primary))' }} />
      </div>
      {PAGE_SLIDES.map(s => (
        <div key={s.id} style={{ display: 'flex', alignItems: 'center', gap: 4, padding: '3px 4px 3px 5px', borderLeft: `2px solid ${s.id === slide ? 'hsl(var(--primary))' : 'transparent'}`, backgroundColor: s.id === slide ? 'hsl(var(--primary)/0.1)' : 'transparent' }}>
          <div style={{ width: 8, height: 8, borderRadius: 2, flexShrink: 0, backgroundColor: s.id === slide ? 'hsl(var(--primary))' : 'hsl(var(--foreground)/0.15)' }} />
          <div style={{ flex: 1, height: 5, borderRadius: 999, backgroundColor: s.id === slide ? 'hsl(var(--primary)/0.65)' : 'hsl(var(--foreground)/0.1)' }} />
        </div>
      ))}
    </div>
    {/* Dense content */}
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', backgroundColor: 'hsl(var(--background))' }}>
      <div style={{ height: 25, display: 'flex', alignItems: 'center', padding: '0 8px', gap: 5, backgroundColor: 'hsl(var(--card))', borderBottom: '1px solid hsl(var(--border))', flexShrink: 0 }}>
        <Sk.Rect w={70} h={14} r={3} />
        <Sk.Primary w={48} h={16} r={4} />
      </div>
      <div style={{ flex: 1, overflow: 'hidden' }}>{PAGE_CONTENT[slide]}</div>
    </div>
  </div>
);

const LAYOUTS: Record<TemplateId, React.FC<{ slide: SlideId }>> = {
  classic:    ClassicLayout,
  minimal:    MinimalLayout,
  enterprise: EnterpriseLayout,
  modern:     ModernLayout,
  compact:    CompactLayout,
};

// ─────────────────────────────────────────────────────────────────────────────
// MINI THUMBNAIL (for the gallery row)
// ─────────────────────────────────────────────────────────────────────────────
function MiniThumb({ id, selected, onClick }: { id: TemplateId; selected: boolean; onClick: () => void }) {
  const Layout = LAYOUTS[id];
  return (
    <button
      onClick={onClick}
      className="group relative flex-shrink-0 overflow-hidden transition-all duration-200 hover:scale-105 focus:outline-none"
      style={{
        width: 152, height: 96, borderRadius: 10,
        border: `2px solid ${selected ? 'hsl(var(--primary))' : 'hsl(var(--border))'}`,
        backgroundColor: 'hsl(var(--card))',
        boxShadow: selected ? '0 0 0 3px hsl(var(--primary)/0.18)' : 'none',
      }}
    >
      {/* Scale down the full layout to thumbnail size */}
      <div style={{ position: 'absolute', inset: 0, transform: 'scale(0.58)', transformOrigin: 'top left', width: '172%', height: '172%', pointerEvents: 'none' }}>
        <Layout slide="dashboard" />
      </div>
      {selected && (
        <div style={{ position: 'absolute', top: 5, right: 5, width: 16, height: 16, borderRadius: 999, backgroundColor: 'hsl(var(--primary))', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <Check style={{ width: 9, height: 9, color: 'hsl(var(--primary-foreground))' }} />
        </div>
      )}
      <div className="absolute inset-0 rounded-[8px] opacity-0 group-hover:opacity-100 transition-opacity" style={{ border: '2px solid hsl(var(--primary)/0.5)' }} />
    </button>
  );
}

// ─────────────────────────────────────────────────────────────────────────────
// HSL SLIDER
// ─────────────────────────────────────────────────────────────────────────────
function HSLSlider({ label, value, max, track, thumb, onChange }: {
  label: string; value: number; max: number;
  track: string; thumb: string;
  onChange: (v: number) => void;
}) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
        <span className="text-xs text-muted-foreground">{label}</span>
        <span className="text-xs font-mono text-foreground">{value}{max === 360 ? '°' : '%'}</span>
      </div>
      <div className="relative" style={{ height: 12, borderRadius: 999, background: track }}>
        <input
          type="range" min={0} max={max} value={value}
          onChange={e => onChange(+e.target.value)}
          className="absolute inset-0 w-full h-full cursor-pointer opacity-0"
          style={{ zIndex: 2 }}
        />
        <div
          className="absolute top-1/2 pointer-events-none"
          style={{
            transform: 'translate(-50%, -50%)',
            left: `${(value / max) * 100}%`,
            width: 16, height: 16, borderRadius: 999,
            border: '2px solid white',
            backgroundColor: thumb,
            boxShadow: '0 1px 4px rgba(0,0,0,0.3)',
            zIndex: 1,
          }}
        />
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────────────────
// DISTRIBUTION SECTION
//
// Workspace hierarchy (Workspace.parent_workspace_id):
//   platform_admin  (workspace_id = NULL)
//   └── consumer workspace  (is_consumer=true, parent_workspace_id=NULL)
//       └── tenant workspaces  (parent_workspace_id = consumer.workspace_id)
//
// Platform Admin  → optional mirror → pick which consumer workspaces (toggle + multi-select)
// Consumer Admin  → automatic propagation → ALL child workspaces (parent_workspace_id match)
//                   no toggle needed — just informational panel + read-only tenant list
// ─────────────────────────────────────────────────────────────────────────────

/** Row used in the platform-admin target selector */
function TargetRow({
  name, subtitle, initial, active, onChange,
}: { name: string; subtitle?: string; initial: string; active: boolean; onChange: () => void }) {
  return (
    <label
      className="flex items-center gap-3 p-3 rounded-lg border cursor-pointer transition-all hover:bg-muted/40"
      style={{
        borderColor: active ? 'hsl(var(--primary)/0.55)' : 'hsl(var(--border))',
        backgroundColor: active ? 'hsl(var(--primary)/0.05)' : 'transparent',
      }}
    >
      {/* Checkbox */}
      <div
        className="w-4 h-4 rounded flex items-center justify-center flex-shrink-0 transition-colors"
        style={{
          backgroundColor: active ? 'hsl(var(--primary))' : 'transparent',
          border: `1.5px solid ${active ? 'hsl(var(--primary))' : 'hsl(var(--border))'}`,
        }}
      >
        {active && <Check className="w-2.5 h-2.5" style={{ color: 'hsl(var(--primary-foreground))' }} />}
      </div>
      <input type="checkbox" className="hidden" checked={active} onChange={onChange} />
      {/* Avatar + name */}
      <div className="flex items-center gap-2.5 flex-1 min-w-0">
        <div
          className="w-7 h-7 rounded-lg flex items-center justify-center text-xs font-bold flex-shrink-0"
          style={{ backgroundColor: 'hsl(var(--primary)/0.12)', color: 'hsl(var(--primary))' }}
        >
          {initial}
        </div>
        <div className="min-w-0">
          <p className="text-sm text-foreground truncate">{name}</p>
          {subtitle && <p className="text-[10px] text-muted-foreground truncate">{subtitle}</p>}
        </div>
      </div>
    </label>
  );
}

interface DistributionSectionProps {
  isPlatformAdmin: boolean;
  mirrorOn: boolean;
  setMirrorOn: (fn: (v: boolean) => boolean) => void;
  selected: Set<string>;
  setSelected: (fn: (prev: Set<string>) => Set<string>) => void;
  toggleTarget: (id: string) => void;
  workspaces: WorkspaceThemeItem[];
  workspacesLoading: boolean;
}

function DistributionSection({
  isPlatformAdmin, mirrorOn, setMirrorOn, selected, setSelected, toggleTarget,
  workspaces, workspacesLoading,
}: DistributionSectionProps) {

  // ── Consumer Admin: automatic propagation via parent_workspace_id ─────────
  if (!isPlatformAdmin) {
    const activeCount = workspaces.filter(w => w.status === 'active').length;
    return (
      <section
        className="rounded-xl border p-4 space-y-4"
        style={{ borderColor: 'hsl(var(--border))', backgroundColor: 'hsl(var(--card))' }}
      >
        <div>
          <h2 className="text-sm font-semibold text-foreground flex items-center gap-2">
            <Building2 className="w-4 h-4" style={{ color: 'hsl(var(--primary))' }} />
            Distribution
          </h2>
          <p className="text-xs text-muted-foreground mt-0.5">
            Theme changes cascade automatically to all tenant workspaces via workspace hierarchy
          </p>
        </div>

        {/* Auto-propagation info banner */}
        <div
          className="flex items-start gap-3 p-3.5 rounded-xl"
          style={{ backgroundColor: 'hsl(var(--primary)/0.06)', border: '1px solid hsl(var(--primary)/0.2)' }}
        >
          <div
            className="mt-0.5 w-7 h-7 rounded-lg flex items-center justify-center flex-shrink-0"
            style={{ backgroundColor: 'hsl(var(--primary)/0.15)' }}
          >
            <Check className="w-4 h-4" style={{ color: 'hsl(var(--primary))' }} />
          </div>
          <div>
            <p className="text-sm font-semibold" style={{ color: 'hsl(var(--primary))' }}>
              Automatic Propagation Active
            </p>
            <p className="text-xs text-muted-foreground mt-1 leading-relaxed">
              Clicking <strong>Apply Theme</strong> will automatically cascade the selected layout and
              brand colour to{' '}
              <strong>all {workspacesLoading ? '…' : workspaces.length} tenant workspaces</strong>{' '}
              linked via{' '}
              <code className="text-[10px] px-1 py-0.5 rounded" style={{ backgroundColor: 'hsl(var(--muted))' }}>parent_workspace_id</code>.
              No manual selection required.
            </p>
          </div>
        </div>

        {/* Read-only tenant list */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <p className="text-sm font-medium text-foreground">Tenant Workspaces</p>
            {!workspacesLoading && (
              <span className="text-xs text-muted-foreground">
                {activeCount} active · {workspaces.length - activeCount} inactive
              </span>
            )}
          </div>

          {workspacesLoading ? (
            <div className="space-y-1.5">
              {[1, 2, 3].map(i => (
                <div key={i} className="h-12 rounded-lg animate-pulse" style={{ backgroundColor: 'hsl(var(--muted)/0.4)' }} />
              ))}
            </div>
          ) : (
            <div className="space-y-1.5 max-h-48 overflow-y-auto custom-scroll pr-1">
              {workspaces.length === 0 ? (
                <p className="text-xs text-muted-foreground text-center py-4">No tenant workspaces found.</p>
              ) : workspaces.map(ws => {
                const isActive = ws.status === 'active';
                return (
                  <div
                    key={ws.id}
                    className="flex items-center gap-3 p-2.5 rounded-lg border"
                    style={{
                      borderColor: 'hsl(var(--border))',
                      backgroundColor: 'hsl(var(--muted)/0.25)',
                      opacity: isActive ? 1 : 0.5,
                    }}
                  >
                    <div
                      className="w-7 h-7 rounded-lg flex items-center justify-center text-xs font-bold flex-shrink-0"
                      style={{ backgroundColor: 'hsl(var(--primary)/0.1)', color: 'hsl(var(--primary))' }}
                    >
                      {ws.name[0]}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm text-foreground truncate">{ws.name}</p>
                      <p className="text-[10px] text-muted-foreground">{ws.status}</p>
                    </div>
                    <div
                      className="flex-shrink-0 flex items-center gap-1 px-1.5 py-0.5 rounded-md text-[9px] font-medium"
                      style={{
                        backgroundColor: isActive ? 'hsl(var(--primary)/0.1)' : 'hsl(var(--muted))',
                        color: isActive ? 'hsl(var(--primary))' : 'hsl(var(--muted-foreground))',
                      }}
                    >
                      <div className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: isActive ? 'hsl(var(--primary))' : 'hsl(var(--muted-foreground))' }} />
                      {isActive ? 'Will receive' : 'Inactive'}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </section>
    );
  }

  // ── Platform Admin: optional selective mirror ─────────────────────────────
  const allSelected = workspaces.length > 0 && workspaces.every(t => selected.has(t.id));
  const toggleAll = () => {
    if (allSelected) setSelected(() => new Set());
    else setSelected(() => new Set(workspaces.map(t => t.id)));
  };

  return (
    <section
      className="rounded-xl border p-4 space-y-4"
      style={{ borderColor: 'hsl(var(--border))', backgroundColor: 'hsl(var(--card))' }}
    >
      <div>
        <h2 className="text-sm font-semibold text-foreground flex items-center gap-2">
          <Building2 className="w-4 h-4" style={{ color: 'hsl(var(--primary))' }} />
          Distribution
        </h2>
        <p className="text-xs text-muted-foreground mt-0.5">
          Optionally push this theme down to one or more consumer workspaces
        </p>
      </div>

      {/* Toggle */}
      <div
        className="flex items-center justify-between p-3.5 rounded-xl"
        style={{ backgroundColor: 'hsl(var(--muted)/0.45)', border: '1px solid hsl(var(--border))' }}
      >
        <div>
          <p className="text-sm font-medium text-foreground">Mirror to Customer Workspaces</p>
          <p className="text-xs text-muted-foreground mt-0.5">
            Apply this theme to selected consumer workspaces (and all their child tenants) when you click Apply
          </p>
        </div>
        <button
          onClick={() => { setMirrorOn(v => !v); setSelected(() => new Set()); }}
          className="ml-4 flex-shrink-0 transition-colors"
          style={{ color: mirrorOn ? 'hsl(var(--primary))' : 'hsl(var(--foreground)/0.3)' }}
        >
          {mirrorOn ? <ToggleRight className="w-10 h-10" /> : <ToggleLeft className="w-10 h-10" />}
        </button>
      </div>

      {mirrorOn && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <p className="text-sm font-medium text-foreground">Select Consumer Workspaces</p>
            <div className="flex items-center gap-3">
              {selected.size > 0 && (
                <span className="text-xs text-muted-foreground">
                  {selected.size} of {workspaces.length} selected
                </span>
              )}
              {!workspacesLoading && workspaces.length > 0 && (
                <button
                  onClick={toggleAll}
                  className="flex items-center gap-1.5 text-xs font-medium transition-colors"
                  style={{ color: allSelected ? 'hsl(var(--destructive, 0 84% 60%))' : 'hsl(var(--primary))' }}
                >
                  {allSelected
                    ? <><X className="w-3 h-3" /> Deselect all</>
                    : <><CheckSquare className="w-3 h-3" /> Select all</>}
                </button>
              )}
            </div>
          </div>

          {workspacesLoading ? (
            <div className="space-y-1.5">
              {[1, 2, 3].map(i => (
                <div key={i} className="h-14 rounded-lg animate-pulse" style={{ backgroundColor: 'hsl(var(--muted)/0.4)' }} />
              ))}
            </div>
          ) : (
            <div className="space-y-1.5 max-h-56 overflow-y-auto custom-scroll pr-1">
              {workspaces.length === 0 ? (
                <p className="text-xs text-muted-foreground text-center py-4">No consumer workspaces found.</p>
              ) : workspaces.map(t => (
                <TargetRow
                  key={t.id}
                  name={t.name}
                  subtitle={`consumer workspace • ${t.child_count ?? 0} tenant workspace${t.child_count !== 1 ? 's' : ''}`}
                  initial={t.name[0]}
                  active={selected.has(t.id)}
                  onChange={() => toggleTarget(t.id)}
                />
              ))}
            </div>
          )}

          {!workspacesLoading && selected.size === 0 && (
            <p className="text-xs text-muted-foreground flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full inline-block flex-shrink-0" style={{ backgroundColor: 'hsl(var(--warning, 25 95% 53%))' }} />
              Select at least one consumer workspace to enable Apply
            </p>
          )}

          {selected.size > 0 && (
            <div
              className="flex items-center gap-2 p-2.5 rounded-lg"
              style={{ backgroundColor: 'hsl(var(--primary)/0.06)', border: '1px solid hsl(var(--primary)/0.2)' }}
            >
              <Check className="w-3.5 h-3.5 flex-shrink-0" style={{ color: 'hsl(var(--primary))' }} />
              <span className="text-xs" style={{ color: 'hsl(var(--primary))' }}>
                Theme will cascade to <strong>{selected.size} consumer workspace{selected.size > 1 ? 's' : ''}</strong> and all
                their child tenant workspaces when you click Apply
              </span>
            </div>
          )}
        </div>
      )}
    </section>
  );
}

// ─────────────────────────────────────────────────────────────────────────────
// MAIN PAGE
// ─────────────────────────────────────────────────────────────────────────────
export function ThemePage() {
  const { user } = useAuthStore();
  const isPlatformAdmin = user?.roles?.includes('platform_admin') ?? false;
  const isConsumerAdmin = user?.roles?.some(r =>
    r === 'consumer_admin' || r === 'workspace_admin'
  ) ?? false;
  const canAccess = isPlatformAdmin || isConsumerAdmin;

  // ── template ──────────────────────────────────────────────────────────────
  const [selectedTemplate, setSelectedTemplate] = useState<TemplateId>('classic');
  const [expanded, setExpanded] = useState(false);
  const [slideIdx, setSlideIdx] = useState(0);

  // ── colour ────────────────────────────────────────────────────────────────
  const [hsl, setHsl] = useState<HSL>(() => hexToHSL(readCurrentPrimaryHex()) ?? { h: 222, s: 47, l: 20 });
  const [hexInput, setHexInput] = useState(() => readCurrentPrimaryHex());
  const [copied, setCopied] = useState(false);

  const thumbHex = hslToHex(hsl.h, hsl.s, hsl.l);

  const applyColor = useCallback((next: HSL) => {
    setHsl(next);
    setHexInput(hslToHex(next.h, next.s, next.l));
    applyColorToCSS(next.h, next.s, next.l);
  }, []);

  const handleHexInput = (raw: string) => {
    setHexInput(raw);
    const parsed = hexToHSL(raw.startsWith('#') ? raw : `#${raw}`);
    if (parsed) applyColor(parsed);
  };

  // ── platform-admin mirror ─────────────────────────────────────────────────
  const [mirrorOn, setMirrorOn] = useState(false);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const toggleConsumer = (id: string) =>
    setSelected(prev => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });

  // ── distribution workspace list ───────────────────────────────────────────
  const [workspaces, setWorkspaces] = useState<WorkspaceThemeItem[]>([]);
  const [workspacesLoading, setWorkspacesLoading] = useState(false);

  // ── apply / preview ───────────────────────────────────────────────────────
  const [applied, setApplied] = useState(false);
  const [applying, setApplying] = useState(false);
  const [applyError, setApplyError] = useState<string | null>(null);
  const [fullscreen, setFullscreen] = useState(false);

  // ── load current theme + workspace list on mount ──────────────────────────
  useEffect(() => {
    // Load current workspace theme config
    themeService.getCurrent().then(cfg => {
      const parts = cfg.primary_hsl.split(' ');
      if (parts.length === 3) {
        const h = parseFloat(parts[0]);
        const s = parseFloat(parts[1]);
        const l = parseFloat(parts[2]);
        if (!isNaN(h) && !isNaN(s) && !isNaN(l)) {
          applyColor({ h, s, l });
        }
      }
      if (cfg.template && TEMPLATES.some(t => t.id === cfg.template)) {
        setSelectedTemplate(cfg.template as TemplateId);
      }
    }).catch(() => {/* keep defaults on error */});

    // Load workspaces for distribution section
    if (canAccess) {
      setWorkspacesLoading(true);
      themeService.listTargetWorkspaces()
        .then(setWorkspaces)
        .catch(() => {/* silently fail */})
        .finally(() => setWorkspacesLoading(false));
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleApply = async () => {
    setApplying(true);
    setApplyError(null);
    try {
      const config = {
        primary_hsl: `${hsl.h} ${hsl.s}% ${hsl.l}%`,
        template: selectedTemplate,
      };
      const targetIds = isPlatformAdmin && mirrorOn && selected.size > 0
        ? Array.from(selected)
        : undefined;
      await themeService.apply(config, targetIds);
      setApplied(true);
      setTimeout(() => setApplied(false), 2200);
    } catch {
      setApplyError('Failed to apply theme. Please try again.');
      setTimeout(() => setApplyError(null), 4000);
    } finally {
      setApplying(false);
    }
  };

  const canApply = !applying && (!mirrorOn || selected.size > 0);
  const slideId = PAGE_SLIDES[slideIdx]?.id as SlideId;
  const Layout = LAYOUTS[selectedTemplate];

  // ── guard ─────────────────────────────────────────────────────────────────
  if (!canAccess) {
    return (
      <div className="p-8 flex flex-col items-center justify-center text-center gap-3">
        <Shield className="w-10 h-10 text-muted-foreground" />
        <p className="text-foreground font-semibold">Access Restricted</p>
        <p className="text-sm text-muted-foreground">Theme settings are available for Platform Admins and Consumer Admins only.</p>
      </div>
    );
  }

  return (
    <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto space-y-6">

      {/* ── Header ─────────────────────────────────────────────────────────── */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-foreground flex items-center gap-2.5">
            <Palette className="w-6 h-6" style={{ color: 'hsl(var(--primary))' }} />
            Theme Settings
          </h1>
          <p className="text-sm text-muted-foreground mt-1">
            Customise your workspace appearance and brand colour. Changes apply in real-time.
          </p>
        </div>
        <span
          className="px-2.5 py-1 text-xs rounded-full font-medium flex-shrink-0"
          style={{ backgroundColor: 'hsl(var(--primary)/0.1)', color: 'hsl(var(--primary))' }}
        >
          {isPlatformAdmin ? 'Platform Admin' : 'Consumer Admin'}
        </span>
      </div>

      {/* ── Section 1: Template Gallery ────────────────────────────────────── */}
      <section
        className="rounded-xl border p-4 space-y-4"
        style={{ borderColor: 'hsl(var(--border))', backgroundColor: 'hsl(var(--card))' }}
      >
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-foreground">Layout Template</h2>
            <p className="text-xs text-muted-foreground mt-0.5">
              Choose a structural layout for your workspace
            </p>
          </div>
          {expanded && (
            <button
              onClick={() => setExpanded(false)}
              className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground transition-colors"
            >
              <ChevronLeft className="w-3.5 h-3.5" />
              All templates
            </button>
          )}
        </div>

        {/* ── Gallery row (collapsed) ─────────────────────────────────────── */}
        {!expanded && (
          <div className="flex gap-4 overflow-x-auto pb-1">
            {TEMPLATES.map(t => (
              <div key={t.id} className="flex flex-col items-center gap-2 flex-shrink-0">
                <MiniThumb id={t.id} selected={selectedTemplate === t.id} onClick={() => { setSelectedTemplate(t.id); setExpanded(true); setSlideIdx(0); }} />
                <div className="text-center">
                  <p className="text-xs font-medium text-foreground">{t.name}</p>
                  <p className="text-[10px] text-muted-foreground max-w-[148px] leading-tight">{t.desc}</p>
                  {t.tag && (
                    <span className="inline-block mt-0.5 text-[9px] px-1.5 py-0.5 rounded-full font-medium" style={{ backgroundColor: 'hsl(var(--primary)/0.1)', color: 'hsl(var(--primary))' }}>
                      {t.tag}
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* ── Expanded preview with slides ───────────────────────────────── */}
        {expanded && (
          <div className="rounded-xl overflow-hidden border" style={{ borderColor: 'hsl(var(--border))' }}>
            {/* Preview area */}
            <div className="relative" style={{ height: 360, backgroundColor: 'hsl(var(--muted)/0.25)' }}>
              <div className="absolute inset-4">
                <Layout slide={slideId} />
              </div>

              {/* Badges */}
              <div className="absolute top-5 left-5 flex items-center gap-2">
                <span className="px-2.5 py-1 text-xs font-semibold rounded-lg shadow-sm" style={{ backgroundColor: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', color: 'hsl(var(--foreground))' }}>
                  {TEMPLATES.find(t => t.id === selectedTemplate)?.name}
                </span>
                <span className="px-2 py-0.5 text-[10px] rounded-md" style={{ backgroundColor: 'hsl(var(--primary)/0.12)', color: 'hsl(var(--primary))' }}>
                  Live preview
                </span>
              </div>

              {/* Fullscreen button */}
              <button
                onClick={() => setFullscreen(true)}
                className="absolute top-5 right-5 p-2 rounded-lg shadow-sm transition-colors hover:bg-muted"
                style={{ backgroundColor: 'hsl(var(--card))', border: '1px solid hsl(var(--border))' }}
                title="Full-screen preview"
              >
                <Maximize2 className="w-3.5 h-3.5 text-muted-foreground" />
              </button>

              {/* Arrow navigation */}
              {slideIdx > 0 && (
                <button onClick={() => setSlideIdx(p => p - 1)} className="absolute left-5 top-1/2 -translate-y-1/2 p-1.5 rounded-full shadow-md hover:bg-muted transition-colors" style={{ backgroundColor: 'hsl(var(--card))', border: '1px solid hsl(var(--border))' }}>
                  <ChevronLeft className="w-4 h-4 text-foreground" />
                </button>
              )}
              {slideIdx < PAGE_SLIDES.length - 1 && (
                <button onClick={() => setSlideIdx(p => p + 1)} className="absolute right-5 top-1/2 -translate-y-1/2 p-1.5 rounded-full shadow-md hover:bg-muted transition-colors" style={{ backgroundColor: 'hsl(var(--card))', border: '1px solid hsl(var(--border))' }}>
                  <ChevronRight className="w-4 h-4 text-foreground" />
                </button>
              )}

              {/* Slide counter */}
              <div className="absolute bottom-4 right-5 text-[10px] text-muted-foreground font-mono">
                {slideIdx + 1} / {PAGE_SLIDES.length}
              </div>
            </div>

            {/* Page tabs */}
            <div className="flex overflow-x-auto border-t" style={{ borderColor: 'hsl(var(--border))', backgroundColor: 'hsl(var(--card))' }}>
              {PAGE_SLIDES.map((s, i) => (
                <button
                  key={s.id}
                  onClick={() => setSlideIdx(i)}
                  className="flex-shrink-0 px-3.5 py-2.5 text-xs font-medium transition-all whitespace-nowrap border-b-2"
                  style={{
                    borderColor: slideIdx === i ? 'hsl(var(--primary))' : 'transparent',
                    color: slideIdx === i ? 'hsl(var(--primary))' : 'hsl(var(--muted-foreground))',
                    backgroundColor: slideIdx === i ? 'hsl(var(--primary)/0.05)' : 'transparent',
                  }}
                >
                  {s.name}
                </button>
              ))}
            </div>
          </div>
        )}
      </section>

      {/* ── Section 2: Colour Palette ──────────────────────────────────────── */}
      <section
        className="rounded-xl border p-4 space-y-5"
        style={{ borderColor: 'hsl(var(--border))', backgroundColor: 'hsl(var(--card))' }}
      >
        <div>
          <h2 className="text-sm font-semibold text-foreground flex items-center gap-2">
            <Palette className="w-4 h-4" style={{ color: 'hsl(var(--primary))' }} />
            Brand Colour
          </h2>
          <p className="text-xs text-muted-foreground mt-0.5">
            Drives buttons, active states, hover effects, icons, and highlights across the entire UI
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* ── Left: swatch + inputs + sliders ───────────────────────────── */}
          <div className="space-y-4">
            {/* Swatch + label */}
            <div className="flex items-center gap-3">
              <div
                className="w-16 h-16 rounded-xl border-2 shadow-inner flex-shrink-0 transition-colors duration-200"
                style={{ backgroundColor: thumbHex, borderColor: 'hsl(var(--border))' }}
              />
              <div>
                <p className="text-sm font-semibold text-foreground">Primary Colour</p>
                <p className="text-xs text-muted-foreground">
                  HSL({hsl.h}°, {hsl.s}%, {hsl.l}%)
                </p>
                <p className="text-xs font-mono text-muted-foreground">{thumbHex.toUpperCase()}</p>
              </div>
            </div>

            {/* Hex input */}
            <div className="flex gap-2">
              <div
                className="flex-1 flex items-center gap-2 px-3 h-10 rounded-lg border text-sm"
                style={{ borderColor: 'hsl(var(--input))', backgroundColor: 'hsl(var(--background))' }}
              >
                <span className="text-muted-foreground text-sm font-mono">#</span>
                <input
                  type="text"
                  value={hexInput.replace('#', '')}
                  onChange={e => handleHexInput(`#${e.target.value}`)}
                  placeholder="1e3a5f"
                  maxLength={6}
                  className="flex-1 bg-transparent outline-none text-foreground font-mono text-sm"
                />
              </div>
              <button
                onClick={() => { navigator.clipboard.writeText(thumbHex); setCopied(true); setTimeout(() => setCopied(false), 1800); }}
                className="flex items-center gap-1.5 px-3 h-10 rounded-lg border text-xs font-medium transition-colors hover:bg-muted"
                style={{ borderColor: 'hsl(var(--input))' }}
              >
                {copied ? <Check className="w-3.5 h-3.5" style={{ color: 'hsl(var(--primary))' }} /> : <Copy className="w-3.5 h-3.5 text-muted-foreground" />}
              </button>
            </div>

            {/* Sliders */}
            <div className="space-y-3">
              <HSLSlider
                label="Hue" value={hsl.h} max={360}
                track="linear-gradient(to right,hsl(0,100%,50%),hsl(60,100%,50%),hsl(120,100%,50%),hsl(180,100%,50%),hsl(240,100%,50%),hsl(300,100%,50%),hsl(360,100%,50%))"
                thumb={thumbHex}
                onChange={v => applyColor({ ...hsl, h: v })}
              />
              <HSLSlider
                label="Saturation" value={hsl.s} max={100}
                track={`linear-gradient(to right,hsl(${hsl.h},0%,${hsl.l}%),hsl(${hsl.h},100%,${hsl.l}%))`}
                thumb={thumbHex}
                onChange={v => applyColor({ ...hsl, s: v })}
              />
              <HSLSlider
                label="Lightness" value={hsl.l} max={100}
                track={`linear-gradient(to right,hsl(${hsl.h},${hsl.s}%,8%),hsl(${hsl.h},${hsl.s}%,50%),hsl(${hsl.h},${hsl.s}%,96%))`}
                thumb={thumbHex}
                onChange={v => applyColor({ ...hsl, l: v })}
              />
            </div>
          </div>

          {/* ── Right: presets + tonal scale ──────────────────────────────── */}
          <div className="space-y-4">
            <div>
              <p className="text-sm font-medium text-foreground mb-2">Quick Presets</p>
              <div className="grid grid-cols-4 gap-2.5">
                {PRESET_COLORS.map(preset => {
                  const isActive = thumbHex.toLowerCase() === preset.hex.toLowerCase();
                  return (
                    <button
                      key={preset.hex}
                      onClick={() => { const p = hexToHSL(preset.hex); if (p) applyColor(p); }}
                      className="flex flex-col items-center gap-1.5 group"
                      title={preset.name}
                    >
                      <div
                        className="w-9 h-9 rounded-lg shadow-sm transition-transform duration-150 group-hover:scale-110 group-hover:shadow-md"
                        style={{
                          backgroundColor: preset.hex,
                          border: `2px solid ${isActive ? 'hsl(var(--foreground)/0.6)' : 'transparent'}`,
                          outline: isActive ? '2px solid hsl(var(--background))' : 'none',
                          outlineOffset: '1px',
                        }}
                      />
                      <span className="text-[9px] text-muted-foreground">{preset.name}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Tonal scale derived from current colour */}
            <div>
              <p className="text-xs font-medium text-muted-foreground mb-2">Tonal Scale</p>
              <div className="flex gap-1">
                {[95, 85, 72, 58, 45, 32, 20].map(l => (
                  <div
                    key={l}
                    className="flex-1 rounded-md cursor-pointer transition-transform hover:scale-y-110 origin-bottom"
                    style={{ height: 28, backgroundColor: `hsl(${hsl.h},${hsl.s}%,${l}%)` }}
                    title={`L: ${l}%`}
                    onClick={() => applyColor({ ...hsl, l })}
                  />
                ))}
              </div>
              <div className="flex justify-between text-[9px] text-muted-foreground mt-1">
                <span>Lighter</span>
                <span>Darker</span>
              </div>
            </div>

            {/* Colour harmony */}
            <div>
              <p className="text-xs font-medium text-muted-foreground mb-2">Complementary Palette</p>
              <div className="flex gap-1.5">
                {[
                  { label: 'Primary',   h: hsl.h,             s: hsl.s,               l: hsl.l },
                  { label: 'Light',     h: hsl.h,             s: Math.max(hsl.s - 15, 5), l: Math.min(hsl.l + 42, 94) },
                  { label: 'Muted',     h: hsl.h,             s: Math.max(hsl.s - 30, 4), l: Math.min(hsl.l + 68, 97) },
                  { label: 'Comp',      h: (hsl.h + 180) % 360, s: hsl.s,             l: hsl.l },
                  { label: 'Analogue',  h: (hsl.h + 30)  % 360, s: hsl.s,             l: hsl.l },
                ].map(c => (
                  <div key={c.label} className="flex flex-col items-center gap-1 flex-1">
                    <div
                      className="w-full rounded-md cursor-pointer transition-transform hover:scale-110"
                      style={{ height: 24, backgroundColor: `hsl(${c.h},${c.s}%,${c.l}%)` }}
                      onClick={() => applyColor({ h: c.h, s: c.s, l: c.l })}
                      title={`${c.label}: hsl(${c.h},${c.s}%,${c.l}%)`}
                    />
                    <span className="text-[8px] text-muted-foreground">{c.label}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ── Section 3: Distribution (Platform Admin + Consumer Admin) ─────── */}
      {(isPlatformAdmin || isConsumerAdmin) && (
        <DistributionSection
          isPlatformAdmin={isPlatformAdmin}
          mirrorOn={mirrorOn}
          setMirrorOn={setMirrorOn}
          selected={selected}
          setSelected={setSelected}
          toggleTarget={toggleConsumer}
          workspaces={workspaces}
          workspacesLoading={workspacesLoading}
        />
      )}

      {/* ── Section 4: Action bar ──────────────────────────────────────────── */}
      <div className="space-y-2 pt-1 pb-4">
        {applyError && (
          <p className="text-xs text-right" style={{ color: 'hsl(var(--destructive))' }}>
            {applyError}
          </p>
        )}
        <div className="flex items-center justify-between">
          <button
            onClick={() => {
              resetCSSToDefaults();
              const def = hexToHSL('#1e3a5f')!;
              applyColor(def);
            }}
            className="flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground transition-colors"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            Reset to defaults
          </button>

          <div className="flex items-center gap-2.5">
            {/* Preview */}
            <button
              onClick={() => { setExpanded(true); setFullscreen(true); }}
              className="flex items-center gap-1.5 h-9 px-4 rounded-lg border text-sm font-medium transition-colors hover:bg-muted"
              style={{ borderColor: 'hsl(var(--border))' }}
            >
              <Eye className="w-4 h-4" />
              Preview
            </button>

            {/* Apply */}
            <button
              onClick={handleApply}
              disabled={!canApply}
              className="flex items-center gap-1.5 h-9 px-5 rounded-lg text-sm font-semibold transition-all disabled:opacity-40 disabled:cursor-not-allowed"
              style={{
                backgroundColor: applied ? 'hsl(142 76% 36%)' : 'hsl(var(--primary))',
                color: 'hsl(var(--primary-foreground))',
              }}
            >
              {applying ? (
                <><RefreshCw className="w-4 h-4 animate-spin" /> Applying…</>
              ) : applied ? (
                <><Check className="w-4 h-4" /> Applied!</>
              ) : (
                <>
                  Apply Theme
                  {mirrorOn && selected.size > 0 && (
                    <span className="ml-1 px-1.5 py-0.5 text-[10px] rounded-full font-medium" style={{ backgroundColor: 'hsl(var(--primary-foreground)/0.2)' }}>
                      +{selected.size}
                    </span>
                  )}
                </>
              )}
            </button>
          </div>
        </div>
      </div>

      {/* ── Full-screen preview modal ──────────────────────────────────────── */}
      {fullscreen && (
        <div className="fixed inset-0 z-50 flex flex-col" style={{ backgroundColor: 'hsl(var(--background))' }}>
          {/* Modal header */}
          <div
            className="h-12 flex items-center gap-3 px-4 border-b flex-shrink-0"
            style={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))' }}
          >
            <Palette className="w-4 h-4" style={{ color: 'hsl(var(--primary))' }} />
            <span className="text-sm font-semibold text-foreground">Full-Screen Preview</span>
            <span className="text-xs text-muted-foreground">
              — {TEMPLATES.find(t => t.id === selectedTemplate)?.name}
            </span>
            {/* Slide tabs */}
            <div className="ml-4 flex gap-1 overflow-x-auto">
              {PAGE_SLIDES.map((s, i) => (
                <button
                  key={s.id}
                  onClick={() => setSlideIdx(i)}
                  className="flex-shrink-0 px-2.5 py-1 text-xs rounded-md transition-colors"
                  style={{
                    backgroundColor: slideIdx === i ? 'hsl(var(--primary)/0.12)' : 'transparent',
                    color: slideIdx === i ? 'hsl(var(--primary))' : 'hsl(var(--muted-foreground))',
                  }}
                >
                  {s.name}
                </button>
              ))}
            </div>
            <button
              onClick={() => setFullscreen(false)}
              className="ml-auto p-1.5 rounded-lg hover:bg-muted transition-colors"
            >
              <X className="w-4 h-4 text-muted-foreground" />
            </button>
          </div>

          {/* Full layout */}
          <div className="flex-1 p-6 overflow-hidden" style={{ backgroundColor: 'hsl(var(--muted)/0.2)' }}>
            <div className="h-full rounded-xl overflow-hidden shadow-2xl border" style={{ borderColor: 'hsl(var(--border))' }}>
              <Layout slide={slideId} />
            </div>
          </div>

          {/* Arrow nav */}
          <div className="h-12 flex items-center justify-center gap-4 border-t" style={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))' }}>
            <button onClick={() => setSlideIdx(p => Math.max(p - 1, 0))} disabled={slideIdx === 0} className="p-1.5 rounded-lg disabled:opacity-30 hover:bg-muted transition-colors">
              <ChevronLeft className="w-5 h-5 text-foreground" />
            </button>
            <span className="text-xs text-muted-foreground font-mono">{PAGE_SLIDES[slideIdx]?.name}  ({slideIdx + 1}/{PAGE_SLIDES.length})</span>
            <button onClick={() => setSlideIdx(p => Math.min(p + 1, PAGE_SLIDES.length - 1))} disabled={slideIdx === PAGE_SLIDES.length - 1} className="p-1.5 rounded-lg disabled:opacity-30 hover:bg-muted transition-colors">
              <ChevronRight className="w-5 h-5 text-foreground" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
