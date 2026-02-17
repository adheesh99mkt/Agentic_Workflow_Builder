// Theme and Layout Type Definitions

// HSL Color representation
export interface HSLColor {
  h: number; // Hue (0-360)
  s: number; // Saturation (0-100)
  l: number; // Lightness (0-100)
}

// Theme color palette structure
export interface ThemeColors {
  // Core colors
  primary: HSLColor;
  secondary: HSLColor;
  background: HSLColor;
  foreground: HSLColor;
  
  // Semantic colors
  success: HSLColor;
  warning: HSLColor;
  error: HSLColor;
  info: HSLColor;
  
  // UI Component colors
  border: HSLColor;
  input: HSLColor;
  ring: HSLColor;
  muted: HSLColor;
  accent: HSLColor;
  popover: HSLColor;
  card: HSLColor;
  
  // Text colors
  'primary-foreground': HSLColor;
  'secondary-foreground': HSLColor;
  'background-foreground': HSLColor;
  'foreground-foreground': HSLColor;
  'success-foreground': HSLColor;
  'warning-foreground': HSLColor;
  'error-foreground': HSLColor;
  'info-foreground': HSLColor;
  'muted-foreground': HSLColor;
  'accent-foreground': HSLColor;
  'popover-foreground': HSLColor;
  'card-foreground': HSLColor;
  
  // Additional text colors
  'text-primary': HSLColor;
  'text-secondary': HSLColor;
  'text-muted': HSLColor;
  'text-accent': HSLColor;
  'text-success': HSLColor;
  'text-warning': HSLColor;
  'text-error': HSLColor;
  'text-link': HSLColor;
  'text-inverse': HSLColor;
}

// Theme metadata
export interface ThemeMetadata {
  id: string;
  name: string;
  description?: string;
  author?: string;
  createdAt: Date;
  updatedAt: Date;
  isCustom: boolean;
  isDefault?: boolean;
  tags?: string[];
}

// Complete theme configuration
export interface ThemeConfig {
  metadata: ThemeMetadata;
  colors: ThemeColors;
  borderRadius?: string;
  fontSize?: string;
  shadows?: Record<string, string>;
}

// Layout configuration types
export interface BreakpointConfig {
  sm: string;  // 640px
  md: string;  // 768px
  lg: string;  // 1024px
  xl: string;  // 1280px
  '2xl': string; // 1536px
}

export interface SpacingConfig {
  unit: string; // Base spacing unit (e.g., '0.25rem')
  scale: number[]; // Spacing scale multipliers
  padding: {
    xs: string;
    sm: string;
    md: string;
    lg: string;
    xl: string;
  };
  margin: {
    xs: string;
    sm: string;
    md: string;
    lg: string;
    xl: string;
  };
}

export interface LayoutTemplate {
  id: string;
  name: string;
  description: string;
  structure: {
    header?: boolean;
    sidebar?: 'left' | 'right' | 'none';
    footer?: boolean;
    navigation?: 'top' | 'side' | 'both' | 'none';
  };
  responsive: {
    mobile: string;    // Classes for mobile
    tablet: string;    // Classes for tablet
    desktop: string;   // Classes for desktop
  };
}

export interface LayoutConfig {
  id: string;
  name: string;
  template: LayoutTemplate;
  breakpoints: BreakpointConfig;
  spacing: SpacingConfig;
  customClasses?: Record<string, string>;
}

// Theme store state
export interface ThemeState {
  currentTheme: ThemeConfig;
  availableThemes: ThemeConfig[];
  customThemes: ThemeConfig[];
  isThemeEditorOpen: boolean;
  previewTheme: ThemeConfig | null;
}

// Layout store state
export interface LayoutState {
  currentLayout: LayoutConfig;
  availableLayouts: LayoutConfig[];
  layoutPreferences: Record<string, unknown>;
  isLayoutEditorOpen: boolean;
  previewLayout: LayoutConfig | null;
}

// Utility types
export type ColorVariable = `--${string}`;
export type CSSVariables = Record<ColorVariable, string>;

// Theme actions
export interface ThemeActions {
  setTheme: (themeId: string) => void;
  createCustomTheme: (theme: Omit<ThemeConfig, 'metadata'>) => ThemeConfig;
  updateCustomTheme: (themeId: string, updates: Partial<ThemeConfig>) => void;
  deleteCustomTheme: (themeId: string) => void;
  openThemeEditor: () => void;
  closeThemeEditor: () => void;
  setPreviewTheme: (theme: ThemeConfig | null) => void;
  applyTheme: (theme: ThemeConfig) => void;
}

// Layout actions
export interface LayoutActions {
  setLayout: (layoutId: string) => void;
  updateLayout: (layoutId: string, updates: Partial<LayoutConfig>) => void;
  openLayoutEditor: () => void;
  closeLayoutEditor: () => void;
  setPreviewLayout: (layout: LayoutConfig | null) => void;
  applyLayout: (layout: LayoutConfig) => void;
}

// Combined store
export interface AppState {
  theme: ThemeState & ThemeActions;
  layout: LayoutState & LayoutActions;
}