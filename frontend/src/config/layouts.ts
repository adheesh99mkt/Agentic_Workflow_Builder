import { LayoutConfig, LayoutTemplate } from './theme-types';

// Predefined layout templates
export const layoutTemplates: LayoutTemplate[] = [
  {
    id: 'default',
    name: 'Default Layout',
    description: 'Standard application layout with sidebar and header',
    structure: {
      header: true,
      sidebar: 'left',
      footer: true,
      navigation: 'side'
    },
    responsive: {
      mobile: 'flex-col',
      tablet: 'flex-col md:flex-row',
      desktop: 'flex-row'
    }
  },
  {
    id: 'minimal',
    name: 'Minimal Layout',
    description: 'Clean layout with top navigation only',
    structure: {
      header: true,
      sidebar: 'none',
      footer: true,
      navigation: 'top'
    },
    responsive: {
      mobile: 'flex-col',
      tablet: 'flex-col',
      desktop: 'flex-col'
    }
  },
  {
    id: 'dashboard',
    name: 'Dashboard Layout',
    description: 'Dashboard-style layout with collapsible sidebar',
    structure: {
      header: true,
      sidebar: 'left',
      footer: false,
      navigation: 'side'
    },
    responsive: {
      mobile: 'flex-col',
      tablet: 'flex-col md:flex-row',
      desktop: 'flex-row'
    }
  },
  {
    id: 'fullscreen',
    name: 'Fullscreen Layout',
    description: 'Content-focused layout without header or sidebar',
    structure: {
      header: false,
      sidebar: 'none',
      footer: false,
      navigation: 'none'
    },
    responsive: {
      mobile: 'flex-col',
      tablet: 'flex-col',
      desktop: 'flex-col'
    }
  },
  {
    id: 'split',
    name: 'Split Layout',
    description: 'Two-column layout with sidebar on right',
    structure: {
      header: true,
      sidebar: 'right',
      footer: true,
      navigation: 'side'
    },
    responsive: {
      mobile: 'flex-col',
      tablet: 'flex-col md:flex-row',
      desktop: 'flex-row'
    }
  }
];

// Predefined layout configurations
export const predefinedLayouts: LayoutConfig[] = [
  {
    id: 'default',
    name: 'Default Layout',
    template: layoutTemplates[0],
    breakpoints: {
      sm: '640px',
      md: '768px',
      lg: '1024px',
      xl: '1280px',
      '2xl': '1536px'
    },
    spacing: {
      unit: '0.25rem',
      scale: [0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 56, 64],
      padding: {
        xs: '0.125rem',
        sm: '0.25rem',
        md: '0.5rem',
        lg: '1rem',
        xl: '1.5rem'
      },
      margin: {
        xs: '0.125rem',
        sm: '0.25rem',
        md: '0.5rem',
        lg: '1rem',
        xl: '1.5rem'
      }
    }
  },
  {
    id: 'compact',
    name: 'Compact Layout',
    template: layoutTemplates[0],
    breakpoints: {
      sm: '640px',
      md: '768px',
      lg: '1024px',
      xl: '1280px',
      '2xl': '1536px'
    },
    spacing: {
      unit: '0.25rem',
      scale: [0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 56, 64],
      padding: {
        xs: '0.125rem',
        sm: '0.25rem',
        md: '0.375rem',
        lg: '0.5rem',
        xl: '0.75rem'
      },
      margin: {
        xs: '0.125rem',
        sm: '0.25rem',
        md: '0.375rem',
        lg: '0.5rem',
        xl: '0.75rem'
      }
    }
  },
  {
    id: 'comfortable',
    name: 'Comfortable Layout',
    template: layoutTemplates[0],
    breakpoints: {
      sm: '640px',
      md: '768px',
      lg: '1024px',
      xl: '1280px',
      '2xl': '1536px'
    },
    spacing: {
      unit: '0.25rem',
      scale: [0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 56, 64],
      padding: {
        xs: '0.25rem',
        sm: '0.5rem',
        md: '1rem',
        lg: '1.5rem',
        xl: '2rem'
      },
      margin: {
        xs: '0.25rem',
        sm: '0.5rem',
        md: '1rem',
        lg: '1.5rem',
        xl: '2rem'
      }
    }
  },
  {
    id: 'minimal',
    name: 'Minimal Layout',
    template: layoutTemplates[1],
    breakpoints: {
      sm: '640px',
      md: '768px',
      lg: '1024px',
      xl: '1280px',
      '2xl': '1536px'
    },
    spacing: {
      unit: '0.25rem',
      scale: [0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 56, 64],
      padding: {
        xs: '0.25rem',
        sm: '0.5rem',
        md: '0.75rem',
        lg: '1rem',
        xl: '1.25rem'
      },
      margin: {
        xs: '0.25rem',
        sm: '0.5rem',
        md: '0.75rem',
        lg: '1rem',
        xl: '1.25rem'
      }
    }
  }
];

// Layout categories for filtering
export const layoutCategories = [
  { id: 'all', name: 'All Layouts', icon: 'layout-dashboard' },
  { id: 'default', name: 'Default', icon: 'star' },
  { id: 'compact', name: 'Compact', icon: 'minimize-2' },
  { id: 'comfortable', name: 'Comfortable', icon: 'maximize-2' },
  { id: 'minimal', name: 'Minimal', icon: 'minus' },
  { id: 'custom', name: 'Custom', icon: 'settings' }
];

// Function to get layouts by category
export const getLayoutsByCategory = (category: string): LayoutConfig[] => {
  if (category === 'all') return predefinedLayouts;
  if (category === 'default') return predefinedLayouts.filter(l => l.id === 'default');
  if (category === 'compact') return predefinedLayouts.filter(l => l.id === 'compact');
  if (category === 'comfortable') return predefinedLayouts.filter(l => l.id === 'comfortable');
  if (category === 'minimal') return predefinedLayouts.filter(l => l.id === 'minimal');
  if (category === 'custom') return predefinedLayouts.filter(l => l.id.startsWith('custom-'));
  return predefinedLayouts;
};

// Function to generate layout classes
export const getLayoutClasses = (layout: LayoutConfig): string => {
  const classes: string[] = [];
  
  // Add base layout classes
  classes.push('flex', 'min-h-screen');
  
  // Add responsive classes based on template
  const { mobile, tablet, desktop } = layout.template.responsive;
  classes.push(mobile, tablet, desktop);
  
  // Add spacing classes
  classes.push(`p-${layout.spacing.padding.md.replace('rem', '').replace('.', '')}`);
  
  return classes.join(' ');
};

export const getSidebarClasses = (layout: LayoutConfig): string => {
  if (layout.template.structure.sidebar === 'none') {
    return 'hidden';
  }
  
  const classes = ['transition-all', 'duration-300'];
  
  if (layout.template.structure.sidebar === 'left') {
    classes.push('order-first');
  } else {
    classes.push('order-last');
  }
  
  // Responsive sidebar behavior
  classes.push('w-full', 'md:w-64', 'lg:w-72');
  
  return classes.join(' ');
};

export const getMainContentClasses = (layout: LayoutConfig): string => {
  const classes = ['flex-1', 'min-w-0'];
  
  if (layout.template.structure.sidebar !== 'none') {
    classes.push('md:ml-4', 'lg:ml-6');
  }
  
  return classes.join(' ');
};

export const getHeaderClasses = (layout: LayoutConfig): string => {
  if (!layout.template.structure.header) {
    return 'hidden';
  }
  
  return 'sticky top-0 z-10 bg-background border-b border-border';
};

export const getFooterClasses = (layout: LayoutConfig): string => {
  if (!layout.template.structure.footer) {
    return 'hidden';
  }
  
  return 'mt-auto border-t border-border bg-muted';
};

// Function to generate layout CSS variables
export const generateLayoutVariables = (layout: LayoutConfig): Record<string, string> => {
  const variables: Record<string, string> = {};
  
  // Spacing variables
  Object.entries(layout.spacing.padding).forEach(([key, value]) => {
    variables[`--padding-${key}`] = value;
  });
  
  Object.entries(layout.spacing.margin).forEach(([key, value]) => {
    variables[`--margin-${key}`] = value;
  });
  
  // Breakpoint variables
  Object.entries(layout.breakpoints).forEach(([key, value]) => {
    variables[`--breakpoint-${key}`] = value;
  });
  
  // Layout-specific variables
  variables['--layout-unit'] = layout.spacing.unit;
  
  return variables;
};