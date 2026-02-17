import React, { useState } from 'react';
import { useThemeStore } from '../../stores';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Label } from '../ui/label';
import { Slider } from '../ui/slider';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../ui/tabs';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../ui/card';
import { 
  Palette, 
  Download, 
  Upload, 
  RotateCcw, 
  Eye, 
  Settings,
  Sparkles,
  Contrast,
  Sun,
  Moon
} from 'lucide-react';
import { ThemeConfig, HSLColor } from '../../config/theme-types';

interface ThemeEditorProps {
  theme: ThemeConfig;
  onSave: (theme: ThemeConfig) => void;
  onCancel: () => void;
}

export function ThemeEditor({ theme, onSave, onCancel }: ThemeEditorProps) {
  const [editedTheme, setEditedTheme] = useState<ThemeConfig>(theme);
  const { applyTheme } = useThemeStore();

  const handleColorChange = (colorKey: string, h: number, s: number, l: number) => {
    setEditedTheme(prev => ({
      ...prev,
      colors: {
        ...prev.colors,
        [colorKey]: { h, s, l }
      },
      metadata: {
        ...prev.metadata,
        updatedAt: new Date()
      }
    }));
  };

  const handleBorderRadiusChange = (value: number) => {
    setEditedTheme(prev => ({
      ...prev,
      borderRadius: `${value}rem`,
      metadata: {
        ...prev.metadata,
        updatedAt: new Date()
      }
    }));
  };

  const handleNameChange = (name: string) => {
    setEditedTheme(prev => ({
      ...prev,
      metadata: {
        ...prev.metadata,
        name,
        updatedAt: new Date()
      }
    }));
  };

  const handleDescriptionChange = (description: string) => {
    setEditedTheme(prev => ({
      ...prev,
      metadata: {
        ...prev.metadata,
        description,
        updatedAt: new Date()
      }
    }));
  };

  const handleSave = () => {
    onSave(editedTheme);
    applyTheme(editedTheme);
  };

  const handleReset = () => {
    setEditedTheme(theme);
  };

  const handlePreview = () => {
    applyTheme(editedTheme);
  };

  const exportTheme = () => {
    const dataStr = JSON.stringify(editedTheme, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);
    const exportFileDefaultName = `${editedTheme.metadata.name.toLowerCase().replace(/\s+/g, '-')}-theme.json`;
    
    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', exportFileDefaultName);
    linkElement.click();
  };

  const importTheme = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const importedTheme = JSON.parse(e.target?.result as string);
          setEditedTheme(importedTheme);
        } catch (error) {
          console.error('Error importing theme:', error);
        }
      };
      reader.readAsText(file);
    }
  };

  const ColorPicker = ({ 
    label, 
    color, 
    onChange 
  }: { 
    label: string; 
    color: HSLColor; 
    onChange: (h: number, s: number, l: number) => void 
  }) => (
    <div className="space-y-2">
      <Label className="text-sm font-medium">{label}</Label>
      <div className="grid grid-cols-3 gap-2">
        <div className="space-y-1">
          <Label className="text-xs text-muted-foreground">Hue</Label>
          <Slider
            value={[color.h]}
            onValueChange={([h]) => onChange(h, color.s, color.l)}
            max={360}
            step={1}
          />
          <span className="text-xs text-muted-foreground">{Math.round(color.h)}°</span>
        </div>
        <div className="space-y-1">
          <Label className="text-xs text-muted-foreground">Saturation</Label>
          <Slider
            value={[color.s]}
            onValueChange={([s]: [number]) => onChange(color.h, s, color.l)}
            max={100}
            step={1}
          />
          <span className="text-xs text-muted-foreground">{Math.round(color.s)}%</span>
        </div>
        <div className="space-y-1">
          <Label className="text-xs text-muted-foreground">Lightness</Label>
          <Slider
            value={[color.l]}
            onValueChange={([l]: [number]) => onChange(color.h, color.s, l)}
            max={100}
            step={1}
          />
          <span className="text-xs text-muted-foreground">{Math.round(color.l)}%</span>
        </div>
      </div>
      <div 
        className="h-8 rounded-md border"
        style={{ backgroundColor: `hsl(${color.h}, ${color.s}%, ${color.l}%)` }}
      />
    </div>
  );

  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-2xl font-bold flex items-center gap-2">
            <Palette className="w-6 h-6" />
            Theme Editor
          </h2>
          <p className="text-muted-foreground">
            Customize your theme colors, spacing, and appearance
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={handlePreview}>
            <Eye className="w-4 h-4 mr-2" />
            Preview
          </Button>
          <Button variant="outline" size="sm" onClick={handleReset}>
            <RotateCcw className="w-4 h-4 mr-2" />
            Reset
          </Button>
          <Button variant="outline" size="sm" onClick={() => document.getElementById('import-theme')?.click()}>
            <Upload className="w-4 h-4 mr-2" />
            Import
          </Button>
          <input 
            id="import-theme" 
            type="file" 
            accept=".json" 
            className="hidden" 
            onChange={importTheme} 
          />
          <Button variant="outline" size="sm" onClick={exportTheme}>
            <Download className="w-4 h-4 mr-2" />
            Export
          </Button>
        </div>
      </div>

      <Tabs defaultValue="basic" className="space-y-6">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="basic" className="flex items-center gap-2">
            <Palette className="w-4 h-4" />
            Basic
          </TabsTrigger>
          <TabsTrigger value="advanced" className="flex items-center gap-2">
            <Settings className="w-4 h-4" />
            Advanced
          </TabsTrigger>
          <TabsTrigger value="layout" className="flex items-center gap-2">
            <Contrast className="w-4 h-4" />
            Layout
          </TabsTrigger>
          <TabsTrigger value="effects" className="flex items-center gap-2">
            <Sparkles className="w-4 h-4" />
            Effects
          </TabsTrigger>
        </TabsList>

        <TabsContent value="basic" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Theme Information</CardTitle>
              <CardDescription>
                Basic information about your theme
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="theme-name">Theme Name</Label>
                  <Input
                    id="theme-name"
                    value={editedTheme.metadata.name}
                    onChange={(e) => handleNameChange(e.target.value)}
                    placeholder="Enter theme name"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="theme-description">Description</Label>
                  <Input
                    id="theme-description"
                    value={editedTheme.metadata.description}
                    onChange={(e) => handleDescriptionChange(e.target.value)}
                    placeholder="Enter description"
                  />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Core Colors</CardTitle>
              <CardDescription>
                Primary and secondary colors for your theme
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <ColorPicker
                label="Primary Color"
                color={editedTheme.colors.primary}
                onChange={(h, s, l) => handleColorChange('primary', h, s, l)}
              />
              <ColorPicker
                label="Secondary Color"
                color={editedTheme.colors.secondary}
                onChange={(h, s, l) => handleColorChange('secondary', h, s, l)}
              />
              <ColorPicker
                label="Background Color"
                color={editedTheme.colors.background}
                onChange={(h, s, l) => handleColorChange('background', h, s, l)}
              />
              <ColorPicker
                label="Foreground Color"
                color={editedTheme.colors.foreground}
                onChange={(h, s, l) => handleColorChange('foreground', h, s, l)}
              />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="advanced" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Functional Colors</CardTitle>
              <CardDescription>
                Colors for specific UI states and functions
              </CardDescription>
            </CardHeader>
            <CardContent className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <ColorPicker
                label="Success"
                color={editedTheme.colors.success}
                onChange={(h, s, l) => handleColorChange('success', h, s, l)}
              />
              <ColorPicker
                label="Warning"
                color={editedTheme.colors.warning}
                onChange={(h, s, l) => handleColorChange('warning', h, s, l)}
              />
              <ColorPicker
                label="Error"
                color={editedTheme.colors.error}
                onChange={(h, s, l) => handleColorChange('error', h, s, l)}
              />
              <ColorPicker
                label="Info"
                color={editedTheme.colors.info}
                onChange={(h, s, l) => handleColorChange('info', h, s, l)}
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>UI Component Colors</CardTitle>
              <CardDescription>
                Colors for borders, inputs, and other UI elements
              </CardDescription>
            </CardHeader>
            <CardContent className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <ColorPicker
                label="Border"
                color={editedTheme.colors.border}
                onChange={(h, s, l) => handleColorChange('border', h, s, l)}
              />
              <ColorPicker
                label="Input"
                color={editedTheme.colors.input}
                onChange={(h, s, l) => handleColorChange('input', h, s, l)}
              />
              <ColorPicker
                label="Ring"
                color={editedTheme.colors.ring}
                onChange={(h, s, l) => handleColorChange('ring', h, s, l)}
              />
              <ColorPicker
                label="Muted"
                color={editedTheme.colors.muted}
                onChange={(h, s, l) => handleColorChange('muted', h, s, l)}
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Text Colors</CardTitle>
              <CardDescription>
                Colors for various text elements in your UI
              </CardDescription>
            </CardHeader>
            <CardContent className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <ColorPicker
                label="Text Primary"
                color={editedTheme.colors['text-primary']}
                onChange={(h, s, l) => handleColorChange('text-primary', h, s, l)}
              />
              <ColorPicker
                label="Text Secondary"
                color={editedTheme.colors['text-secondary']}
                onChange={(h, s, l) => handleColorChange('text-secondary', h, s, l)}
              />
              <ColorPicker
                label="Text Muted"
                color={editedTheme.colors['text-muted']}
                onChange={(h, s, l) => handleColorChange('text-muted', h, s, l)}
              />
              <ColorPicker
                label="Text Accent"
                color={editedTheme.colors['text-accent']}
                onChange={(h, s, l) => handleColorChange('text-accent', h, s, l)}
              />
              <ColorPicker
                label="Text Success"
                color={editedTheme.colors['text-success']}
                onChange={(h, s, l) => handleColorChange('text-success', h, s, l)}
              />
              <ColorPicker
                label="Text Warning"
                color={editedTheme.colors['text-warning']}
                onChange={(h, s, l) => handleColorChange('text-warning', h, s, l)}
              />
              <ColorPicker
                label="Text Error"
                color={editedTheme.colors['text-error']}
                onChange={(h, s, l) => handleColorChange('text-error', h, s, l)}
              />
              <ColorPicker
                label="Text Link"
                color={editedTheme.colors['text-link']}
                onChange={(h, s, l) => handleColorChange('text-link', h, s, l)}
              />
              <ColorPicker
                label="Text Inverse"
                color={editedTheme.colors['text-inverse']}
                onChange={(h, s, l) => handleColorChange('text-inverse', h, s, l)}
              />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="layout" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Spacing & Layout</CardTitle>
              <CardDescription>
                Control the spacing and layout properties
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-2">
                <Label className="text-sm font-medium">Border Radius</Label>
                <Slider
                  value={[parseFloat((editedTheme.borderRadius || '0.5rem').replace('rem', ''))]}
                  onValueChange={([value]: [number]) => handleBorderRadiusChange(value)}
                  max={2}
                  step={0.1}
                  className="w-full"
                />
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>0rem</span>
                  <span>{editedTheme.borderRadius}</span>
                  <span>2rem</span>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label className="text-sm font-medium">Card Style</Label>
                  <div className="flex gap-2">
                    <Button 
                      variant={editedTheme.metadata.tags?.includes('flat') ? "default" : "outline"}
                      size="sm"
                      onClick={() => {
                        const newTags = editedTheme.metadata.tags?.filter(t => t !== 'elevated') || [];
                        setEditedTheme(prev => ({
                          ...prev,
                          metadata: {
                            ...prev.metadata,
                            tags: [...newTags, 'flat']
                          }
                        }));
                      }}
                    >
                      Flat
                    </Button>
                    <Button 
                      variant={editedTheme.metadata.tags?.includes('elevated') ? "default" : "outline"}
                      size="sm"
                      onClick={() => {
                        const newTags = editedTheme.metadata.tags?.filter(t => t !== 'flat') || [];
                        setEditedTheme(prev => ({
                          ...prev,
                          metadata: {
                            ...prev.metadata,
                            tags: [...newTags, 'elevated']
                          }
                        }));
                      }}
                    >
                      Elevated
                    </Button>
                  </div>
                </div>
                
                <div className="space-y-2">
                  <Label className="text-sm font-medium">Theme Mode</Label>
                  <div className="flex gap-2">
                    <Button 
                      variant={editedTheme.metadata.tags?.includes('light') ? "default" : "outline"}
                      size="sm"
                      onClick={() => {
                        const newTags = editedTheme.metadata.tags?.filter(t => t !== 'dark') || [];
                        setEditedTheme(prev => ({
                          ...prev,
                          metadata: {
                            ...prev.metadata,
                            tags: [...newTags, 'light']
                          }
                        }));
                      }}
                    >
                      <Sun className="w-4 h-4 mr-1" />
                      Light
                    </Button>
                    <Button 
                      variant={editedTheme.metadata.tags?.includes('dark') ? "default" : "outline"}
                      size="sm"
                      onClick={() => {
                        const newTags = editedTheme.metadata.tags?.filter(t => t !== 'light') || [];
                        setEditedTheme(prev => ({
                          ...prev,
                          metadata: {
                            ...prev.metadata,
                            tags: [...newTags, 'dark']
                          }
                        }));
                      }}
                    >
                      <Moon className="w-4 h-4 mr-1" />
                      Dark
                    </Button>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="effects" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Visual Effects</CardTitle>
              <CardDescription>
                Add visual effects and animations to your theme
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <Label className="text-sm font-medium">Shadows</Label>
                    <p className="text-xs text-muted-foreground">
                      Enable or disable shadow effects
                    </p>
                  </div>
                  <Button
                    variant={editedTheme.metadata.tags?.includes('shadows') ? "default" : "outline"}
                    size="sm"
                    onClick={() => {
                      if (editedTheme.metadata.tags?.includes('shadows')) {
                        setEditedTheme(prev => ({
                          ...prev,
                          metadata: {
                            ...prev.metadata,
                            tags: prev.metadata.tags?.filter(t => t !== 'shadows') || []
                          }
                        }));
                      } else {
                        setEditedTheme(prev => ({
                          ...prev,
                          metadata: {
                            ...prev.metadata,
                            tags: [...(prev.metadata.tags || []), 'shadows']
                          }
                        }));
                      }
                    }}
                  >
                    {editedTheme.metadata.tags?.includes('shadows') ? 'Enabled' : 'Disabled'}
                  </Button>
                </div>

                <div className="flex items-center justify-between">
                  <div>
                    <Label className="text-sm font-medium">Transitions</Label>
                    <p className="text-xs text-muted-foreground">
                      Enable smooth transitions between states
                    </p>
                  </div>
                  <Button
                    variant={editedTheme.metadata.tags?.includes('transitions') ? "default" : "outline"}
                    size="sm"
                    onClick={() => {
                      if (editedTheme.metadata.tags?.includes('transitions')) {
                        setEditedTheme(prev => ({
                          ...prev,
                          metadata: {
                            ...prev.metadata,
                            tags: prev.metadata.tags?.filter(t => t !== 'transitions') || []
                          }
                        }));
                      } else {
                        setEditedTheme(prev => ({
                          ...prev,
                          metadata: {
                            ...prev.metadata,
                            tags: [...(prev.metadata.tags || []), 'transitions']
                          }
                        }));
                      }
                    }}
                  >
                    {editedTheme.metadata.tags?.includes('transitions') ? 'Enabled' : 'Disabled'}
                  </Button>
                </div>

                <div className="flex items-center justify-between">
                  <div>
                    <Label className="text-sm font-medium">Glass Effect</Label>
                    <p className="text-xs text-muted-foreground">
                      Enable frosted glass background effects
                    </p>
                  </div>
                  <Button
                    variant={editedTheme.metadata.tags?.includes('glass') ? "default" : "outline"}
                    size="sm"
                    onClick={() => {
                      if (editedTheme.metadata.tags?.includes('glass')) {
                        setEditedTheme(prev => ({
                          ...prev,
                          metadata: {
                            ...prev.metadata,
                            tags: prev.metadata.tags?.filter(t => t !== 'glass') || []
                          }
                        }));
                      } else {
                        setEditedTheme(prev => ({
                          ...prev,
                          metadata: {
                            ...prev.metadata,
                            tags: [...(prev.metadata.tags || []), 'glass']
                          }
                        }));
                      }
                    }}
                  >
                    {editedTheme.metadata.tags?.includes('glass') ? 'Enabled' : 'Disabled'}
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      <div className="flex justify-end gap-3 mt-8 pt-6 border-t">
        <Button variant="outline" onClick={onCancel}>
          Cancel
        </Button>
        <Button onClick={handleSave}>
          Save Theme
        </Button>
      </div>
    </div>
  );
}