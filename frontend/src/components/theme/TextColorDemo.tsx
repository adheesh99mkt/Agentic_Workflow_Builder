

import { useTheme } from '../../components/theme/ThemeProvider';

const TextColorDemo = () => {
  // Using the new ThemeProvider
  const { currentTheme, setTheme, availableThemes } = useTheme();
  
  // Example of theme switching
  const handleSwitchTheme = (themeId: string) => {
    setTheme(themeId);
  };
  
  // Determine if it's a dark theme
  const isDarkTheme = currentTheme.metadata.id === 'dark' || 
                     currentTheme.colors.background.l < 50;
  
  return (
    <div className="p-6 space-y-4">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-xl font-semibold">Theme Demo</h2>
        <div className="flex gap-2">
          <button 
            onClick={() => handleSwitchTheme('primary')}
            className="px-3 py-1 text-sm rounded bg-primary text-primary-foreground hover:opacity-80 transition-opacity"
          >
            Primary Theme
          </button>
          <button 
            onClick={() => handleSwitchTheme('secondary')}
            className="px-3 py-1 text-sm rounded bg-secondary text-secondary-foreground hover:opacity-80 transition-opacity"
          >
            Secondary Theme
          </button>
        </div>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Theme information */}
        <div className="space-y-3 p-4 rounded-md border border-border">
          <h3 className="font-medium text-foreground mb-3">Current Theme</h3>
          <p className="text-primary">Name: {currentTheme.metadata.name}</p>
          <p className="text-secondary">ID: {currentTheme.metadata.id}</p>
          <p className="text-muted">Available themes: {availableThemes.length}</p>
          <p className="text-success">Theme system is working correctly</p>
        </div>
        
        {/* Theme properties */}
        <div className="space-y-3 p-4 rounded-md border border-border">
          <h3 className="font-medium text-foreground mb-3">Theme Properties</h3>
          <p className="text-primary">Primary color: {currentTheme.colors.primary.h}° {currentTheme.colors.primary.s}% {currentTheme.colors.primary.l}%</p>
          <p className="text-secondary">Background: {currentTheme.colors.background.h}° {currentTheme.colors.background.s}% {currentTheme.colors.background.l}%</p>
          <p className="text-muted">Mode: {isDarkTheme ? 'Dark' : 'Light'}</p>
          <p className="text-info">Theme values are reactive and update automatically</p>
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
        <div className="p-4 rounded-md bg-primary">
          <p className="text-inverse">Primary Background - Text Inverse for readability</p>
        </div>
        
        <div className="p-4 rounded-md bg-success">
          <p className="text-inverse">Success Background - Text Inverse works on different colors</p>
        </div>
        
        <div className="p-4 rounded-md bg-warning">
          <p className="text-warning-foreground">Warning Background - Proper foreground color</p>
        </div>
        
        <div className="p-4 rounded-md bg-error">
          <p className="text-error-foreground">Error Background - Consistent color scheme</p>
        </div>
      </div>
      
      <div className="mt-6 p-4 rounded-md bg-muted border border-border">
        <h3 className="font-medium text-foreground mb-2">Theme Reactivity</h3>
        <p className="text-muted-foreground text-sm">
          This component automatically updates when themes change, 
          demonstrating the reactive theme system.
        </p>
        <p className="text-xs text-muted-foreground/70 mt-2">
          Current theme: {currentTheme.metadata.name} 
          ({isDarkTheme ? 'Dark' : 'Light'} mode)
        </p>
      </div>
    </div>
  );
};

export default TextColorDemo;