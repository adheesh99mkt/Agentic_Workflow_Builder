import React, { useState } from 'react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';

import { Badge } from '../../components/ui/badge';
import { Plus, Trash2, Eye, Edit3 } from 'lucide-react';
import { SchemaMetadata } from '../../types/schema';

interface ViewInfo {
  definition: string;
  based_on: string[];
  description?: string;
}

interface ViewManagerProps {
  schemaMetadata: SchemaMetadata;
  views: Record<string, ViewInfo>;
  onCreateView: (viewName: string, selectedTables: string[], viewDefinition: string) => void;
  onDeleteView: (viewName: string) => void;
  onUpdateView: (viewName: string, viewDefinition: string) => void;
}

const ViewManager: React.FC<ViewManagerProps> = ({ 
  schemaMetadata, 
  views, 
  onCreateView, 
  onDeleteView, 
  onUpdateView 
}) => {
  const [isCreating, setIsCreating] = useState(false);
  const [viewName, setViewName] = useState('');
  const [selectedTables, setSelectedTables] = useState<string[]>([]);
  const [viewDefinition, setViewDefinition] = useState('');
  const [editingView, setEditingView] = useState<string | null>(null);
  const [editDefinition, setEditDefinition] = useState('');

  const tableNames = Object.keys(schemaMetadata.tables || {});

  const handleCreateView = () => {
    if (!viewName.trim() || selectedTables.length === 0 || !viewDefinition.trim()) {
      alert('Please fill in all fields');
      return;
    }
    
    onCreateView(viewName, selectedTables, viewDefinition);
    setViewName('');
    setSelectedTables([]);
    setViewDefinition('');
    setIsCreating(false);
  };

  const handleStartEdit = (viewName: string, definition: string) => {
    setEditingView(viewName);
    setEditDefinition(definition);
  };

  const handleUpdateView = () => {
    if (!editingView || !editDefinition.trim()) {
      alert('Please provide a valid view definition');
      return;
    }
    
    onUpdateView(editingView, editDefinition);
    setEditingView(null);
    setEditDefinition('');
  };

  const toggleTableSelection = (tableName: string) => {
    if (selectedTables.includes(tableName)) {
      setSelectedTables(selectedTables.filter(t => t !== tableName));
    } else {
      setSelectedTables([...selectedTables, tableName]);
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center justify-between">
            <span>Custom Views Manager</span>
            <Button 
              size="sm" 
              onClick={() => setIsCreating(!isCreating)}
              disabled={Object.keys(views).length >= 7}
            >
              <Plus className="w-4 h-4 mr-2" />
              Create View
              {Object.keys(views).length >= 7 && <span className="ml-2 text-xs">(Max 7 reached)</span>}
            </Button>
          </CardTitle>
        </CardHeader>
        <CardContent>
          {isCreating && (
            <div className="space-y-4 mb-6 p-4 border rounded-lg bg-secondary/50">
              <div>
                <Label htmlFor="viewName">View Name</Label>
                <Input
                  id="viewName"
                  value={viewName}
                  onChange={(e) => setViewName(e.target.value)}
                  placeholder="Enter a name for your view"
                />
              </div>
              
              <div>
                <Label>Selected Tables</Label>
                <div className="flex flex-wrap gap-2 mt-2">
                  {selectedTables.map(table => (
                    <Badge 
                      key={table} 
                      variant="secondary" 
                      className="cursor-pointer"
                      onClick={() => toggleTableSelection(table)}
                    >
                      {table}
                      <Trash2 className="w-3 h-3 ml-1" />
                    </Badge>
                  ))}
                </div>
                
                <div className="mt-2 grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-2">
                  {tableNames.map(tableName => (
                    <Button
                      key={tableName}
                      variant={selectedTables.includes(tableName) ? "default" : "outline"}
                      size="sm"
                      className="truncate text-xs"
                      onClick={() => toggleTableSelection(tableName)}
                    >
                      {tableName}
                    </Button>
                  ))}
                </div>
              </div>
              
              <div>
                <Label htmlFor="viewDefinition">SQL Definition</Label>
                <textarea
                  id="viewDefinition"
                  value={viewDefinition}
                  onChange={(e) => setViewDefinition(e.target.value)}
                  placeholder="Enter your SQL SELECT statement for the view"
                  className="w-full p-2 border rounded min-h-[100px] font-mono text-sm"
                />
              </div>
              
              <div className="flex gap-2">
                <Button onClick={handleCreateView}>Create View</Button>
                <Button 
                  variant="outline" 
                  onClick={() => {
                    setIsCreating(false);
                    setViewName('');
                    setSelectedTables([]);
                    setViewDefinition('');
                  }}
                >
                  Cancel
                </Button>
              </div>
            </div>
          )}
          
          <div className="space-y-4">
            <h3 className="font-medium">Existing Views ({Object.keys(views).length}/7)</h3>
            
            {Object.keys(views).length === 0 ? (
              <p className="text-muted-foreground text-sm">No custom views created yet. Create a view to bypass foreign key constraints.</p>
            ) : (
              <div className="grid gap-4">
                {Object.entries(views).map(([viewName, viewInfo]) => (
                  <Card key={viewName} className="border-2 border-dashed">
                    <CardHeader className="pb-2">
                      <CardTitle className="flex items-center justify-between text-base">
                        <div className="flex items-center gap-2">
                          <Eye className="w-4 h-4 text-primary" />
                          <span>{viewName}</span>
                        </div>
                        <div className="flex gap-2">
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => handleStartEdit(viewName, viewInfo.definition || '')}
                          >
                            <Edit3 className="w-3 h-3 mr-1" />
                            Edit
                          </Button>
                          <Button
                            size="sm"
                            variant="destructive"
                            onClick={() => onDeleteView(viewName)}
                          >
                            <Trash2 className="w-3 h-3" />
                          </Button>
                        </div>
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <pre className="text-xs bg-secondary p-2 rounded overflow-x-auto">
                        {viewInfo.definition || 'View definition not available'}
                      </pre>
                      <div className="mt-2 text-xs text-muted-foreground">
                        Based on tables: {Array.isArray(viewInfo.based_on) 
                          ? viewInfo.based_on.join(', ') 
                          : 'Unknown'}
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </div>
          
          {editingView && (
            <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
              <div className="bg-background border rounded-lg w-full max-w-2xl max-h-[80vh] overflow-auto">
                <div className="p-4 border-b">
                  <h3 className="font-medium">Editing View: {editingView}</h3>
                </div>
                <div className="p-4">
                  <Label htmlFor="editDefinition">SQL Definition</Label>
                  <textarea
                    id="editDefinition"
                    value={editDefinition}
                    onChange={(e) => setEditDefinition(e.target.value)}
                    className="w-full p-2 border rounded min-h-[200px] font-mono text-sm"
                  />
                  <div className="mt-4 flex justify-end gap-2">
                    <Button 
                      variant="outline" 
                      onClick={() => {
                        setEditingView(null);
                        setEditDefinition('');
                      }}
                    >
                      Cancel
                    </Button>
                    <Button onClick={handleUpdateView}>
                      Update View
                    </Button>
                  </div>
                </div>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default ViewManager;