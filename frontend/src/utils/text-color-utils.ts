/**
 * Text Color Utility Functions
 * Provides helper functions to apply text colors based on theme
 */

// Text color class mapping
export const TEXT_COLOR_CLASSES = {
  primary: 'text-primary',
  secondary: 'text-secondary',
  muted: 'text-muted',
  accent: 'text-accent',
  success: 'text-success',
  warning: 'text-warning',
  error: 'text-error',
  link: 'text-link',
  inverse: 'text-inverse',
} as const;

// Type for text color keys
export type TextColorKey = keyof typeof TEXT_COLOR_CLASSES;

/**
 * Gets the CSS class name for a given text color
 * @param colorKey The text color key
 * @returns The CSS class name
 */
export function getTextColorClass(colorKey: TextColorKey): string {
  return TEXT_COLOR_CLASSES[colorKey];
}

/**
 * Combines a base class with a text color class
 * @param baseClass The base CSS class(es)
 * @param colorKey The text color key
 * @returns Combined CSS classes
 */
export function combineWithTextColor(baseClass: string, colorKey: TextColorKey): string {
  return `${baseClass} ${getTextColorClass(colorKey)}`;
}

/**
 * Gets the HSL color value from CSS variables
 * @param colorKey The text color key
 * @returns The HSL color value as a string
 */
export function getHslTextColor(colorKey: TextColorKey): string {
  const cssVar = `--text-${colorKey}`;
  return `hsl(var(${cssVar}))`;
}

/**
 * Type guard to check if a string is a valid text color key
 * @param value The string to check
 * @returns Whether the string is a valid text color key
 */
export function isValidTextColor(value: string): value is TextColorKey {
  return value in TEXT_COLOR_CLASSES;
}

/**
 * Utility function to create text color class based on status
 * @param status The status (success, warning, error, etc.)
 * @returns The appropriate text color class
 */
export function getStatusTextColor(status: 'success' | 'warning' | 'error' | 'info' | 'default' = 'default'): string {
  switch (status) {
    case 'success':
      return TEXT_COLOR_CLASSES.success;
    case 'warning':
      return TEXT_COLOR_CLASSES.warning;
    case 'error':
      return TEXT_COLOR_CLASSES.error;
    case 'info':
      return TEXT_COLOR_CLASSES.accent;
    default:
      return TEXT_COLOR_CLASSES.primary;
  }
}