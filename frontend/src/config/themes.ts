import { ThemeConfig } from '../config/theme-types';
import { professionalThemes, professionalThemeCategories, getProfessionalThemesByCategory } from './professional-themes';

// Export professional themes as the main theme collection
export const predefinedThemes: ThemeConfig[] = professionalThemes;
export const themeCategories = professionalThemeCategories;
export const getThemesByCategory = getProfessionalThemesByCategory;

// Function to generate theme variations
export const generateThemeVariation = (baseTheme: ThemeConfig, hueShift: number): ThemeConfig => {
  const shiftedColors = Object.entries(baseTheme.colors).reduce((acc, [key, color]) => {
    const shiftedColor = {
      ...color,
      h: (color.h + hueShift) % 360
    };
    return { ...acc, [key]: shiftedColor };
  }, {} as Record<string, import('../config/theme-types').HSLColor>);

  return {
    ...baseTheme,
    metadata: {
      ...baseTheme.metadata,
      id: `${baseTheme.metadata.id}-${hueShift}`,
      name: `${baseTheme.metadata.name} ${hueShift}°`,
      isDefault: false,
      isCustom: true,
      tags: [...(baseTheme.metadata.tags || []), 'variation']
    },
    colors: shiftedColors as import('../config/theme-types').ThemeColors
  };
};