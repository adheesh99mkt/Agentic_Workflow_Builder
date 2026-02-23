/* eslint-disable react-refresh/only-export-components */
import React, { useEffect } from 'react';
import useThemeStore from '../../stores/theme-store';
import useLayoutStore from '../../stores/layout-store';
import { generateThemeVariables, applyThemeVariables } from '../../styles/theme-utils';
import '../../styles/text-colors.css';

interface ThemeProviderProps {
  children: React.ReactNode;
}

export const ThemeProvider: React.FC<ThemeProviderProps> = ({ children }) => {
  const { currentTheme, applyTheme } = useThemeStore();
  const { currentLayout, applyLayout } = useLayoutStore();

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
    const savedThemeId = localStorage.getItem('current-theme');
    const savedLayoutId = localStorage.getItem('current-layout');
    
    if (savedThemeId) {
      useThemeStore.getState().setTheme(savedThemeId);
    } else {
      // Apply default theme if none is saved
      const defaultTheme = useThemeStore.getState().availableThemes.find(t => t.metadata.isDefault);
      if (defaultTheme) {
        useThemeStore.getState().setTheme(defaultTheme.metadata.id);
      }
    }
    
    if (savedLayoutId) {
      useLayoutStore.getState().setLayout(savedLayoutId);
    }
  }, []);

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