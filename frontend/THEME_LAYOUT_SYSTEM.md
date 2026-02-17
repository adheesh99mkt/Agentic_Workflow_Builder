# Enhanced Theme & Layout System

## Overview
This system provides multiple color themes and various layout configurations for your application, moving beyond simple dark/light mode to offer a rich variety of professional design options.

## Available Themes

### Color Themes (10+ Professional Palettes)
1. **Ocean** (Default) - Calm blue theme
2. **Dark** - High contrast dark theme
3. **Light** - Clean bright theme
4. **Purple** - Rich royal purple theme
5. **Forest** - Natural green theme
6. **Crimson** - Bold red theme
7. **Sunset** - Warm orange theme
8. **Teal** - Fresh modern teal theme
9. **Indigo** - Deep blue theme
10. **Emerald** - Vibrant green theme

### Theme Categories
- **All Themes** - Browse all available themes
- **Default** - System default themes
- **Light** - Light background themes
- **Dark** - Dark background themes
- **Colored** - Vibrant color themes
- **Custom** - User-created themes

## Available Layouts

### Layout Templates
1. **Default Layout** - Standard sidebar + header layout
2. **Minimal Layout** - Clean top navigation only
3. **Dashboard Layout** - Collapsible sidebar for dashboards
4. **Fullscreen Layout** - Content-focused without navigation

### Layout Variations
- **Compact** - Reduced spacing for dense information
- **Comfortable** - Increased spacing for better readability
- **Custom** - User-defined spacing configurations

## System Architecture

### Core Components
- `ThemeLayoutSelector.tsx` - Main theme/layout selection interface
- `layout-store.ts` - Zustand store for layout management
- `theme-validation.ts` - Professional color validation
- Enhanced theme context with layout support

### Theme Structure
```typescript
interface ThemeConfig {
  metadata: {
    id: string;
    name: string;
    description: string;
    tags: string[];
    isDefault: boolean;
    isCustom: boolean;
  };
  colors: ThemeColors; // All HSL color definitions
  borderRadius: string;
}
```

### Layout Structure
```typescript
interface LayoutConfig {
  id: string;
  name: string;
  template: LayoutTemplate;
  breakpoints: BreakpointConfig;
  spacing: SpacingConfig;
  customClasses?: Record<string, string>;
}
```

## Implementation Guide

### 1. Theme Switching
```typescript
import { useTheme } from '../../contexts/ThemeContext';

const MyComponent = () => {
  const { setTheme, currentTheme } = useTheme();
  
  return (
    <button onClick={() => setTheme('purple')}>
      Switch to Purple Theme
    </button>
  );
};
```

### 2. Layout Switching
```typescript
import useLayoutStore from '../../stores/layout-store';

const MyComponent = () => {
  const { setLayout, currentLayout } = useLayoutStore();
  
  return (
    <button onClick={() => setLayout('dashboard')}>
      Switch to Dashboard Layout
    </button>
  );
};
```

### 3. Combined Theme & Layout Management
```typescript
import { useTheme } from '../../contexts/ThemeContext';
import useLayoutStore from '../../stores/layout-store';

const SettingsPanel = () => {
  const { setTheme } = useTheme();
  const { setLayout } = useLayoutStore();
  
  return (
    <div>
      <h3>Theme & Layout Settings</h3>
      <button onClick={() => {
        setTheme('forest');
        setLayout('comfortable');
      }}>
        Apply Forest Theme with Comfortable Layout
      </button>
    </div>
  );
};
```

## Professional Color Standards

### Base Palette Guidelines
- **Primary**: Professional blues, purples, greens (60-70% saturation)
- **Secondary**: Neutral grays and muted tones (20-40% saturation)
- **Success**: Professional greens (h: 120-160)
- **Warning**: Ambers and oranges (h: 30-60)
- **Error**: Professional reds (h: 0-20)
- **Info**: Professional blues (h: 190-230)

### Accessibility Requirements
- Minimum 4.5:1 contrast ratio for normal text
- Minimum 3.0:1 contrast ratio for large text
- Proper color relationships maintained across all themes

## Usage Examples

### Theme Preview Component
```typescript
const ThemePreview = ({ theme }: { theme: ThemeConfig }) => {
  return (
    <div 
      className="p-4 rounded-lg"
      style={{
        backgroundColor: `hsl(${theme.colors.background.h}, ${theme.colors.background.s}%, ${theme.colors.background.l}%)`,
        color: `hsl(${theme.colors.foreground.h}, ${theme.colors.foreground.s}%, ${theme.colors.foreground.l}%)`
      }}
    >
      <h3 style={{
        color: `hsl(${theme.colors.primary.h}, ${theme.colors.primary.s}%, ${theme.colors.primary.l}%)`
      }}>
        {theme.metadata.name}
      </h3>
      <p>Preview of {theme.metadata.description}</p>
    </div>
  );
};
```

### Layout Preview Component
```typescript
const LayoutPreview = ({ layout }: { layout: LayoutConfig }) => {
  return (
    <div className={`layout-${layout.id} p-4 border rounded`}>
      <div className="header bg-muted p-2 mb-2">Header</div>
      <div className="flex gap-2">
        {layout.template.structure.sidebar !== 'none' && (
          <div className="sidebar bg-muted w-24 p-2">Sidebar</div>
        )}
        <div className="main flex-1 bg-card p-2">Main Content</div>
      </div>
      {layout.template.structure.footer && (
        <div className="footer bg-muted p-2 mt-2">Footer</div>
      )}
    </div>
  );
};
```

## Customization Options

### Creating Custom Themes
```typescript
const createCustomTheme = (baseColors: Partial<ThemeColors>) => {
  return {
    metadata: {
      id: 'custom-theme',
      name: 'My Custom Theme',
      description: 'Custom theme with personal colors',
      createdAt: new Date(),
      updatedAt: new Date(),
      isCustom: true,
      isDefault: false
    },
    colors: {
      ...defaultThemeColors,
      ...baseColors
    },
    borderRadius: '0.5rem'
  };
};
```

### Creating Custom Layouts
```typescript
const createCustomLayout = (config: Partial<LayoutConfig>) => {
  return {
    id: 'custom-layout',
    name: 'My Custom Layout',
    template: {
      id: 'custom',
      name: 'Custom Template',
      description: 'Custom layout structure',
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
    breakpoints: defaultBreakpoints,
    spacing: defaultSpacing,
    ...config
  };
};
```

## Performance Considerations

### Theme Switching
- CSS variables ensure smooth transitions
- Minimal DOM updates during theme changes
- Efficient state management with Zustand

### Layout Changes
- Class-based layout switching for performance
- Memoized layout calculations
- Selective re-rendering of affected components

## Integration Points

### With Existing Components
All existing theme-agnostic components automatically work with new themes and layouts through CSS variables and class-based styling.

### With Third-Party Libraries
The system integrates seamlessly with:
- Tailwind CSS (through CSS variables)
- Styled Components
- CSS Modules
- Any CSS-in-JS solution

## Future Enhancements

### Planned Features
- [ ] Theme sharing and import/export
- [ ] Layout customization UI
- [ ] Real-time theme editor
- [ ] Animation theme support
- [ ] User preference synchronization
- [ ] Theme marketplace integration

### Advanced Capabilities
- [ ] Dynamic theme generation based on user preferences
- [ ] AI-powered color palette suggestions
- [ ] Accessibility-focused theme recommendations
- [ ] Brand-specific theme customization

This enhanced system provides the flexibility you requested while maintaining professional design standards and ensuring consistent user experience across all theme and layout combinations.