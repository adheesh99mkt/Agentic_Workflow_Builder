import { ThemeConfig, HSLColor, CSSVariables } from '../config/theme-types';

// Convert HSL color to CSS variable value
export const hslToCssVar = (color: HSLColor): string => {
  return `${color.h} ${color.s}% ${color.l}%`;
};

// Convert CSS variable back to HSL color
export const cssVarToHsl = (cssVar: string): HSLColor => {
  const [h, s, l] = cssVar.split(' ').map(val => {
    const num = parseFloat(val);
    return isNaN(num) ? 0 : num;
  });
  return { h, s, l };
};

// Generate all CSS variables for a theme
export const generateThemeVariables = (theme: ThemeConfig): CSSVariables => {
  const variables: CSSVariables = {} as CSSVariables;
  
  // Generate CSS variables for all colors
  Object.entries(theme.colors).forEach(([key, color]) => {
    const cssVarName = `--${key.replace(/([A-Z])/g, '-$1').toLowerCase()}`;
    variables[cssVarName as keyof CSSVariables] = hslToCssVar(color);
  });
  
  // Ensure ring color matches primary color for consistent focus styling
  if (theme.colors.primary) {
    variables['--ring'] = hslToCssVar(theme.colors.primary);
  }
  
  // Add theme-specific variables
  variables['--theme-border-radius'] = theme.borderRadius || '0.5rem';
  variables['--theme-font-size'] = theme.fontSize || '1rem';
  variables['--theme-class'] = `theme-${theme.metadata.id}`;
  
  // Add shadow variables if defined
  if (theme.shadows) {
    Object.entries(theme.shadows).forEach(([key, value]) => {
      variables[`--theme-shadow-${key}` as keyof CSSVariables] = value;
    });
  }
  
  return variables;
};

// Apply theme variables to document root
export const applyThemeVariables = (variables: CSSVariables): void => {
  const root = document.documentElement;

  Object.entries(variables).forEach(([key, value]) => {
    root.style.setProperty(key, value);
  });

  // Add theme class for specific overrides
  const themeClass = Array.from(root.classList).find(cls => cls.startsWith('theme-'));
  if (themeClass) {
    root.classList.remove(themeClass);
  }
  
  // Add the new theme class (assuming it's passed in the variables)
  const newThemeClass = variables['--theme-class'] as string;
  if (newThemeClass) {
    root.classList.add(newThemeClass);
  }
};

// Remove theme variables from document
export const removeThemeVariables = (theme: ThemeConfig): void => {
  const root = document.documentElement;
  const variables = generateThemeVariables(theme);
  
  Object.keys(variables).forEach(key => {
    root.style.removeProperty(key);
  });
};

// Get current theme variables from document
export const getCurrentThemeVariables = (): CSSVariables => {
  const root = document.documentElement;
  const variables: CSSVariables = {} as CSSVariables;
  
  // Get all CSS variables that start with --theme or --primary, --secondary, etc.
  const computedStyle = getComputedStyle(root);
  
  for (let i = 0; i < computedStyle.length; i++) {
    const property = computedStyle[i];
    if (property.startsWith('--') && (
      property.includes('theme') || 
      property.includes('primary') ||
      property.includes('secondary') ||
      property.includes('background') ||
      property.includes('foreground') ||
      property.includes('success') ||
      property.includes('warning') ||
      property.includes('error') ||
      property.includes('info')
    )) {
      variables[property as keyof CSSVariables] = computedStyle.getPropertyValue(property);
    }
  }
  
  return variables;
};

// Validate theme color contrast for accessibility
export const validateColorContrast = (backgroundColor: HSLColor, foregroundColor: HSLColor): {
  ratio: number;
  isValid: boolean;
  level: 'AA' | 'AAA' | 'fail';
} => {
  // Convert HSL to RGB for contrast calculation
  const bgRgb = hslToRgb(backgroundColor);
  const fgRgb = hslToRgb(foregroundColor);
  
  // Calculate luminance
  const bgLuminance = calculateLuminance(bgRgb);
  const fgLuminance = calculateLuminance(fgRgb);
  
  // Calculate contrast ratio
  const ratio = (Math.max(bgLuminance, fgLuminance) + 0.05) / (Math.min(bgLuminance, fgLuminance) + 0.05);
  
  // Determine WCAG level
  let level: 'AA' | 'AAA' | 'fail' = 'fail';
  if (ratio >= 7) {
    level = 'AAA';
  } else if (ratio >= 4.5) {
    level = 'AA';
  }
  
  return {
    ratio: Math.round(ratio * 100) / 100,
    isValid: ratio >= 4.5,
    level
  };
};

// Helper functions for color conversion
const hslToRgb = (hsl: HSLColor): { r: number; g: number; b: number } => {
  const h = hsl.h / 360;
  const s = hsl.s / 100;
  const l = hsl.l / 100;
  
  const hue2rgb = (p: number, q: number, t: number): number => {
    if (t < 0) t += 1;
    if (t > 1) t -= 1;
    if (t < 1/6) return p + (q - p) * 6 * t;
    if (t < 1/2) return q;
    if (t < 2/3) return p + (q - p) * (2/3 - t) * 6;
    return p;
  };
  
  if (s === 0) {
    const gray = Math.round(l * 255);
    return { r: gray, g: gray, b: gray };
  }
  
  const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
  const p = 2 * l - q;
  
  return {
    r: Math.round(hue2rgb(p, q, h + 1/3) * 255),
    g: Math.round(hue2rgb(p, q, h) * 255),
    b: Math.round(hue2rgb(p, q, h - 1/3) * 255)
  };
};

const calculateLuminance = (rgb: { r: number; g: number; b: number }): number => {
  const [r, g, b] = [rgb.r / 255, rgb.g / 255, rgb.b / 255];
  
  const adjust = (c: number): number => {
    return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  };
  
  return 0.2126 * adjust(r) + 0.7152 * adjust(g) + 0.0722 * adjust(b);
};

// Generate theme preview CSS
export const generateThemePreview = (theme: ThemeConfig): string => {
  const variables = generateThemeVariables(theme);
  const cssVars = Object.entries(variables)
    .map(([key, value]) => `  ${key}: ${value};`)
    .join('\n');
  
  return `
:root {
${cssVars}
}`;
};

// Theme serialization/deserialization
export const serializeTheme = (theme: ThemeConfig): string => {
  return JSON.stringify(theme, (key, value) => {
    if (key === 'createdAt' || key === 'updatedAt') {
      return value instanceof Date ? value.toISOString() : value;
    }
    return value;
  });
};

export const deserializeTheme = (themeString: string): ThemeConfig => {
  return JSON.parse(themeString, (key, value) => {
    if (key === 'createdAt' || key === 'updatedAt') {
      return new Date(value);
    }
    return value;
  });
};