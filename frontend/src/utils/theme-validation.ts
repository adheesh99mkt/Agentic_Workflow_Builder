// Professional Theme Validation Utility
// Ensures all themes maintain professional, accessible color schemes

import { ThemeConfig, HSLColor } from '../config/theme-types';

// Professional color palette guidelines
const PROFESSIONAL_COLOR_GUIDELINES = {
  // Light theme base values
  light: {
    background: { h: 0, s: 0, l: 100 }, // Pure white
    foreground: { h: 220, s: 15, l: 15 }, // Dark gray
    primary: { h: 210, s: 90, l: 45 }, // Professional blue
    secondary: { h: 210, s: 20, l: 95 }, // Light blue-gray
    success: { h: 120, s: 60, l: 35 }, // Professional green
    warning: { h: 40, s: 85, l: 50 }, // Amber/orange
    error: { h: 0, s: 70, l: 50 }, // Professional red
    info: { h: 200, s: 80, l: 45 } // Professional blue
  },
  
  // Dark theme base values
  dark: {
    background: { h: 220, s: 15, l: 10 }, // Dark gray
    foreground: { h: 210, s: 20, l: 90 }, // Light gray
    primary: { h: 210, s: 90, l: 60 }, // Bright blue
    secondary: { h: 210, s: 15, l: 20 }, // Dark blue-gray
    success: { h: 120, s: 60, l: 50 }, // Bright green
    warning: { h: 40, s: 85, l: 60 }, // Bright amber
    error: { h: 0, s: 70, l: 60 }, // Bright red
    info: { h: 200, s: 80, l: 60 } // Bright blue
  }
};

// WCAG contrast requirements
const CONTRAST_RATIOS = {
  normal: 4.5, // Minimum for normal text
  large: 3.0, // Minimum for large text
  enhanced: 7.0 // Enhanced accessibility
};

// Validate theme color contrast
export const validateThemeContrast = (theme: ThemeConfig): boolean => {
  const backgroundColor = theme.colors.background;
  const foregroundColor = theme.colors.foreground;
  
  // Convert HSL to RGB for contrast calculation
  const bgRgb = hslToRgb(backgroundColor);
  const fgRgb = hslToRgb(foregroundColor);
  
  // Calculate luminance
  const bgLuminance = calculateLuminance(bgRgb);
  const fgLuminance = calculateLuminance(fgRgb);
  
  // Calculate contrast ratio
  const ratio = (Math.max(bgLuminance, fgLuminance) + 0.05) / (Math.min(bgLuminance, fgLuminance) + 0.05);
  
  return ratio >= CONTRAST_RATIOS.normal;
};

// Validate professional color ranges
export const validateProfessionalColors = (theme: ThemeConfig): { isValid: boolean; issues: string[] } => {
  const issues: string[] = [];
  
  // Validate hue ranges for professional appearance
  const hueRanges = {
    primary: { min: 200, max: 240 }, // Blue range
    success: { min: 100, max: 140 }, // Green range
    warning: { min: 30, max: 60 }, // Amber range
    error: { min: 0, max: 20 }, // Red range
    info: { min: 190, max: 220 } // Blue range
  };
  
  Object.entries(hueRanges).forEach(([colorName, range]) => {
    const color = theme.colors[colorName as keyof typeof theme.colors] as HSLColor;
    if (color && (color.h < range.min || color.h > range.max)) {
      issues.push(`${colorName} hue ${color.h}° is outside professional range ${range.min}-${range.max}°`);
    }
  });
  
  // Validate saturation levels (not too vibrant)
  Object.entries(theme.colors).forEach(([key, color]) => {
    if (typeof color === 'object' && 's' in color) {
      const hslColor = color as HSLColor;
      if (hslColor.s > 95) {
        issues.push(`${key} saturation ${hslColor.s}% is too high for professional use`);
      }
    }
  });
  
  return {
    isValid: issues.length === 0,
    issues
  };
};

// Generate professional theme from base colors
export const generateProfessionalTheme = (
  baseColors: Partial<Record<keyof ThemeConfig['colors'], HSLColor>>,
  isDark: boolean = false
): ThemeConfig => {
  const guidelines = isDark ? PROFESSIONAL_COLOR_GUIDELINES.dark : PROFESSIONAL_COLOR_GUIDELINES.light;
  
  // Start with base colors or guidelines
  const colors: Partial<ThemeConfig['colors']> = {
    ...guidelines,
    ...baseColors
  };
  
  // Generate derived colors
  const derivedColors = {
    // Background variants
    background: colors.background || guidelines.background,
    card: adjustLightness(colors.background || guidelines.background, isDark ? 5 : -2),
    popover: adjustLightness(colors.background || guidelines.background, isDark ? 8 : -3),
    
    // Text colors
    'text-primary': colors.foreground || guidelines.foreground,
    'text-secondary': adjustLightness(colors.foreground || guidelines.foreground, isDark ? -20 : 20),
    'text-muted': adjustLightness(colors.foreground || guidelines.foreground, isDark ? -40 : 40),
    'text-accent': colors.primary || guidelines.primary,
    'text-success': colors.success || guidelines.success,
    'text-warning': colors.warning || guidelines.warning,
    'text-error': colors.error || guidelines.error,
    'text-link': colors.primary || guidelines.primary,
    'text-inverse': isDark ? 
      { h: 0, s: 0, l: 100 } : // White for dark backgrounds
      { h: 0, s: 0, l: 0 } // Black for light backgrounds
  };
  
  // Merge all colors
  const completeColors = {
    ...colors,
    ...derivedColors
  } as ThemeConfig['colors'];
  
  return {
    metadata: {
      id: isDark ? 'professional-dark' : 'professional-light',
      name: isDark ? 'Professional Dark' : 'Professional Light',
      description: 'Professional color scheme with proper contrast and accessibility',
      createdAt: new Date(),
      updatedAt: new Date(),
      isCustom: true,
      isDefault: false
    },
    colors: completeColors,
    borderRadius: '0.375rem' // 6px - professional standard
  };
};

// Helper functions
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

const adjustLightness = (color: HSLColor, adjustment: number): HSLColor => {
  return {
    h: color.h,
    s: color.s,
    l: Math.max(0, Math.min(100, color.l + adjustment))
  };
};

// Theme migration utility
export const migrateToProfessionalTheme = (existingTheme: ThemeConfig): ThemeConfig => {
  const isDark = existingTheme.colors.background.l < 50;
  const guidelines = isDark ? PROFESSIONAL_COLOR_GUIDELINES.dark : PROFESSIONAL_COLOR_GUIDELINES.light;
  
  // Preserve custom colors but ensure they meet professional standards
  const migratedColors = { ...existingTheme.colors };
  
  // Ensure base colors meet professional guidelines
  Object.entries(guidelines).forEach(([key, guidelineColor]) => {
    if (!(key in migratedColors)) {
      migratedColors[key as keyof typeof migratedColors] = guidelineColor;
    }
  });
  
  return {
    ...existingTheme,
    metadata: {
      ...existingTheme.metadata,
      name: `${existingTheme.metadata.name} (Professional)`,
      description: 'Migrated to professional color scheme',
      updatedAt: new Date()
    },
    colors: migratedColors
  };
};

export default {
  validateThemeContrast,
  validateProfessionalColors,
  generateProfessionalTheme,
  migrateToProfessionalTheme
};