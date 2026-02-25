import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { 
  ThemeState, 
  ThemeConfig, 
  ThemeActions,
  HSLColor
} from '../config/theme-types';

// Helper function to generate theme ID
const generateThemeId = (): string => {
  return `theme_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
};

// Helper function to convert HSL to CSS variable format
export const hslToCssVar = (color: HSLColor): string => {
  return `${color.h} ${color.s}% ${color.l}%`;
};

// Helper function to convert CSS variable back to HSL
export const cssVarToHsl = (cssVar: string): HSLColor => {
  const [h, s, l] = cssVar.split(' ').map(val => {
    const num = parseFloat(val);
    return isNaN(num) ? 0 : num;
  });
  return { h, s, l };
};

// Default theme (Keycloak-like theme)
const defaultTheme: ThemeConfig = {
  metadata: {
    id: 'keycloak',
    name: 'Keycloak',
    description: 'Default Keycloak-like theme matching login pages',
    createdAt: new Date(),
    updatedAt: new Date(),
    isCustom: false,
    isDefault: true,
    tags: ['default', 'keycloak', 'blue']
  },
  colors: {
    primary: { h: 221, s: 83, l: 53 },  // Keycloak-like blue
    secondary: { h: 210, s: 40, l: 96.1 },
    background: { h: 0, s: 0, l: 100 },
    foreground: { h: 222.2, s: 84, l: 4.9 },
    success: { h: 142.1, s: 76.2, l: 36.3 },
    warning: { h: 35, s: 90, l: 50 },
    error: { h: 0, s: 84.2, l: 60.2 },
    info: { h: 221, s: 83, l: 53 },  // Same as primary
    border: { h: 214.3, s: 31.8, l: 91.4 },
    input: { h: 214.3, s: 31.8, l: 91.4 },
    ring: { h: 221, s: 83, l: 53 },  // Same as primary
    muted: { h: 210, s: 40, l: 96.1 },
    accent: { h: 210, s: 40, l: 96.1 },
    popover: { h: 0, s: 0, l: 100 },
    card: { h: 0, s: 0, l: 100 },
    'primary-foreground': { h: 210, s: 40, l: 98 },  // White-like
    'secondary-foreground': { h: 222.2, s: 47.4, l: 11.2 },
    'background-foreground': { h: 222.2, s: 84, l: 4.9 },
    'foreground-foreground': { h: 222.2, s: 84, l: 4.9 },
    'success-foreground': { h: 0, s: 0, l: 100 },
    'warning-foreground': { h: 0, s: 0, l: 100 },
    'error-foreground': { h: 210, s: 40, l: 98 },
    'info-foreground': { h: 0, s: 0, l: 100 },
    'muted-foreground': { h: 215.4, s: 16.3, l: 46.9 },
    'accent-foreground': { h: 222.2, s: 47.4, l: 11.2 },
    'popover-foreground': { h: 222.2, s: 84, l: 4.9 },
    'card-foreground': { h: 222.2, s: 84, l: 4.9 },
    // Additional text colors
    'text-primary': { h: 222.2, s: 84, l: 4.9 },
    'text-secondary': { h: 210, s: 40, l: 15.9 },
    'text-muted': { h: 215.4, s: 16.3, l: 46.9 },
    'text-accent': { h: 210, s: 40, l: 96.1 },
    'text-success': { h: 142.1, s: 76.2, l: 36.3 },
    'text-warning': { h: 35, s: 90, l: 50 },
    'text-error': { h: 0, s: 84.2, l: 60.2 },
    'text-link': { h: 221, s: 83, l: 53 },  // Same as primary
    'text-inverse': { h: 0, s: 0, l: 100 }
  },
  borderRadius: '0.5rem'
};

// Dark theme
const darkTheme: ThemeConfig = {
  metadata: {
    id: 'dark',
    name: 'Dark',
    description: 'Dark mode theme',
    createdAt: new Date(),
    updatedAt: new Date(),
    isCustom: false,
    tags: ['dark', 'contrast']
  },
  colors: {
    primary: { h: 210, s: 40, l: 98 },
    secondary: { h: 217.2, s: 32.6, l: 17.5 },
    background: { h: 222.2, s: 84, l: 4.9 },
    foreground: { h: 210, s: 40, l: 98 },
    success: { h: 142.1, s: 70.6, l: 45.3 },
    warning: { h: 20.5, s: 90.2, l: 48.2 },
    error: { h: 0, s: 62.8, l: 30.6 },
    info: { h: 217.2, s: 91.2, l: 59.8 },
    border: { h: 217.2, s: 32.6, l: 17.5 },
    input: { h: 217.2, s: 32.6, l: 17.5 },
    ring: { h: 212.7, s: 26.8, l: 83.9 },
    muted: { h: 217.2, s: 32.6, l: 17.5 },
    accent: { h: 217.2, s: 32.6, l: 17.5 },
    popover: { h: 222.2, s: 84, l: 4.9 },
    card: { h: 222.2, s: 84, l: 4.9 },
    'primary-foreground': { h: 222.2, s: 47.4, l: 11.2 },
    'secondary-foreground': { h: 210, s: 40, l: 98 },
    'background-foreground': { h: 210, s: 40, l: 98 },
    'foreground-foreground': { h: 210, s: 40, l: 98 },
    'success-foreground': { h: 0, s: 0, l: 100 },
    'warning-foreground': { h: 0, s: 0, l: 100 },
    'error-foreground': { h: 210, s: 40, l: 98 },
    'info-foreground': { h: 0, s: 0, l: 100 },
    'muted-foreground': { h: 215, s: 20.2, l: 65.1 },
    'accent-foreground': { h: 210, s: 40, l: 98 },
    'popover-foreground': { h: 210, s: 40, l: 98 },
    'card-foreground': { h: 210, s: 40, l: 98 },
    // Additional text colors
    'text-primary': { h: 210, s: 40, l: 98 },
    'text-secondary': { h: 217.2, s: 32.6, l: 67.5 },
    'text-muted': { h: 215, s: 20.2, l: 65.1 },
    'text-accent': { h: 210, s: 40, l: 98 },
    'text-success': { h: 142.1, s: 70.6, l: 45.3 },
    'text-warning': { h: 20.5, s: 90.2, l: 48.2 },
    'text-error': { h: 0, s: 62.8, l: 30.6 },
    'text-link': { h: 217.2, s: 91.2, l: 59.8 },
    'text-inverse': { h: 222.2, s: 84, l: 4.9 }
  },
  borderRadius: '0.5rem'
};

const useThemeStore = create<ThemeState & ThemeActions>()(
  persist(
    (set, get) => ({
      // State
      currentTheme: defaultTheme,
      availableThemes: [defaultTheme, darkTheme],
      customThemes: [],
      isThemeEditorOpen: false,
      previewTheme: null,

      // Actions
      setTheme: (themeId: string) => {
        const state = get();
        const theme = [...state.availableThemes, ...state.customThemes].find(t => t.metadata.id === themeId);
        if (theme) {
          set({ currentTheme: theme, previewTheme: null });
        }
      },

      createCustomTheme: (themeData) => {
        const newTheme: ThemeConfig = {
          metadata: {
            id: generateThemeId(),
            name: 'Custom Theme',
            description: 'User created theme',
            createdAt: new Date(),
            updatedAt: new Date(),
            isCustom: true,
            author: 'User'
          },
          ...themeData
        };

        set(state => ({
          customThemes: [...state.customThemes, newTheme],
          availableThemes: [...state.availableThemes, newTheme]
        }));

        return newTheme;
      },

      updateCustomTheme: (themeId: string, updates) => {
        set(state => ({
          customThemes: state.customThemes.map(theme => 
            theme.metadata.id === themeId 
              ? { 
                  ...theme, 
                  ...updates,
                  metadata: {
                    ...theme.metadata,
                    ...updates.metadata,
                    updatedAt: new Date()
                  }
                }
              : theme
          ),
          availableThemes: state.availableThemes.map(theme =>
            theme.metadata.id === themeId
              ? {
                  ...theme,
                  ...updates,
                  metadata: {
                    ...theme.metadata,
                    ...updates.metadata,
                    updatedAt: new Date()
                  }
                }
              : theme
          ),
          currentTheme: state.currentTheme.metadata.id === themeId
            ? {
                ...state.currentTheme,
                ...updates,
                metadata: {
                  ...state.currentTheme.metadata,
                  ...updates.metadata,
                  updatedAt: new Date()
                }
              }
            : state.currentTheme
        }));
      },

      deleteCustomTheme: (themeId: string) => {
        set(state => ({
          customThemes: state.customThemes.filter(t => t.metadata.id !== themeId),
          availableThemes: state.availableThemes.filter(t => t.metadata.id !== themeId),
          currentTheme: state.currentTheme.metadata.id === themeId 
            ? defaultTheme 
            : state.currentTheme,
          previewTheme: state.previewTheme?.metadata.id === themeId 
            ? null 
            : state.previewTheme
        }));
      },

      openThemeEditor: () => set({ isThemeEditorOpen: true }),
      closeThemeEditor: () => set({ isThemeEditorOpen: false }),
      
      setPreviewTheme: (theme) => set({ previewTheme: theme }),
      
      applyTheme: (theme) => {
        // Apply theme to document root
        const root = document.documentElement;
        Object.entries(theme.colors).forEach(([key, color]) => {
          const cssVar = `--${key.replace(/([A-Z])/g, '-$1').toLowerCase()}`;
          root.style.setProperty(cssVar, hslToCssVar(color));
        });
        
        // Set theme class for specific overrides
        root.className = root.className.replace(/theme-\w+/g, '');
        root.classList.add(`theme-${theme.metadata.id}`);
      }
    }),
    {
      name: 'theme-storage',
      partialize: (state) => ({
        currentTheme: state.currentTheme,
        customThemes: state.customThemes,
        availableThemes: state.availableThemes
      })
    }
  )
);

export default useThemeStore;