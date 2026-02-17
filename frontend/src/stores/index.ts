// Theme and Layout Store Exports

export { default as useThemeStore } from './theme-store';
export { default as useLayoutStore } from './layout-store';

// Re-export types
export type {
  ThemeState,
  ThemeConfig,
  ThemeActions,
  LayoutState,
  LayoutConfig,
  LayoutActions,
  HSLColor,
  ThemeColors,
  ThemeMetadata
} from '../config/theme-types';

// Re-export utilities
export {
  hslToCssVar,
  cssVarToHsl,
  generateThemeVariables,
  applyThemeVariables,
  removeThemeVariables,
  getCurrentThemeVariables,
  validateColorContrast,
  generateThemePreview,
  serializeTheme,
  deserializeTheme
} from '../styles/theme-utils';

// Re-export configurations
export { predefinedThemes, themeCategories, getThemesByCategory, generateThemeVariation } from '../config/themes';
export { predefinedLayouts, layoutTemplates, layoutCategories, getLayoutsByCategory } from '../config/layouts';
export {
  getLayoutClasses,
  getSidebarClasses,
  getMainContentClasses,
  getHeaderClasses,
  getFooterClasses,
  generateLayoutVariables
} from '../config/layouts';