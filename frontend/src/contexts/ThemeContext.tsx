import React, { createContext, useContext, ReactNode } from 'react';
import useThemeStore from '../stores/theme-store';
import { ThemeState, ThemeActions } from '../config/theme-types';

// Create the theme context
interface ThemeContextType extends ThemeState, ThemeActions {
  // Additional context-specific methods
  applyCurrentTheme: () => void;
  getThemeVariable: (variableName: string) => string;
  isDarkTheme: boolean;
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

// Theme Provider Component
interface ThemeProviderProps {
  children: ReactNode;
}

export const ThemeProvider: React.FC<ThemeProviderProps> = ({ children }) => {
  // Get all state and actions from Zustand store
  const themeStore = useThemeStore();
  
  // Enhanced context value with additional utilities
  const contextValue: ThemeContextType = {
    ...themeStore,
    
    // Apply current theme to document
    applyCurrentTheme: () => {
      themeStore.applyTheme(themeStore.currentTheme);
    },
    
    // Get CSS variable value
    getThemeVariable: (variableName: string) => {
      const root = document.documentElement;
      return getComputedStyle(root).getPropertyValue(`--${variableName}`).trim();
    },
    
    // Check if current theme is dark
    isDarkTheme: themeStore.currentTheme.metadata.id === 'dark' || 
                 themeStore.currentTheme.colors.background.l < 50
  };

  return (
    <ThemeContext.Provider value={contextValue}>
      {children}
    </ThemeContext.Provider>
  );
};

// Custom hook to use theme context
export const useTheme = (): ThemeContextType => {
  const context = useContext(ThemeContext);
  if (context === undefined) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
};

// Hook for theme variables (for direct CSS variable access)
export const useThemeVariables = () => {
  const { currentTheme } = useTheme();
  
  // Generate CSS variables object
  const cssVariables = React.useMemo(() => {
    const vars: Record<string, string> = {};
    Object.entries(currentTheme.colors).forEach(([key, color]) => {
      const cssVar = `--${key.replace(/([A-Z])/g, '-$1').toLowerCase()}`;
      vars[cssVar] = `${color.h} ${color.s}% ${color.l}%`;
    });
    return vars;
  }, [currentTheme]);
  
  return cssVariables;
};

// Hook for theme classes
export const useThemeClasses = () => {
  const { currentTheme } = useTheme();
  
  return React.useMemo(() => ({
    themeClass: `theme-${currentTheme.metadata.id}`,
    isDark: currentTheme.metadata.id === 'dark' || currentTheme.colors.background.l < 50
  }), [currentTheme]);
};

// Hook for theme switching with smooth transitions
export const useThemeSwitcher = () => {
  const { setTheme, applyTheme, currentTheme } = useTheme();
  
  const switchTheme = React.useCallback((themeId: string) => {
    setTheme(themeId);
    // Apply theme after state update
    setTimeout(() => {
      const newTheme = useThemeStore.getState().currentTheme;
      applyTheme(newTheme);
    }, 0);
  }, [setTheme, applyTheme]);
  
  return {
    switchTheme,
    currentThemeId: currentTheme.metadata.id
  };
};

// Hook for theme observation (responds to system theme changes)
export const useSystemThemeObserver = () => {
  const { switchTheme } = useThemeSwitcher();
  
  React.useEffect(() => {
    const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
    
    const handleChange = (e: MediaQueryListEvent) => {
      if (e.matches) {
        switchTheme('dark');
      } else {
        switchTheme('primary');
      }
    };
    
    mediaQuery.addEventListener('change', handleChange);
    
    // Cleanup
    return () => {
      mediaQuery.removeEventListener('change', handleChange);
    };
  }, [switchTheme]);
};

// Hook for theme persistence
export const useThemePersistence = () => {
  const { currentTheme } = useTheme();
  
  React.useEffect(() => {
    // Save to localStorage
    localStorage.setItem('current-theme-id', currentTheme.metadata.id);
    
    // Apply theme to document
    const root = document.documentElement;
    Object.entries(currentTheme.colors).forEach(([key, color]) => {
      const cssVar = `--${key.replace(/([A-Z])/g, '-$1').toLowerCase()}`;
      root.style.setProperty(cssVar, `${color.h} ${color.s}% ${color.l}%`);
    });
    
    // Update theme class
    root.className = root.className.replace(/theme-\w+/g, '');
    root.classList.add(`theme-${currentTheme.metadata.id}`);
  }, [currentTheme]);
};

export default ThemeProvider;