import React, { useState } from 'react';
import { useTheme } from '../../components/theme/ThemeProvider';
import { themeCategories, getThemesByCategory } from '../../config/themes';
import { layoutTemplates } from '../../config/layout-types';
import { LayoutTemplate } from '../../config/theme-types';
import { Button } from '../ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { 
  Palette, 
  LayoutDashboard, 
  Grid3X3, 
  Rows,
  Settings,
  Check,
  X
} from 'lucide-react';

interface ThemeLayoutSelectorProps {
  isOpen: boolean;
  onClose: () => void;
}

const ThemeLayoutSelector: React.FC<ThemeLayoutSelectorProps> = ({ isOpen, onClose }) => {
  const { currentTheme, setTheme } = useTheme();
  const [activeTab, setActiveTab] = useState<'themes' | 'layouts'>('themes');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [previewTheme, setPreviewTheme] = useState<string | null>(null);

  // Get filtered themes based on category
  const filteredThemes = getThemesByCategory(selectedCategory);

  // Theme preview handler
  const handleThemePreview = (themeId: string) => {
    setPreviewTheme(themeId);
    // Apply theme temporarily for preview
    setTheme(themeId);
  };

  const handleThemeSelect = (themeId: string) => {
    setTheme(themeId);
    setPreviewTheme(null);
    onClose();
  };

  const handleLayoutSelect = (layoutId: string) => {
    // Layout selection logic would go here
    console.log('Selected layout:', layoutId);
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
      <div className="bg-card border border-border rounded-2xl shadow-2xl w-full max-w-4xl max-h-[90vh] overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-border">
          <div className="flex items-center gap-3">
            <Settings className="w-6 h-6 text-primary" />
            <h2 className="text-xl font-bold text-foreground">Theme & Layout Settings</h2>
          </div>
          <Button variant="ghost" size="icon" onClick={onClose}>
            <X className="w-5 h-5" />
          </Button>
        </div>

        {/* Tab Navigation */}
        <div className="flex border-b border-border">
          <button
            className={`flex-1 flex items-center justify-center gap-2 py-4 px-6 font-medium transition-colors ${
              activeTab === 'themes' 
                ? 'text-primary border-b-2 border-primary bg-primary/5' 
                : 'text-muted-foreground hover:text-foreground'
            }`}
            onClick={() => setActiveTab('themes')}
          >
            <Palette className="w-5 h-5" />
            Themes
          </button>
          <button
            className={`flex-1 flex items-center justify-center gap-2 py-4 px-6 font-medium transition-colors ${
              activeTab === 'layouts' 
                ? 'text-primary border-b-2 border-primary bg-primary/5' 
                : 'text-muted-foreground hover:text-foreground'
            }`}
            onClick={() => setActiveTab('layouts')}
          >
            <LayoutDashboard className="w-5 h-5" />
            Layouts
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-hidden">
          {activeTab === 'themes' ? (
            // Themes Tab
            <div className="flex h-full">
              {/* Theme Categories Sidebar */}
              <div className="w-48 border-r border-border bg-muted/30 p-4">
                <h3 className="text-sm font-semibold text-foreground mb-3">Categories</h3>
                <div className="space-y-1">
                  {themeCategories.map((category) => (
                    <button
                      key={category.id}
                      className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors ${
                        selectedCategory === category.id
                          ? 'bg-primary text-primary-foreground'
                          : 'text-muted-foreground hover:bg-muted hover:text-foreground'
                      }`}
                      onClick={() => setSelectedCategory(category.id)}
                    >
                      {category.name}
                    </button>
                  ))}
                </div>
              </div>

              {/* Themes Grid */}
              <div className="flex-1 p-6 overflow-y-auto">
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
                  {filteredThemes.map((theme) => {
                    const isSelected = currentTheme.metadata.id === theme.metadata.id;
                    const isPreview = previewTheme === theme.metadata.id;
                    
                    return (
                      <Card 
                        key={theme.metadata.id}
                        className={`relative overflow-hidden transition-all hover:shadow-lg ${
                          isSelected ? 'ring-2 ring-primary' : ''
                        } ${isPreview ? 'ring-2 ring-accent scale-105' : ''}`}
                      >
                        <CardHeader className="p-3">
                          <div className="flex items-center justify-between">
                            <CardTitle className="text-sm font-medium truncate">
                              {theme.metadata.name}
                            </CardTitle>
                            {(isSelected || isPreview) && (
                              <Check className="w-4 h-4 text-primary" />
                            )}
                          </div>
                          <p className="text-xs text-muted-foreground truncate">
                            {theme.metadata.description}
                          </p>
                        </CardHeader>
                        <CardContent className="p-3 pt-0">
                          {/* Theme Preview */}
                          <div className="relative h-24 rounded-lg overflow-hidden mb-3">
                            <div 
                              className="absolute inset-0"
                              style={{
                                background: `hsl(${theme.colors.primary.h}, ${theme.colors.primary.s}%, ${theme.colors.primary.l}%)`
                              }}
                            />
                            <div className="absolute top-2 left-2 flex gap-1">
                              <div 
                                className="w-3 h-3 rounded-full"
                                style={{ backgroundColor: 'hsl(var(--background))' }}
                              />
                              <div 
                                className="w-3 h-3 rounded-full"
                                style={{ backgroundColor: 'hsl(var(--muted))' }}
                              />
                              <div 
                                className="w-3 h-3 rounded-full"
                                style={{ backgroundColor: 'hsl(var(--accent))' }}
                              />
                            </div>
                            <div className="absolute bottom-2 left-2 right-2">
                              <div 
                                className="h-2 rounded-full mb-1"
                                style={{ backgroundColor: 'hsl(var(--border))' }}
                              />
                              <div 
                                className="h-2 rounded-full"
                                style={{ backgroundColor: 'hsl(var(--muted))' }}
                              />
                            </div>
                          </div>
                          
                          {/* Action Buttons */}
                          <div className="flex gap-2">
                            <Button
                              size="sm"
                              variant={isPreview ? "default" : "outline"}
                              className="flex-1 text-xs"
                              onClick={() => handleThemePreview(theme.metadata.id)}
                            >
                              {isPreview ? 'Previewing' : 'Preview'}
                            </Button>
                            <Button
                              size="sm"
                              className="flex-1 text-xs"
                              onClick={() => handleThemeSelect(theme.metadata.id)}
                              disabled={isSelected}
                            >
                              {isSelected ? 'Selected' : 'Apply'}
                            </Button>
                          </div>
                        </CardContent>
                      </Card>
                    );
                  })}
                </div>
              </div>
            </div>
          ) : (
            // Layouts Tab
            <div className="p-6 overflow-y-auto">
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {layoutTemplates.map((template) => (
                  <Card key={template.id} className="hover:shadow-lg transition-shadow">
                    <CardHeader>
                      <div className="flex items-center gap-2">
                        <LayoutIcon layoutType={template.structure.sidebar || 'none'} />
                        <CardTitle className="text-lg">{template.name}</CardTitle>
                      </div>
                      <p className="text-sm text-muted-foreground">
                        {template.description}
                      </p>
                    </CardHeader>
                    <CardContent>
                      {/* Layout Preview */}
                      <div className="h-32 bg-muted rounded-lg mb-4 relative overflow-hidden">
                        <LayoutPreview template={template} />
                      </div>
                      
                      {/* Layout Features */}
                      <div className="space-y-2 mb-4">
                        <div className="flex items-center gap-2 text-sm">
                          <Check className="w-4 h-4 text-success" />
                          <span>Header: {template.structure.header ? 'Yes' : 'No'}</span>
                        </div>
                        <div className="flex items-center gap-2 text-sm">
                          <Check className="w-4 h-4 text-success" />
                          <span>Sidebar: {template.structure.sidebar || 'None'}</span>
                        </div>
                        <div className="flex items-center gap-2 text-sm">
                          <Check className="w-4 h-4 text-success" />
                          <span>Footer: {template.structure.footer ? 'Yes' : 'No'}</span>
                        </div>
                      </div>
                      
                      <Button 
                        className="w-full"
                        onClick={() => handleLayoutSelect(template.id)}
                      >
                        Select Layout
                      </Button>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

// Helper Components
const LayoutIcon: React.FC<{ layoutType: string }> = ({ layoutType }) => {
  switch (layoutType) {
    case 'left':
      return <Rows className="w-5 h-5 text-primary" />;
    case 'right':
      return <Rows className="w-5 h-5 text-primary rotate-180" />;
    case 'none':
      return <Grid3X3 className="w-5 h-5 text-primary" />;
    default:
      return <LayoutDashboard className="w-5 h-5 text-primary" />;
  }
};

const LayoutPreview: React.FC<{ template: LayoutTemplate }> = ({ template }) => {
  return (
    <div className="absolute inset-0 p-2">
      {/* Header */}
      {template.structure.header && (
        <div className="h-3 bg-primary rounded mb-1" />
      )}
      
      <div className="flex h-full gap-1">
        {/* Sidebar */}
        {template.structure.sidebar !== 'none' && (
          <div className={`w-8 ${
            template.structure.sidebar === 'left' ? 'order-first' : 'order-last'
          } bg-muted rounded`} />
        )}
        
        {/* Main Content */}
        <div className="flex-1 bg-card border border-border rounded" />
      </div>
      
      {/* Footer */}
      {template.structure.footer && (
        <div className="h-2 bg-muted rounded mt-1" />
      )}
    </div>
  );
};

export default ThemeLayoutSelector;