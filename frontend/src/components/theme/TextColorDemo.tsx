

import { useTheme, useThemeSwitcher } from '../../contexts/ThemeContext';
import useThemeStore from '../../stores/theme-store';

const TextColorDemo = () => {
  // Using Context API
  const themeContext = useTheme();
  const { switchTheme: switchThemeFn } = useThemeSwitcher();
  
  // Using direct Zustand store
  const themeStore = useThemeStore();
  
  // Example of theme switching
  const handleSwitchTheme = (themeId: string) => {
    switchThemeFn(themeId);
  };
  
  // Example of getting theme variables
  const primaryColor = themeContext.getThemeVariable('primary');
  
  return (
    <div className="p-6 space-y-4">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-xl font-semibold">Theme Demo</h2>
        <div className="flex gap-2">
          <button 
            onClick={() => handleSwitchTheme('ocean')}
            className="px-3 py-1 text-sm rounded bg-primary text-primary-foreground hover:opacity-80 transition-opacity"
          >
            Ocean Theme
          </button>
          <button 
            onClick={() => handleSwitchTheme('dark')}
            className="px-3 py-1 text-sm rounded bg-secondary text-secondary-foreground hover:opacity-80 transition-opacity"
          >
            Dark Theme
          </button>
        </div>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Context-based theme access */}
        <div className="space-y-3 p-4 rounded-lg border border-border">
          <h3 className="font-medium text-foreground mb-3">Context API Demo</h3>
          <p className="text-primary">Current theme: {themeContext.currentTheme.metadata.name}</p>
          <p className="text-secondary">Theme ID: {themeContext.currentTheme.metadata.id}</p>
          <p className="text-muted">Primary color: {primaryColor}</p>
          <p className="text-success">Context provides reactive updates</p>
        </div>
        
        {/* Direct Zustand access */}
        <div className="space-y-3 p-4 rounded-lg border border-border">
          <h3 className="font-medium text-foreground mb-3">Direct Zustand Demo</h3>
          <p className="text-primary">Available themes: {themeStore.availableThemes.length}</p>
          <p className="text-secondary">Custom themes: {themeStore.customThemes.length}</p>
          <p className="text-muted">Editor open: {themeStore.isThemeEditorOpen ? 'Yes' : 'No'}</p>
          <p className="text-info">Direct store access for advanced operations</p>
        </div>
      </div>
      
      <div className="space-y-2 mt-6">
        <h3 className="font-medium text-foreground mb-3">Text Color Examples</h3>
        <p className="text-primary">Text Primary - Main text color for body content</p>
        <p className="text-secondary">Text Secondary - Less prominent text</p>
        <p className="text-muted">Text Muted - Subtle text for hints and secondary information</p>
        <p className="text-accent">Text Accent - Used for highlighting important elements</p>
        <p className="text-success">Text Success - Success or positive status messages</p>
        <p className="text-warning">Text Warning - Warning or caution messages</p>
        <p className="text-error">Text Error - Error or danger messages</p>
        <p className="text-link">Text Link - Links and interactive elements</p>
        <p className="text-inverse">Text Inverse - Text on colored backgrounds</p>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-6">
        <div className="p-4 rounded-lg bg-primary">
          <p className="text-inverse">Primary Background - Text Inverse for readability</p>
        </div>
        
        <div className="p-4 rounded-lg bg-success">
          <p className="text-inverse">Success Background - Text Inverse works on different colors</p>
        </div>
        
        <div className="p-4 rounded-lg bg-warning">
          <p className="text-warning-foreground">Warning Background - Proper foreground color</p>
        </div>
        
        <div className="p-4 rounded-lg bg-error">
          <p className="text-error-foreground">Error Background - Consistent color scheme</p>
        </div>
      </div>
      
      <div className="mt-6 p-4 rounded-lg bg-muted border border-border">
        <h3 className="font-medium text-foreground mb-2">Theme Reactivity</h3>
        <p className="text-muted-foreground text-sm">
          This component automatically updates when themes change, 
          demonstrating both Context and Zustand reactivity.
        </p>
        <p className="text-xs text-muted-foreground/70 mt-2">
          Current theme: {themeContext.currentTheme.metadata.name} 
          ({themeContext.isDarkTheme ? 'Dark' : 'Light'} mode)
        </p>
      </div>
    </div>
  );
};

export default TextColorDemo;