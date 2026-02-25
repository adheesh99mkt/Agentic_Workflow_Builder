/* eslint-disable react-refresh/only-export-components */
import React, { useEffect } from 'react';
import useThemeStore from '../../stores/theme-store';
import useLayoutStore from '../../stores/layout-store';
import { generateThemeVariables, applyThemeVariables } from '../../styles/theme-utils';
import { useAuthStore } from '../../lib/auth';
import { themeService } from '../../services/themeService';
import '../../styles/text-colors.css';

interface ThemeProviderProps {
  children: React.ReactNode;
}

/** Applies the workspace primary colour into all derived CSS vars (mirrors ThemePage logic). */
function applyWorkspacePrimaryHsl(primaryHsl: string) {
  const parts = primaryHsl.trim().split(/\s+/);
  if (parts.length !== 3) return;
  const h = parseFloat(parts[0]);
  const s = parseFloat(parts[1]);
  const l = parseFloat(parts[2]);
  if (isNaN(h) || isNaN(s) || isNaN(l)) return;
  const root = document.documentElement;
  root.style.setProperty('--primary', `${h} ${s}% ${l}%`);
  root.style.setProperty('--primary-foreground', l > 55 ? '222.2 47.4% 11.2%' : '210 40% 98%');
  root.style.setProperty('--ring', `${h} ${s}% ${l}%`);
  const accentL = Math.min(l + 55, 96);
  const accentS = Math.max(s - 25, 5);
  root.style.setProperty('--accent', `${h} ${accentS}% ${accentL}%`);
  root.style.setProperty('--accent-foreground', `${h} ${s}% ${Math.max(l - 10, 8)}%`);
  root.style.setProperty('--secondary', `${h} ${Math.max(s - 35, 4)}% ${Math.min(l + 70, 97)}%`);
  root.style.setProperty('--secondary-foreground', `${h} ${s}% ${Math.max(l - 5, 12)}%`);
}

export const ThemeProvider: React.FC<ThemeProviderProps> = ({ children }) => {
  const { currentTheme, applyTheme } = useThemeStore();
  const { currentLayout, applyLayout } = useLayoutStore();
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);

  // Apply theme when it changes
  useEffect(() => {
    const variables = generateThemeVariables(currentTheme);
    applyThemeVariables(variables);

    // Apply theme class to root element
    const root = document.documentElement;
    const themeClass = `theme-${currentTheme.metadata.id}`;

    // Remove existing theme classes
    const existingThemeClasses = Array.from(root.classList).filter(cls =>
      cls.startsWith('theme-') && cls !== themeClass
    );
    root.classList.remove(...existingThemeClasses);

    // Add current theme class
    root.classList.add(themeClass);

    // Store theme in localStorage for persistence
    localStorage.setItem('current-theme', currentTheme.metadata.id);
  }, [currentTheme, applyTheme]);

  // Apply layout when it changes
  useEffect(() => {
    applyLayout(currentLayout);

    // Store layout in localStorage for persistence
    localStorage.setItem('current-layout', currentLayout.id);
  }, [currentLayout, applyLayout]);

  // Initialize theme and layout on mount
  useEffect(() => {
    const savedLayoutId = localStorage.getItem('current-layout');

    // Always use keycloak theme as default
    const keycloakTheme = useThemeStore.getState().availableThemes.find(t => t.metadata.id === 'keycloak');
    if (keycloakTheme) {
      useThemeStore.getState().setTheme(keycloakTheme.metadata.id);
      localStorage.setItem('current-theme', 'keycloak');
    } else {
      // Fallback to default theme if keycloak theme not found
      const defaultTheme = useThemeStore.getState().availableThemes.find(t => t.metadata.isDefault);
      if (defaultTheme) {
        useThemeStore.getState().setTheme(defaultTheme.metadata.id);
        localStorage.setItem('current-theme', defaultTheme.metadata.id);
      }
    }

    if (savedLayoutId) {
      useLayoutStore.getState().setLayout(savedLayoutId);
    }

    // Fast paint: restore cached workspace colour immediately (before API responds)
    const cachedHsl = localStorage.getItem('workspace-primary-hsl');
    if (cachedHsl) applyWorkspacePrimaryHsl(cachedHsl);
  }, []);

  // Fetch workspace theme from backend when authenticated and apply it globally
  useEffect(() => {
    if (!isAuthenticated) return;
    themeService.getCurrent()
      .then((config) => {
        if (config?.primary_hsl) {
          applyWorkspacePrimaryHsl(config.primary_hsl);
          localStorage.setItem('workspace-primary-hsl', config.primary_hsl);
        }
        if (config?.template) {
          localStorage.setItem('workspace-theme-template', config.template);
        }
      })
      .catch(() => {
        // Silently ignore — cached colour already applied above
      });
  }, [isAuthenticated]);

  return (
    <div className="theme-provider">
      {children}
    </div>
  );
};

// Hook to use theme context
export const useTheme = () => {
  const themeStore = useThemeStore();
  const layoutStore = useLayoutStore();
  
  return {
    // Theme state
    currentTheme: themeStore.currentTheme,
    availableThemes: themeStore.availableThemes,
    customThemes: themeStore.customThemes,
    isThemeEditorOpen: themeStore.isThemeEditorOpen,
    previewTheme: themeStore.previewTheme,
    
    // Theme actions
    setTheme: themeStore.setTheme,
    createCustomTheme: themeStore.createCustomTheme,
    updateCustomTheme: themeStore.updateCustomTheme,
    deleteCustomTheme: themeStore.deleteCustomTheme,
    openThemeEditor: themeStore.openThemeEditor,
    closeThemeEditor: themeStore.closeThemeEditor,
    setPreviewTheme: themeStore.setPreviewTheme,
    applyTheme: themeStore.applyTheme,
    
    // Layout state
    currentLayout: layoutStore.currentLayout,
    availableLayouts: layoutStore.availableLayouts,
    layoutPreferences: layoutStore.layoutPreferences,
    isLayoutEditorOpen: layoutStore.isLayoutEditorOpen,
    previewLayout: layoutStore.previewLayout,
    
    // Layout actions
    setLayout: layoutStore.setLayout,
    updateLayout: layoutStore.updateLayout,
    openLayoutEditor: layoutStore.openLayoutEditor,
    closeLayoutEditor: layoutStore.closeLayoutEditor,
    setPreviewLayout: layoutStore.setPreviewLayout,
    applyLayout: layoutStore.applyLayout,
  };
};

export default ThemeProvider;