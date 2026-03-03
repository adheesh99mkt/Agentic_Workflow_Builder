import { useTheme } from '../components/theme/ThemeProvider';

export function ColorDemo() {
  const { currentTheme } = useTheme();
  
  return (
    <div className="min-h-screen bg-background p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold text-foreground mb-8">Theme Color Demo</h1>
        
        {/* Primary Color Display */}
        <div className="mb-8">
          <h2 className="text-xl font-semibold text-foreground mb-4">Primary Color</h2>
          <div className="flex flex-col md:flex-row gap-6">
            <div className="flex-1">
              <div 
                className="h-32 rounded-md border-2 border-border flex items-center justify-center"
                style={{ backgroundColor: `hsl(${currentTheme.colors.primary.h}, ${currentTheme.colors.primary.s}%, ${currentTheme.colors.primary.l}%)` }}
              >
                <span className="text-white font-bold text-lg">Primary</span>
              </div>
              <div className="mt-2 text-sm text-muted-foreground">
                HSL: {currentTheme.colors.primary.h}° {currentTheme.colors.primary.s}% {currentTheme.colors.primary.l}%
              </div>
              <div className="text-sm text-muted-foreground">
                Hex: #{Math.round(((currentTheme.colors.primary.l/100) * 255)).toString(16).padStart(2, '0')}
              </div>
            </div>
            
            <div className="flex-1">
              <div className="h-32 rounded-md border-2 border-border bg-primary flex items-center justify-center">
                <span className="text-primary-foreground font-bold text-lg">Primary (CSS Variable)</span>
              </div>
              <div className="mt-2 text-sm text-muted-foreground">
                Using CSS variables: hsl(var(--primary))
              </div>
            </div>
          </div>
        </div>
        
        {/* Color Palette */}
        <div className="mb-8">
          <h2 className="text-xl font-semibold text-foreground mb-4">Color Palette</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <div className="h-16 rounded-md bg-primary mb-2"></div>
              <div className="text-xs text-muted-foreground">Primary</div>
            </div>
            <div className="text-center">
              <div className="h-16 rounded-md bg-secondary mb-2"></div>
              <div className="text-xs text-muted-foreground">Secondary</div>
            </div>
            <div className="text-center">
              <div className="h-16 rounded-md bg-success mb-2"></div>
              <div className="text-xs text-muted-foreground">Success</div>
            </div>
            <div className="text-center">
              <div className="h-16 rounded-md bg-warning mb-2"></div>
              <div className="text-xs text-muted-foreground">Warning</div>
            </div>
          </div>
        </div>
        
        {/* Focus Demo */}
        <div className="mb-8">
          <h2 className="text-xl font-semibold text-foreground mb-4">Focus Ring Demo</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">Input Field</label>
              <input 
                type="text" 
                placeholder="Click to see focus ring"
                className="w-full px-3 py-2 border border-input rounded-md focus:ring-2 focus:ring-primary focus:outline-none"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">Select Field</label>
              <select className="w-full px-3 py-2 border border-input rounded-md focus:ring-2 focus:ring-primary focus:outline-none">
                <option>Option 1</option>
                <option>Option 2</option>
                <option>Option 3</option>
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">Textarea</label>
              <textarea 
                placeholder="Click to see focus ring"
                className="w-full px-3 py-2 border border-input rounded-md focus:ring-2 focus:ring-primary focus:outline-none"
                rows={3}
              />
            </div>
          </div>
        </div>
        
        {/* Theme Info */}
        <div className="bg-card border border-border rounded-md p-6">
          <h3 className="text-lg font-semibold text-foreground mb-3">Current Theme Info</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div>
              <span className="font-medium text-foreground">Theme Name:</span>
              <span className="text-muted-foreground ml-2">{currentTheme.metadata.name}</span>
            </div>
            <div>
              <span className="font-medium text-foreground">Theme ID:</span>
              <span className="text-muted-foreground ml-2">{currentTheme.metadata.id}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}