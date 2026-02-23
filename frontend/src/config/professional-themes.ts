// Professional Enterprise Theme Palette
// Colors specifically designed for business/corporate software applications

import { ThemeConfig } from '../config/theme-types';

// Professional color guidelines for enterprise software
const PROFESSIONAL_PALETTE = {
  // Primary blues (trust, professionalism)
  primary: [
    { name: 'Corporate Blue', h: 221, s: 83, l: 53 }, // Tailwind blue-600 #2563eb
    { name: 'Navy Blue', h: 221, s: 83, l: 43 },     // Tailwind blue-700 #1d4ed8
    { name: 'Steel Blue', h: 207, s: 90, l: 54 },    // #0ea5e9
    { name: 'Slate Blue', h: 230, s: 85, l: 65 }     // #60a5fa
  ],
  
  // Secondary neutrals (balance, readability)
  secondary: [
    { name: 'Cool Gray', h: 210, s: 15, l: 95 },     // #f1f5f9
    { name: 'Stone Gray', h: 200, s: 12, l: 90 },    // #e2e8f0
    { name: 'Charcoal', h: 215, s: 20, l: 25 },      // #334155
    { name: 'Dark Slate', h: 220, s: 15, l: 15 }     // #1e293b
  ],
  
  // Success colors (professional greens)
  success: [
    { name: 'Forest Green', h: 142, s: 76, l: 36 },  // #16a34a
    { name: 'Emerald', h: 160, s: 84, l: 39 },       // #059669
    { name: 'Teal', h: 173, s: 80, l: 40 }           // #0d9488
  ],
  
  // Warning colors (professional ambers)
  warning: [
    { name: 'Amber', h: 35, s: 90, l: 50 },          // #d97706
    { name: 'Gold', h: 40, s: 85, l: 55 },           // #eab308
    { name: 'Topaz', h: 45, s: 80, l: 52 }           // #d97706
  ],
  
  // Error colors (professional reds)
  error: [
    { name: 'Crimson', h: 0, s: 84, l: 60 },         // #dc2626
    { name: 'Burgundy', h: 350, s: 70, l: 50 },      // #991b1b
    { name: 'Ruby', h: 355, s: 80, l: 55 }           // #b91c1c
  ],
  
  // Info colors (professional blues)
  info: [
    { name: 'Azure', h: 200, s: 98, l: 65 },         // #0ea5e9
    { name: 'Cyan', h: 185, s: 85, l: 55 },          // #0891b2
    { name: 'Sky Blue', h: 199, s: 89, l: 48 }       // #0284c7
  ]
};

// Generate professional themes
export const professionalThemes: ThemeConfig[] = [
  // 1. Corporate Professional (Default)
  {
    metadata: {
      id: 'corporate',
      name: 'Corporate Professional',
      description: 'Standard corporate blue theme for business applications',
      createdAt: new Date(),
      updatedAt: new Date(),
      isCustom: false,
      isDefault: true,
      tags: ['professional', 'corporate', 'business', 'default']
    },
    colors: {
      primary: PROFESSIONAL_PALETTE.primary[0],
      secondary: PROFESSIONAL_PALETTE.secondary[0],
      background: { h: 0, s: 0, l: 100 },
      foreground: PROFESSIONAL_PALETTE.secondary[3],
      success: PROFESSIONAL_PALETTE.success[0],
      warning: PROFESSIONAL_PALETTE.warning[0],
      error: PROFESSIONAL_PALETTE.error[0],
      info: PROFESSIONAL_PALETTE.info[0],
      border: { h: 214, s: 32, l: 91 },
      input: { h: 214, s: 32, l: 91 },
      ring: PROFESSIONAL_PALETTE.primary[0],
      muted: PROFESSIONAL_PALETTE.secondary[1],
      accent: PROFESSIONAL_PALETTE.secondary[0],
      popover: { h: 0, s: 0, l: 100 },
      card: { h: 0, s: 0, l: 100 },
      'primary-foreground': { h: 0, s: 0, l: 100 },
      'secondary-foreground': PROFESSIONAL_PALETTE.primary[0],
      'background-foreground': PROFESSIONAL_PALETTE.secondary[3],
      'foreground-foreground': PROFESSIONAL_PALETTE.secondary[3],
      'success-foreground': { h: 0, s: 0, l: 100 },
      'warning-foreground': { h: 0, s: 0, l: 100 },
      'error-foreground': { h: 0, s: 0, l: 100 },
      'info-foreground': { h: 0, s: 0, l: 100 },
      'muted-foreground': { h: 215, s: 16, l: 47 },
      'accent-foreground': PROFESSIONAL_PALETTE.primary[0],
      'popover-foreground': PROFESSIONAL_PALETTE.secondary[3],
      'card-foreground': PROFESSIONAL_PALETTE.secondary[3],
      // Text colors
      'text-primary': PROFESSIONAL_PALETTE.secondary[3],
      'text-secondary': { h: 215, s: 16, l: 47 },
      'text-muted': { h: 215, s: 16, l: 47 },
      'text-accent': PROFESSIONAL_PALETTE.primary[0],
      'text-success': PROFESSIONAL_PALETTE.success[0],
      'text-warning': PROFESSIONAL_PALETTE.warning[0],
      'text-error': PROFESSIONAL_PALETTE.error[0],
      'text-link': PROFESSIONAL_PALETTE.primary[0],
      'text-inverse': { h: 0, s: 0, l: 100 }
    },
    borderRadius: '0.375rem'
  },

  // 2. Executive Dark
  {
    metadata: {
      id: 'executive-dark',
      name: 'Executive Dark',
      description: 'Professional dark theme for executive dashboards',
      createdAt: new Date(),
      updatedAt: new Date(),
      isCustom: false,
      isDefault: false,
      tags: ['professional', 'dark', 'executive', 'dashboard']
    },
    colors: {
      primary: { h: 217, s: 91, l: 70 }, // Lighter blue for dark background
      secondary: { h: 215, s: 20, l: 20 },
      background: { h: 220, s: 15, l: 10 },
      foreground: { h: 210, s: 20, l: 95 },
      success: { h: 142, s: 76, l: 50 },
      warning: { h: 35, s: 90, l: 60 },
      error: { h: 0, s: 84, l: 65 },
      info: { h: 217, s: 91, l: 70 },
      border: { h: 215, s: 20, l: 20 },
      input: { h: 215, s: 20, l: 20 },
      ring: { h: 217, s: 91, l: 70 },
      muted: { h: 215, s: 20, l: 15 },
      accent: { h: 215, s: 20, l: 15 },
      popover: { h: 220, s: 15, l: 8 },
      card: { h: 220, s: 15, l: 8 },
      'primary-foreground': { h: 0, s: 0, l: 100 },
      'secondary-foreground': { h: 210, s: 20, l: 95 },
      'background-foreground': { h: 210, s: 20, l: 95 },
      'foreground-foreground': { h: 210, s: 20, l: 95 },
      'success-foreground': { h: 0, s: 0, l: 100 },
      'warning-foreground': { h: 0, s: 0, l: 100 },
      'error-foreground': { h: 0, s: 0, l: 100 },
      'info-foreground': { h: 0, s: 0, l: 100 },
      'muted-foreground': { h: 215, s: 10, l: 65 },
      'accent-foreground': { h: 210, s: 20, l: 95 },
      'popover-foreground': { h: 210, s: 20, l: 95 },
      'card-foreground': { h: 210, s: 20, l: 95 },
      // Text colors
      'text-primary': { h: 210, s: 20, l: 95 },
      'text-secondary': { h: 215, s: 10, l: 75 },
      'text-muted': { h: 215, s: 10, l: 65 },
      'text-accent': { h: 217, s: 91, l: 70 },
      'text-success': { h: 142, s: 76, l: 50 },
      'text-warning': { h: 35, s: 90, l: 60 },
      'text-error': { h: 0, s: 84, l: 65 },
      'text-link': { h: 217, s: 91, l: 70 },
      'text-inverse': { h: 220, s: 15, l: 10 }
    },
    borderRadius: '0.375rem'
  },

  // 3. Minimalist Light
  {
    metadata: {
      id: 'minimalist',
      name: 'Minimalist Light',
      description: 'Clean, minimalist theme for focused work environments',
      createdAt: new Date(),
      updatedAt: new Date(),
      isCustom: false,
      isDefault: false,
      tags: ['professional', 'minimal', 'clean', 'focus']
    },
    colors: {
      primary: { h: 210, s: 100, l: 50 }, // #007bff
      secondary: { h: 210, s: 15, l: 97 },
      background: { h: 0, s: 0, l: 100 },
      foreground: { h: 220, s: 15, l: 25 },
      success: { h: 120, s: 61, l: 50 }, // #10b981
      warning: { h: 45, s: 100, l: 50 }, // #f59e0b
      error: { h: 0, s: 84, l: 60 },     // #ef4444
      info: { h: 207, s: 90, l: 54 },    // #0ea5e9
      border: { h: 210, s: 15, l: 90 },
      input: { h: 210, s: 15, l: 90 },
      ring: { h: 210, s: 100, l: 50 },
      muted: { h: 210, s: 15, l: 95 },
      accent: { h: 210, s: 15, l: 95 },
      popover: { h: 0, s: 0, l: 100 },
      card: { h: 0, s: 0, l: 100 },
      'primary-foreground': { h: 0, s: 0, l: 100 },
      'secondary-foreground': { h: 210, s: 100, l: 50 },
      'background-foreground': { h: 220, s: 15, l: 25 },
      'foreground-foreground': { h: 220, s: 15, l: 25 },
      'success-foreground': { h: 0, s: 0, l: 100 },
      'warning-foreground': { h: 0, s: 0, l: 100 },
      'error-foreground': { h: 0, s: 0, l: 100 },
      'info-foreground': { h: 0, s: 0, l: 100 },
      'muted-foreground': { h: 215, s: 16, l: 47 },
      'accent-foreground': { h: 210, s: 100, l: 50 },
      'popover-foreground': { h: 220, s: 15, l: 25 },
      'card-foreground': { h: 220, s: 15, l: 25 },
      // Text colors
      'text-primary': { h: 220, s: 15, l: 25 },
      'text-secondary': { h: 215, s: 16, l: 47 },
      'text-muted': { h: 215, s: 16, l: 47 },
      'text-accent': { h: 210, s: 100, l: 50 },
      'text-success': { h: 120, s: 61, l: 50 },
      'text-warning': { h: 45, s: 100, l: 50 },
      'text-error': { h: 0, s: 84, l: 60 },
      'text-link': { h: 210, s: 100, l: 50 },
      'text-inverse': { h: 0, s: 0, l: 100 }
    },
    borderRadius: '0.25rem'
  },

  // 4. Financial Services
  {
    metadata: {
      id: 'financial',
      name: 'Financial Services',
      description: 'Conservative theme for banking and financial applications',
      createdAt: new Date(),
      updatedAt: new Date(),
      isCustom: false,
      isDefault: false,
      tags: ['professional', 'financial', 'conservative', 'banking']
    },
    colors: {
      primary: { h: 220, s: 80, l: 45 }, // Conservative navy blue
      secondary: { h: 210, s: 20, l: 95 },
      background: { h: 0, s: 0, l: 100 },
      foreground: { h: 215, s: 25, l: 20 },
      success: { h: 120, s: 50, l: 40 }, // Conservative green
      warning: { h: 30, s: 80, l: 50 },  // Amber warning
      error: { h: 0, s: 70, l: 50 },     // Conservative red
      info: { h: 220, s: 80, l: 45 },
      border: { h: 210, s: 20, l: 90 },
      input: { h: 210, s: 20, l: 90 },
      ring: { h: 220, s: 80, l: 45 },
      muted: { h: 210, s: 20, l: 95 },
      accent: { h: 210, s: 20, l: 95 },
      popover: { h: 0, s: 0, l: 100 },
      card: { h: 0, s: 0, l: 100 },
      'primary-foreground': { h: 0, s: 0, l: 100 },
      'secondary-foreground': { h: 220, s: 80, l: 45 },
      'background-foreground': { h: 215, s: 25, l: 20 },
      'foreground-foreground': { h: 215, s: 25, l: 20 },
      'success-foreground': { h: 0, s: 0, l: 100 },
      'warning-foreground': { h: 0, s: 0, l: 100 },
      'error-foreground': { h: 0, s: 0, l: 100 },
      'info-foreground': { h: 0, s: 0, l: 100 },
      'muted-foreground': { h: 215, s: 16, l: 47 },
      'accent-foreground': { h: 220, s: 80, l: 45 },
      'popover-foreground': { h: 215, s: 25, l: 20 },
      'card-foreground': { h: 215, s: 25, l: 20 },
      // Text colors
      'text-primary': { h: 215, s: 25, l: 20 },
      'text-secondary': { h: 215, s: 16, l: 47 },
      'text-muted': { h: 215, s: 16, l: 47 },
      'text-accent': { h: 220, s: 80, l: 45 },
      'text-success': { h: 120, s: 50, l: 40 },
      'text-warning': { h: 30, s: 80, l: 50 },
      'text-error': { h: 0, s: 70, l: 50 },
      'text-link': { h: 220, s: 80, l: 45 },
      'text-inverse': { h: 0, s: 0, l: 100 }
    },
    borderRadius: '0.125rem'
  },

  // 5. Modern Tech
  {
    metadata: {
      id: 'modern-tech',
      name: 'Modern Tech',
      description: 'Contemporary theme for technology companies',
      createdAt: new Date(),
      updatedAt: new Date(),
      isCustom: false,
      isDefault: false,
      tags: ['professional', 'tech', 'modern', 'startup']
    },
    colors: {
      primary: { h: 240, s: 100, l: 70 }, // Modern purple/blue
      secondary: { h: 240, s: 20, l: 95 },
      background: { h: 0, s: 0, l: 100 },
      foreground: { h: 220, s: 15, l: 20 },
      success: { h: 140, s: 80, l: 45 }, // Vibrant green
      warning: { h: 40, s: 100, l: 55 }, // Bright amber
      error: { h: 0, s: 100, l: 65 },    // Bright red
      info: { h: 240, s: 100, l: 70 },
      border: { h: 240, s: 20, l: 90 },
      input: { h: 240, s: 20, l: 90 },
      ring: { h: 240, s: 100, l: 70 },
      muted: { h: 240, s: 20, l: 95 },
      accent: { h: 240, s: 20, l: 95 },
      popover: { h: 0, s: 0, l: 100 },
      card: { h: 0, s: 0, l: 100 },
      'primary-foreground': { h: 0, s: 0, l: 100 },
      'secondary-foreground': { h: 240, s: 100, l: 70 },
      'background-foreground': { h: 220, s: 15, l: 20 },
      'foreground-foreground': { h: 220, s: 15, l: 20 },
      'success-foreground': { h: 0, s: 0, l: 100 },
      'warning-foreground': { h: 0, s: 0, l: 100 },
      'error-foreground': { h: 0, s: 0, l: 100 },
      'info-foreground': { h: 0, s: 0, l: 100 },
      'muted-foreground': { h: 215, s: 16, l: 47 },
      'accent-foreground': { h: 240, s: 100, l: 70 },
      'popover-foreground': { h: 220, s: 15, l: 20 },
      'card-foreground': { h: 220, s: 15, l: 20 },
      // Text colors
      'text-primary': { h: 220, s: 15, l: 20 },
      'text-secondary': { h: 215, s: 16, l: 47 },
      'text-muted': { h: 215, s: 16, l: 47 },
      'text-accent': { h: 240, s: 100, l: 70 },
      'text-success': { h: 140, s: 80, l: 45 },
      'text-warning': { h: 40, s: 100, l: 55 },
      'text-error': { h: 0, s: 100, l: 65 },
      'text-link': { h: 240, s: 100, l: 70 },
      'text-inverse': { h: 0, s: 0, l: 100 }
    },
    borderRadius: '0.5rem'
  }
];

// Theme categories for professional filtering
export const professionalThemeCategories = [
  { id: 'all', name: 'All Professional Themes', icon: 'briefcase' },
  { id: 'default', name: 'Default', icon: 'star' },
  { id: 'corporate', name: 'Corporate', icon: 'building' },
  { id: 'dark', name: 'Dark Professional', icon: 'moon' },
  { id: 'minimal', name: 'Minimal', icon: 'minus' },
  { id: 'financial', name: 'Financial', icon: 'dollar-sign' },
  { id: 'tech', name: 'Technology', icon: 'cpu' }
];

// Function to get professional themes by category
export const getProfessionalThemesByCategory = (category: string): ThemeConfig[] => {
  if (category === 'all') return professionalThemes;
  if (category === 'default') return professionalThemes.filter(t => t.metadata.isDefault);
  if (category === 'corporate') return professionalThemes.filter(t => t.metadata.tags?.includes('corporate'));
  if (category === 'dark') return professionalThemes.filter(t => t.metadata.tags?.includes('dark'));
  if (category === 'minimal') return professionalThemes.filter(t => t.metadata.tags?.includes('minimal'));
  if (category === 'financial') return professionalThemes.filter(t => t.metadata.tags?.includes('financial'));
  if (category === 'tech') return professionalThemes.filter(t => t.metadata.tags?.includes('tech'));
  return professionalThemes;
};

export default professionalThemes;