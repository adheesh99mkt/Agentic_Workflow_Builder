# Theme System Documentation

## Overview

All React components in this application must be theme-agnostic and accept any kind of theme configuration. No hardcoded colors or layouts should be used. Everything should be dynamic and configurable through the theme system.

## Theme Architecture

### Core Concepts

1. **Theme Variables**: All styling uses CSS variables that are dynamically generated from theme configurations
2. **HSL Color System**: Colors are defined using HSL (Hue, Saturation, Lightness) for better manipulation
3. **Theme Store**: Centralized state management for themes using Zustand
4. **Dynamic CSS Generation**: Theme variables are applied to the document root at runtime

### Theme Structure

```typescript
interface ThemeConfig {
  metadata: ThemeMetadata;
  colors: ThemeColors;
  borderRadius?: string;
  fontSize?: string;
  shadows?: Record<string, string>;
}

interface ThemeColors {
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
  // ... additional text color variants
}
```

## Implementation Guidelines

### 1. Component Styling

**DO ✅**:
- Use theme-aware utility classes
- Reference CSS variables through Tailwind classes
- Use the theme utility functions
- Make all visual properties configurable

**DON'T ❌**:
- Use hardcoded color values (e.g., `text-red-500`, `bg-blue-300`)
- Use fixed layouts that can't be customized
- Hardcode specific breakpoints or spacing values
- Use direct CSS color values

### 2. Using Theme Utilities

```typescript
import { themeColors, themeVariants } from "../../lib/theme-utils";

// For individual color properties
const buttonClasses = `${themeColors.bg.primary} ${themeColors.text.primary}`;

// For complete component variants
const cardClasses = themeVariants.card.default;

// For state variants
const hoverClasses = themeColors.states.hover.bg;
```

### 3. Theme-Aware Components

All UI components should be built using theme variables:

```typescript
// ✅ GOOD - Theme-aware button
const Button = ({ variant = "primary", className, ...props }) => {
  const variants = {
    primary: themeVariants.button.primary,
    secondary: themeVariants.button.secondary,
    // ... other variants
  };
  
  return (
    <button 
      className={cn(variants[variant], className)}
      {...props}
    />
  );
};

// ❌ BAD - Hardcoded colors
const Button = ({ variant = "primary", className, ...props }) => {
  const variants = {
    primary: "bg-blue-500 text-white hover:bg-blue-600", // Hardcoded!
    // ... other variants
  };
  
  return (
    <button 
      className={cn(variants[variant], className)}
      {...props}
    />
  );
};
```

## Available Theme Utilities

### Color Mappings

The theme system provides mappings for common color patterns:

```typescript
// Text colors
themeColors.text.primary      // Primary text
themeColors.text.secondary    // Secondary text
themeColors.text.muted        // Muted text
themeColors.text.success      // Success text
themeColors.text.warning      // Warning text
themeColors.text.error        // Error text

// Background colors
themeColors.bg.primary        // Primary background
themeColors.bg.secondary      // Secondary background
themeColors.bg.card          // Card background
themeColors.bg.success       // Success background

// Border colors
themeColors.border.primary    // Primary border
themeColors.border.input      // Input border
themeColors.border.success    // Success border
```

### Component Variants

Pre-built theme-aware variants for common components:

```typescript
// Button variants
themeVariants.button.primary
themeVariants.button.secondary
themeVariants.button.outline
themeVariants.button.ghost

// Card variants
themeVariants.card.default
themeVariants.card.outlined
themeVariants.card.elevated

// Input variants
themeVariants.input.default
themeVariants.input.error
```

## Migration Guide

### Converting Hardcoded Colors

1. **Identify hardcoded color classes**:
   ```bash
   # Find all hardcoded color references
   grep -r "text-\|bg-\|border-" src/components/
   ```

2. **Replace with theme variables**:
   ```diff
   - className="text-red-500 bg-blue-100 border-green-300"
   + className={`${themeColors.text.error} ${themeColors.bg.info} ${themeColors.border.success}`}
   ```

3. **Use theme variants when available**:
   ```diff
   - className="bg-primary text-primary-foreground border border-input"
   + className={themeVariants.button.primary}
   ```

## Best Practices

### 1. Component Design
- Design components to accept theme configurations as props
- Use CSS variables for all color and spacing properties
- Make layout properties configurable through theme settings
- Provide sensible defaults that work with any theme

### 2. State Management
- Use the theme store for consistent theme application
- Update CSS variables when theme changes
- Persist theme preferences in localStorage
- Handle theme transitions smoothly

### 3. Accessibility
- Ensure proper color contrast ratios
- Test themes with accessibility tools
- Maintain semantic color meanings across themes
- Provide fallbacks for custom themes

### 4. Performance
- Cache theme variable calculations
- Minimize DOM updates when themes change
- Use CSS custom properties for runtime efficiency
- Optimize theme switching animations

## Testing Themes

### Theme Validation
```typescript
// Validate color contrast
import { validateColorContrast } from "../styles/theme-utils";

const isValid = validateColorContrast(
  theme.colors.background,
  theme.colors.foreground
);
```

### Theme Preview
```typescript
// Generate preview CSS
import { generateThemePreview } from "../styles/theme-utils";

const previewCSS = generateThemePreview(customTheme);
```

## Common Issues and Solutions

### 1. Colors Not Updating
- Ensure theme variables are properly applied to document root
- Check that component is re-rendering when theme changes
- Verify CSS variable names match theme configuration

### 2. Contrast Issues
- Use the color contrast validation utility
- Test themes with accessibility tools
- Adjust lightness values in HSL colors

### 3. Performance Problems
- Debounce theme changes
- Cache computed theme values
- Use CSS transitions for smooth theme switching

## Future Enhancements

- Theme editor with real-time preview
- Theme sharing and import/export functionality
- Advanced color manipulation tools
- Layout configuration system
- Animation theme support

This theme system ensures that all components remain flexible and can adapt to any visual configuration while maintaining consistent design patterns and accessibility standards.