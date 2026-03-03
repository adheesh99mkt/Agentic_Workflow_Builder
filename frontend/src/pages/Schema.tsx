/* eslint-disable @typescript-eslint/no-explicit-any */
import { useState, useMemo } from 'react';
import { useSchema, useUpdateSchemaManual, useScanSchema, useRelationships, useAddRelationship, useDeleteRelationship, useDBViews } from '../hooks/useSchema';
import { CheckCircle, AlertTriangle, Database, RefreshCcw, Search, Table as TableIcon, Key, Info, Terminal, X, Check, Loader2, Settings2, Link2, Plus, Trash2, ArrowRight, Eye } from 'lucide-react';
import { cn } from '../lib/utils';
import { SchemaMetadata, TableMetadata, RelationshipCreate } from '../types/schema';
import { Button } from '../components/ui/button';
import { Textarea } from '../components/ui/textarea';
import { H1, H4, P, Small } from '../components/ui/typography';

type ActiveTab = 'tables' | 'views' | 'relationships';

export function Schema() {
    const { data: schemaData, isLoading, error } = useSchema();
    const scanSchema = useScanSchema();
    const updateManual = useUpdateSchemaManual();
    const { data: relData, isLoading: relLoading } = useRelationships();
    const addRelationship = useAddRelationship();
    const deleteRelationship = useDeleteRelationship();
    const { data: dbViewsData, isLoading: dbViewsLoading, refetch: refetchDBViews } = useDBViews();

    const [activeTab, setActiveTab] = useState<ActiveTab>('tables');
    const [scanError, setScanError] = useState<string | null>(null);
    const [isJsonModalOpen, setIsJsonModalOpen] = useState(false);
    const [jsonInput, setJsonInput] = useState('');
    const [scannedMetadata, setScannedMetadata] = useState<SchemaMetadata | null>(null);
    const [selectedTables, setSelectedTables] = useState<Set<string>>(new Set());
    const [isEditingExisting, setIsEditingExisting] = useState(false);
    const [tableSearch, setTableSearch] = useState('');

    // Relationship modal state
    const [isRelModalOpen, setIsRelModalOpen] = useState(false);
    const [relForm, setRelForm] = useState<RelationshipCreate>({
        from_table: '',
        from_column: '',
        to_table: '',
        to_column: '',
        join_note: ''
    });
    const [relError, setRelError] = useState<string | null>(null);

    // View modal state
    const [isViewModalOpen, setIsViewModalOpen] = useState(false);
    const [viewForm, setViewForm] = useState({ name: '', sql: '' });
    const [viewSelectedTables, setViewSelectedTables] = useState<string[]>([]);
    const [viewError, setViewError] = useState<string | null>(null);

    const handleIntrospect = async () => {
        setScanError(null);
        setIsEditingExisting(false);
        try {
            const data = await scanSchema.mutateAsync();
            setScannedMetadata(data);
            setTableSearch('');

            if (schemaData?.schema_metadata?.tables) {
                const existingTableNames = Object.keys(schemaData.schema_metadata.tables);
                const validSelection = existingTableNames.filter(name => data.tables && data.tables[name]);

                if (validSelection.length > 0) {
                    setSelectedTables(new Set(validSelection));
                    return;
                }
            }

            setSelectedTables(new Set(Object.keys(data.tables || {})));
        } catch (e: any) {
            setScanError(e.response?.data?.detail || e.message);
        }
    };

    const handleEditExisting = () => {
        if (!schemaData?.schema_metadata) return;
        setScannedMetadata(schemaData.schema_metadata);
        const tables = schemaData.schema_metadata.tables || {};
        setSelectedTables(new Set(Object.keys(tables)));
        setIsEditingExisting(true);
        setTableSearch('');
    };

    const toggleTableSelection = (tableName: string) => {
        const next = new Set(selectedTables);
        if (next.has(tableName)) next.delete(tableName);
        else next.add(tableName);
        setSelectedTables(next);
    };

    const handleConfirmScan = async () => {
        if (!scannedMetadata) return;

        const tables = scannedMetadata.tables || {};
        const filteredTables = Object.fromEntries(
            Object.entries(tables).filter(([name]) => selectedTables.has(name))
        ) as unknown as Record<string, TableMetadata>;

        try {
            // Merge DB views from the scan with any existing custom views (manual ones not in DB)
            const dbViews = scannedMetadata.views || {};
            const existingCustomViews = schemaData?.schema_metadata?.views || {};
            const customOnlyViews = Object.fromEntries(
                Object.entries(existingCustomViews).filter(([name]) => !dbViews[name])
            );
            const schemaWithViews: SchemaMetadata = {
                tables: filteredTables,
                views: { ...customOnlyViews, ...dbViews }
            };
            await updateManual.mutateAsync(schemaWithViews);
            setScannedMetadata(null);
            setTableSearch('');
        } catch (e: any) {
            setScanError(e.response?.data?.detail || e.message);
        }
    };

    const handleManualSubmit = async () => {
        setScanError(null);
        try {
            const parsed = JSON.parse(jsonInput);
            await updateManual.mutateAsync(parsed);
            setIsJsonModalOpen(false);
            setJsonInput('');
        } catch (e: any) {
            setScanError(e instanceof SyntaxError ? "Invalid JSON format" : (e.response?.data?.detail || e.message));
        }
    };

    // Transform tables object to array for viewing
    const tables = useMemo(() => {
        if (!schemaData?.schema_metadata?.tables) return [];
        return Object.entries(schemaData.schema_metadata.tables).map(([name, data]) => ({
            name,
            ...data,
            columnCount: data.columns ? Object.keys(data.columns).length : 0
        }));
    }, [schemaData]);

    const tableNames = useMemo(() => tables.map(t => t.name).sort(), [tables]);

    const columnsForTable = (tableName: string): string[] => {
        if (!schemaData?.schema_metadata?.tables) return [];
        const t = schemaData.schema_metadata.tables[tableName];
        return t ? Object.keys(t.columns).sort() : [];
    };

    const handleAddRelationship = async () => {
        setRelError(null);
        if (!relForm.from_table || !relForm.from_column || !relForm.to_table || !relForm.to_column) {
            setRelError('All fields are required.');
            return;
        }
        try {
            await addRelationship.mutateAsync(relForm);
            setIsRelModalOpen(false);
            setRelForm({ from_table: '', from_column: '', to_table: '', to_column: '', join_note: '' });
        } catch (e: any) {
            setRelError(e.response?.data?.detail || e.message);
        }
    };

    const handleDeleteRelationship = async (fromTable: string, fromColumn: string) => {
        if (!confirm(`Remove relationship from ${fromTable}.${fromColumn}?`)) return;
        try {
            await deleteRelationship.mutateAsync({ fromTable, fromColumn });
        } catch (e: any) {
            setScanError(e.response?.data?.detail || e.message);
        }
    };

    const relationships = relData?.relationships ?? [];

    const handleCreateView = async () => {
        setViewError(null);
        if (!viewForm.name.trim() || !viewForm.sql.trim()) {
            setViewError('View name and SQL definition are required.');
            return;
        }
        if (!/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(viewForm.name.trim())) {
            setViewError('View name must start with a letter/underscore and contain only alphanumeric characters or underscores.');
            return;
        }
        try {
            const newView = {
                definition: viewForm.sql,
                based_on: viewSelectedTables,
                description: viewSelectedTables.length > 0 ? `View based on: ${viewSelectedTables.join(', ')}` : '',
                columns: {}
            };
            const updatedSchema = {
                ...schemaData!.schema_metadata,
                views: { ...schemaData?.schema_metadata?.views, [viewForm.name.trim()]: newView }
            };
            await updateManual.mutateAsync(updatedSchema);
            setIsViewModalOpen(false);
            setViewForm({ name: '', sql: '' });
            setViewSelectedTables([]);
        } catch (e: any) {
            setViewError(e.response?.data?.detail || e.message);
        }
    };

    const handleSyncViews = async () => {
        const dbViews = dbViewsData?.views || {};
        const existingCustomViews = schemaData?.schema_metadata?.views || {};
        // Keep custom views (manually created ones not coming from DB)
        const customOnlyViews = Object.fromEntries(
            Object.entries(existingCustomViews).filter(([name]) => !dbViews[name])
        );
        try {
            await updateManual.mutateAsync({
                ...schemaData!.schema_metadata,
                views: { ...customOnlyViews, ...dbViews }
            });
        } catch (e: any) {
            setScanError(e.response?.data?.detail || e.message);
        }
    };

    const handleDeleteCustomView = async (viewName: string) => {
        if (!confirm(`Remove custom view "${viewName}"?`)) return;
        try {
            const updatedViews = { ...schemaData!.schema_metadata!.views };
            delete updatedViews[viewName];
            await updateManual.mutateAsync({ ...schemaData!.schema_metadata, views: updatedViews });
        } catch (e: any) {
            setScanError(e.response?.data?.detail || e.message);
        }
    };

    const mergedViews = useMemo(() => {
        const dbViews = dbViewsData?.views || {};
        const customViews = schemaData?.schema_metadata?.views || {};
        const result: { name: string; info: any; source: 'db' | 'custom' }[] = [];
        for (const [name, info] of Object.entries(dbViews)) {
            result.push({ name, info, source: 'db' });
        }
        for (const [name, info] of Object.entries(customViews)) {
            if (!dbViews[name]) {
                result.push({ name, info: { ...info, columns: (info as any).columns || {} }, source: 'custom' });
            }
        }
        return result;
    }, [dbViewsData, schemaData]);

    return (
        <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto">
            {/* Header */}
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6 mb-8">
                <div className="space-y-1">
                    <h1 className="text-3xl sm:text-4xl font-bold tracking-tight">Data Schema</h1>
                    <p className="text-muted-foreground text-base sm:text-lg">Automated database mapping for AI context optimization.</p>
                </div>

                <div className="flex w-full md:w-auto flex-col sm:flex-row items-stretch sm:items-center gap-3">
                    {activeTab === 'tables' && (
                        <>
                            <button
                                onClick={handleEditExisting}
                                disabled={tables.length === 0}
                                className="bg-secondary text-secondary-foreground px-6 h-11 rounded-md font-bold hover:bg-muted transition-all inline-flex items-center justify-center gap-2 disabled:opacity-50"
                            >
                                <Settings2 className="w-5 h-5" />
                                Manage Tables
                            </button>
                            <button
                                onClick={handleIntrospect}
                                disabled={scanSchema.isPending}
                                className="bg-primary text-primary-foreground px-6 h-11 rounded-md font-bold shadow-lg shadow-primary/20 hover:opacity-90 transition-all inline-flex items-center justify-center gap-2 disabled:opacity-50"
                            >
                                {scanSchema.isPending ? (
                                    <RefreshCcw className="w-5 h-5 animate-spin" />
                                ) : (
                                    <Search className="w-5 h-5" />
                                )}
                                {tables.length > 0 ? 'Update & Sync' : 'Scan Database Now'}
                            </button>
                        </>
                    )}
                    {activeTab === 'relationships' && (
                        <button
                            onClick={() => { setIsRelModalOpen(true); setRelError(null); }}
                            disabled={tables.length === 0}
                            className="bg-primary text-primary-foreground px-6 h-11 rounded-md font-bold shadow-lg shadow-primary/20 hover:opacity-90 transition-all inline-flex items-center justify-center gap-2 disabled:opacity-50"
                        >
                            <Plus className="w-5 h-5" />
                            Add Relationship
                        </button>
                    )}
                    {activeTab === 'views' && (
                        <>
                            <button
                                onClick={handleSyncViews}
                                disabled={updateManual.isPending || !dbViewsData?.views || Object.keys(dbViewsData.views).length === 0}
                                className="bg-secondary text-secondary-foreground px-6 h-11 rounded-md font-bold hover:bg-muted transition-all inline-flex items-center justify-center gap-2 disabled:opacity-50"
                            >
                                {updateManual.isPending ? (
                                    <RefreshCcw className="w-5 h-5 animate-spin" />
                                ) : (
                                    <RefreshCcw className="w-5 h-5" />
                                )}
                                Sync Views from DB
                            </button>
                            <button
                                onClick={() => { setIsViewModalOpen(true); setViewError(null); setViewForm({ name: '', sql: '' }); setViewSelectedTables([]); }}
                                className="bg-primary text-primary-foreground px-6 h-11 rounded-md font-bold shadow-lg shadow-primary/20 hover:opacity-90 transition-all inline-flex items-center justify-center gap-2"
                            >
                                <Plus className="w-5 h-5" />
                                Create View
                            </button>
                        </>
                    )}
                </div>
            </div>

            {/* Tabs */}
            <div className="flex gap-1 mb-8 bg-muted/40 p-1 rounded-md w-fit border border-border">
                <button
                    onClick={() => setActiveTab('tables')}
                    className={cn(
                        "flex items-center gap-2 px-5 h-9 rounded-md text-sm font-semibold transition-all",
                        activeTab === 'tables'
                            ? "bg-card shadow text-foreground border border-border"
                            : "text-muted-foreground hover:text-foreground"
                    )}
                >
                    <Database className="w-4 h-4" />
                    Tables
                    {tables.length > 0 && (
                        <span className="text-[10px] bg-primary/10 text-primary px-1.5 py-0.5 rounded-md font-bold">{tables.length}</span>
                    )}
                </button>
                <button
                    onClick={() => setActiveTab('views')}
                    className={cn(
                        "flex items-center gap-2 px-5 h-9 rounded-md text-sm font-semibold transition-all",
                        activeTab === 'views'
                            ? "bg-card shadow text-foreground border border-border"
                            : "text-muted-foreground hover:text-foreground"
                    )}
                >
                    <Eye className="w-4 h-4" />
                    Views
                    {dbViewsData?.views && Object.keys(dbViewsData.views).length > 0 && (
                        <span className="text-[10px] bg-primary/10 text-primary px-1.5 py-0.5 rounded-md font-bold">{Object.keys(dbViewsData.views).length}</span>
                    )}
                </button>
                <button
                    onClick={() => setActiveTab('relationships')}
                    className={cn(
                        "flex items-center gap-2 px-5 h-9 rounded-md text-sm font-semibold transition-all",
                        activeTab === 'relationships'
                            ? "bg-card shadow text-foreground border border-border"
                            : "text-muted-foreground hover:text-foreground"
                    )}
                >
                    <Link2 className="w-4 h-4" />
                    Relationships
                    {relationships.length > 0 && (
                        <span className="text-[10px] bg-primary/10 text-primary px-1.5 py-0.5 rounded-md font-bold">{relationships.length}</span>
                    )}
                </button>
            </div>

            {/* Modals */}
            {isJsonModalOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-background/80 backdrop-blur-sm">
                    <div className="bg-card border border-border w-full max-w-2xl rounded-md shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
                        <div className="p-4 sm:p-6 border-b flex justify-between items-center gap-3">
                            <div>
                                <H1>Manual Schema Import</H1>
                                <P className="text-muted-foreground">Paste your database metadata JSON below.</P>
                            </div>
                            <Button variant="ghost" size="icon" onClick={() => setIsJsonModalOpen(false)} className="h-11 w-11">
                                <X className="w-5 h-5" />
                            </Button>
                        </div>
                        <div className="custom-scroll p-4 sm:p-6 overflow-y-auto space-y-4">
                            <div className="bg-blue-500/5 border border-blue-500/10 p-4 rounded-md space-y-2">
                                <H4 className="text-xs font-bold text-blue-600 dark:text-blue-400 uppercase flex items-center gap-2">
                                    <Terminal className="w-3.5 h-3.5" /> pgAdmin Script
                                </H4>
                                <Small className="text-blue-600/70 dark:text-blue-400/70">
                                    If you can't connect, run the SQL script in pgAdmin to generate this JSON.
                                </Small>
                            </div>
                            <Textarea
                                className="w-full h-80 font-mono text-xs"
                                placeholder='{ "tables": { ... } }'
                                value={jsonInput}
                                onChange={(e) => setJsonInput(e.target.value)}
                            />
                        </div>
                        <div className="p-4 sm:p-6 border-t bg-muted/20 flex flex-col sm:flex-row sm:justify-end gap-3">
                            <Button variant="outline" onClick={() => setIsJsonModalOpen(false)}>Cancel</Button>
                            <Button onClick={handleManualSubmit} disabled={!jsonInput.trim() || updateManual.isPending} className="gap-2">
                                {updateManual.isPending ? <RefreshCcw className="w-4 h-4 animate-spin" /> : <CheckCircle className="w-4 h-4" />}
                                Save Metadata
                            </Button>
                        </div>
                    </div>
                </div>
            )}

            {scannedMetadata && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-background/80 backdrop-blur-sm">
                    <div className="bg-card border border-border w-full max-w-4xl rounded-md shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
                        <div className="p-4 sm:p-6 border-b flex justify-between items-center gap-3 bg-muted/20">
                            <div>
                                <h1 className="text-xl font-bold">{isEditingExisting ? 'Manage Tables' : 'Tables Discovered'}</h1>
                                <p className="text-sm text-muted-foreground">
                                    {isEditingExisting ? "Toggle visibility of tables currently in your metadata." : "Select the tables you want the AI to be able to query."}
                                </p>
                            </div>
                            <button onClick={() => { setScannedMetadata(null); setTableSearch(''); }} className="h-11 w-11 inline-flex items-center justify-center hover:bg-muted rounded-md">
                                <X className="w-5 h-5" />
                            </button>
                        </div>
                        <div className="p-4 border-b bg-muted/5">
                            <div className="relative">
                                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                                <input
                                    type="text"
                                    placeholder="Search tables..."
                                    className="w-full pl-10 pr-4 h-11 bg-background border border-border rounded-md text-sm focus:ring-2 focus:ring-primary/20 outline-none"
                                    value={tableSearch}
                                    onChange={(e) => setTableSearch(e.target.value)}
                                    autoFocus
                                />
                            </div>
                        </div>
                        <div className="custom-scroll p-4 sm:p-6 overflow-y-auto flex-1">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {Object.entries(scannedMetadata.tables || {})
                                    .filter(([name]) => name.toLowerCase().includes(tableSearch.toLowerCase()))
                                    .map(([name, data]) => {
                                        const isSelected = selectedTables.has(name);
                                        return (
                                            <div key={name} onClick={() => toggleTableSelection(name)}
                                                className={cn("p-4 border rounded-md cursor-pointer transition-all flex gap-4 group",
                                                    isSelected ? "bg-primary/5 border-primary shadow-sm" : "bg-muted/30 border-border border-dashed opacity-60 hover:opacity-100"
                                                )}
                                            >
                                                <div className={cn("w-6 h-6 rounded-md flex items-center justify-center shrink-0 border transition-all",
                                                    isSelected ? "bg-primary border-primary text-white" : "bg-card border-border group-hover:border-primary/50"
                                                )}>
                                                    {isSelected && <Check className="w-4 h-4" />}
                                                </div>
                                                <div className="flex-1 overflow-hidden">
                                                    <div className="font-bold truncate">{name}</div>
                                                    <div className="text-[10px] text-muted-foreground flex gap-2">
                                                        <span>{Object.keys(data.columns || {}).length} columns</span>
                                                        {Object.values(data.columns || {}).some(c => c.primary_key) && (
                                                            <span className="text-amber-600 flex items-center gap-0.5"><Key className="w-2.5 h-2.5" /> PK</span>
                                                        )}
                                                    </div>
                                                </div>
                                            </div>
                                        );
                                    })}
                            </div>
                        </div>
                        <div className="p-4 sm:p-6 border-t bg-muted/20 flex flex-col sm:flex-row sm:justify-end gap-3 sm:items-center">
                            <div className="text-sm font-bold flex-1 order-1 sm:order-none">{selectedTables.size} tables selected for mapping</div>
                            <Button variant="outline" onClick={() => setScannedMetadata(null)} className="h-11 px-4 text-sm font-medium hover:text-foreground transition-colors">Cancel</Button>
                            <Button onClick={handleConfirmScan} disabled={selectedTables.size === 0 || updateManual.isPending}
                                className="px-8 h-11 rounded-md font-bold shadow-lg shadow-primary/20 hover:opacity-90 transition-all inline-flex items-center justify-center gap-2 disabled:opacity-50">
                                {updateManual.isPending ? <RefreshCcw className="w-4 h-4 animate-spin" /> : <CheckCircle className="w-4 h-4" />}
                                Confirm & Save Metadata
                            </Button>
                        </div>
                    </div>
                </div>
            )}

            {/* Add Relationship Modal */}
            {isRelModalOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-background/80 backdrop-blur-sm">
                    <div className="bg-card border border-border w-full max-w-lg rounded-md shadow-2xl overflow-hidden flex flex-col">
                        <div className="p-5 border-b flex justify-between items-center">
                            <div>
                                <h2 className="text-lg font-bold">Define Table Relationship</h2>
                                <p className="text-sm text-muted-foreground mt-0.5">Help the AI understand how your tables connect.</p>
                            </div>
                            <button onClick={() => setIsRelModalOpen(false)} className="h-9 w-9 inline-flex items-center justify-center hover:bg-muted rounded-md">
                                <X className="w-4 h-4" />
                            </button>
                        </div>

                        <div className="p-5 space-y-4">
                            {relError && (
                                <div className="p-3 bg-red-500/10 border border-red-500/20 rounded-md text-sm text-red-600 flex items-center gap-2">
                                    <AlertTriangle className="w-4 h-4 shrink-0" /> {relError}
                                </div>
                            )}

                            <div className="bg-muted/30 rounded-md p-4 space-y-4">
                                <p className="text-xs font-bold text-muted-foreground uppercase tracking-wider">From (child table)</p>
                                <div className="grid grid-cols-2 gap-3">
                                    <div className="space-y-1.5">
                                        <label className="text-xs font-medium text-muted-foreground">Table</label>
                                        <select
                                            className="w-full h-10 bg-background border border-border rounded-md px-3 text-sm focus:ring-2 focus:ring-primary/20 outline-none"
                                            value={relForm.from_table}
                                            onChange={e => setRelForm(f => ({ ...f, from_table: e.target.value, from_column: '' }))}
                                        >
                                            <option value="">Select table…</option>
                                            {tableNames.map(t => <option key={t} value={t}>{t}</option>)}
                                        </select>
                                    </div>
                                    <div className="space-y-1.5">
                                        <label className="text-xs font-medium text-muted-foreground">Column</label>
                                        <select
                                            className="w-full h-10 bg-background border border-border rounded-md px-3 text-sm focus:ring-2 focus:ring-primary/20 outline-none disabled:opacity-50"
                                            value={relForm.from_column}
                                            onChange={e => setRelForm(f => ({ ...f, from_column: e.target.value }))}
                                            disabled={!relForm.from_table}
                                        >
                                            <option value="">Select column…</option>
                                            {columnsForTable(relForm.from_table).map(c => <option key={c} value={c}>{c}</option>)}
                                        </select>
                                    </div>
                                </div>
                            </div>

                            <div className="flex justify-center">
                                <ArrowRight className="w-5 h-5 text-muted-foreground" />
                            </div>

                            <div className="bg-muted/30 rounded-md p-4 space-y-4">
                                <p className="text-xs font-bold text-muted-foreground uppercase tracking-wider">To (parent / referenced table)</p>
                                <div className="grid grid-cols-2 gap-3">
                                    <div className="space-y-1.5">
                                        <label className="text-xs font-medium text-muted-foreground">Table</label>
                                        <select
                                            className="w-full h-10 bg-background border border-border rounded-md px-3 text-sm focus:ring-2 focus:ring-primary/20 outline-none"
                                            value={relForm.to_table}
                                            onChange={e => setRelForm(f => ({ ...f, to_table: e.target.value, to_column: '' }))}
                                        >
                                            <option value="">Select table…</option>
                                            {tableNames.map(t => <option key={t} value={t}>{t}</option>)}
                                        </select>
                                    </div>
                                    <div className="space-y-1.5">
                                        <label className="text-xs font-medium text-muted-foreground">Column</label>
                                        <select
                                            className="w-full h-10 bg-background border border-border rounded-md px-3 text-sm focus:ring-2 focus:ring-primary/20 outline-none disabled:opacity-50"
                                            value={relForm.to_column}
                                            onChange={e => setRelForm(f => ({ ...f, to_column: e.target.value }))}
                                            disabled={!relForm.to_table}
                                        >
                                            <option value="">Select column…</option>
                                            {columnsForTable(relForm.to_table).map(c => <option key={c} value={c}>{c}</option>)}
                                        </select>
                                    </div>
                                </div>
                            </div>

                            <div className="space-y-1.5">
                                <label className="text-xs font-medium text-muted-foreground">Join note (optional — helps the AI)</label>
                                <input
                                    type="text"
                                    placeholder="e.g. Each invoice belongs to one tenant"
                                    className="w-full h-10 bg-background border border-border rounded-md px-3 text-sm focus:ring-2 focus:ring-primary/20 outline-none"
                                    value={relForm.join_note}
                                    onChange={e => setRelForm(f => ({ ...f, join_note: e.target.value }))}
                                />
                            </div>
                        </div>

                        <div className="p-5 border-t bg-muted/20 flex justify-end gap-3">
                            <Button variant="outline" onClick={() => setIsRelModalOpen(false)}>Cancel</Button>
                            <Button onClick={handleAddRelationship} disabled={addRelationship.isPending} className="gap-2">
                                {addRelationship.isPending ? <RefreshCcw className="w-4 h-4 animate-spin" /> : <Link2 className="w-4 h-4" />}
                                Save Relationship
                            </Button>
                        </div>
                    </div>
                </div>
            )}

            {/* Create View Modal */}
            {isViewModalOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-background/80 backdrop-blur-sm">
                    <div className="bg-card border border-border w-full max-w-2xl rounded-md shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
                        <div className="p-5 border-b flex justify-between items-center">
                            <div>
                                <h2 className="text-lg font-bold">Create Custom View</h2>
                                <p className="text-sm text-muted-foreground mt-0.5">Define a SQL view to simplify complex queries for AI agents.</p>
                            </div>
                            <button onClick={() => setIsViewModalOpen(false)} className="h-9 w-9 inline-flex items-center justify-center hover:bg-muted rounded-md">
                                <X className="w-4 h-4" />
                            </button>
                        </div>

                        <div className="custom-scroll p-5 overflow-y-auto flex-1 space-y-4">
                            {viewError && (
                                <div className="p-3 bg-red-500/10 border border-red-500/20 rounded-md text-sm text-red-600 flex items-center gap-2">
                                    <AlertTriangle className="w-4 h-4 shrink-0" /> {viewError}
                                </div>
                            )}

                            <div className="space-y-1.5">
                                <label className="text-xs font-medium text-muted-foreground">View Name</label>
                                <input
                                    type="text"
                                    placeholder="e.g. customer_orders_summary"
                                    className="w-full h-10 bg-background border border-border rounded-md px-3 text-sm focus:ring-2 focus:ring-primary/20 outline-none"
                                    value={viewForm.name}
                                    onChange={e => setViewForm(f => ({ ...f, name: e.target.value }))}
                                    autoFocus
                                />
                            </div>

                            {tableNames.length > 0 && (
                                <div className="space-y-2">
                                    <label className="text-xs font-medium text-muted-foreground">Based on Tables (optional)</label>
                                    <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                                        {tableNames.map(t => (
                                            <button
                                                key={t}
                                                type="button"
                                                onClick={() => setViewSelectedTables(prev =>
                                                    prev.includes(t) ? prev.filter(x => x !== t) : [...prev, t]
                                                )}
                                                className={cn(
                                                    "text-xs px-3 h-8 rounded-md border font-medium transition-all truncate text-left",
                                                    viewSelectedTables.includes(t)
                                                        ? "bg-primary/10 border-primary text-primary"
                                                        : "bg-background border-border text-muted-foreground hover:border-primary/50"
                                                )}
                                            >
                                                {t}
                                            </button>
                                        ))}
                                    </div>
                                </div>
                            )}

                            <div className="space-y-1.5">
                                <label className="text-xs font-medium text-muted-foreground">SQL Definition</label>
                                <textarea
                                    placeholder="CREATE VIEW my_view AS&#10;SELECT ..."
                                    className="w-full h-40 bg-background border border-border rounded-md p-3 text-sm font-mono focus:ring-2 focus:ring-primary/20 outline-none resize-none"
                                    value={viewForm.sql}
                                    onChange={e => setViewForm(f => ({ ...f, sql: e.target.value }))}
                                />
                            </div>
                        </div>

                        <div className="p-5 border-t bg-muted/20 flex justify-end gap-3">
                            <Button variant="outline" onClick={() => setIsViewModalOpen(false)}>Cancel</Button>
                            <Button onClick={handleCreateView} disabled={updateManual.isPending} className="gap-2">
                                {updateManual.isPending ? <RefreshCcw className="w-4 h-4 animate-spin" /> : <Eye className="w-4 h-4" />}
                                Create View
                            </Button>
                        </div>
                    </div>
                </div>
            )}

            {/* Error */}
            {(error || scanError) && (
                <div className="mb-8 p-4 bg-red-500/10 border border-red-500/20 rounded-md flex items-center gap-3 text-red-600 dark:text-red-400">
                    <AlertTriangle className="w-5 h-5 shrink-0" />
                    <p className="text-sm font-medium">{scanError || "Failed to load schema information."}</p>
                </div>
            )}

            {/* Tab Content */}
            {activeTab === 'tables' && (
                <div className="grid grid-cols-1 xl:grid-cols-4 gap-8">
                    {/* Sidebar */}
                    <div className="xl:col-span-1 space-y-6">
                        <div className="bg-card border border-border rounded-md p-6 shadow-sm">
                            <h3 className="text-sm font-bold text-muted-foreground uppercase tracking-wider mb-4">Schema Health</h3>
                            <div className="space-y-4">
                                <div className="flex justify-between items-end">
                                    <span className="text-sm text-muted-foreground">Total Tables</span>
                                    <span className="text-2xl font-bold">{tables.length}</span>
                                </div>
                                <div className="flex justify-between items-end">
                                    <span className="text-sm text-muted-foreground">Version</span>
                                    <span className="text-2xl font-bold text-primary">v{schemaData?.version || 0}</span>
                                </div>
                                <div className="pt-4 border-t">
                                    <div className="flex items-center gap-2 text-xs text-muted-foreground">
                                        <Info className="w-3.5 h-3.5" />
                                        <span>Metadata is used to feed the AI context generator.</span>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div className="bg-blue-500/5 border border-blue-500/10 rounded-md p-6">
                            <h3 className="text-sm font-bold text-blue-600 dark:text-blue-400 mb-2">Automated Extraction</h3>
                            <p className="text-xs text-blue-600/70 dark:text-blue-400/70 leading-relaxed">
                                We pull constraints, indexes, and descriptions directly from your database's information_schema.
                                Manual CSV uploads are deprecated for security and accuracy.
                            </p>
                        </div>
                    </div>

                    {/* Tables Grid */}
                    <div className="xl:col-span-3">
                        <div className="bg-card border border-border rounded-md shadow-sm min-h-[600px] overflow-hidden">
                            <div className="p-4 sm:p-6 border-b bg-muted/30 flex flex-wrap justify-between items-center gap-2">
                                <h3 className="font-bold flex items-center gap-2">
                                    <Database className="w-5 h-5 text-primary" />
                                    Detected Tables
                                </h3>
                                {schemaData && (
                                    <span className="text-[10px] font-bold bg-green-500/10 text-green-600 px-3 py-1 rounded-md inline-flex items-center gap-1.5 uppercase tracking-tighter">
                                        <CheckCircle className="w-3 h-3" /> Live Sync
                                    </span>
                                )}
                            </div>

                            {isLoading ? (
                                <div className="flex flex-col items-center justify-center py-32 gap-4">
                                    <Loader2 className="w-10 h-10 text-primary animate-spin" />
                                    <p className="text-muted-foreground animate-pulse">Loading schema structure...</p>
                                </div>
                            ) : tables.length === 0 ? (
                                <div className="flex flex-col items-center justify-center py-32 text-center px-10">
                                    <div className="w-20 h-20 bg-muted/50 rounded-md flex items-center justify-center mb-6">
                                        <TableIcon className="w-10 h-10 text-muted-foreground opacity-20" />
                                    </div>
                                    <h4 className="text-xl font-bold">No Tables Found</h4>
                                    <p className="text-muted-foreground mt-2 max-w-sm">
                                        Your schema is currently empty. Click 'Scan Database' to automatically pull your data structure.
                                    </p>
                                </div>
                            ) : (
                                <div className="divide-y divide-border">
                                    {tables.map((table, idx) => (
                                        <div key={idx} className="p-6 hover:bg-muted/30 transition-colors group">
                                            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                                                <div>
                                                    <div className="flex items-center gap-3">
                                                        <span className="text-lg font-bold tracking-tight">{table.name}</span>
                                                        <span className="text-[10px] font-bold bg-secondary text-muted-foreground px-2 py-0.5 rounded uppercase tracking-widest">
                                                            {table.columnCount} columns
                                                        </span>
                                                    </div>
                                                    <p className="text-sm text-muted-foreground mt-1 line-clamp-1 italic">
                                                        {table.description || "No description provided from database."}
                                                    </p>
                                                </div>
                                            </div>

                                            <div className="mt-4 flex flex-wrap gap-2">
                                                {table.columns && Object.entries(table.columns).slice(0, 10).map(([colName, colData], cIdx: number) => (
                                                    <div key={cIdx} className={cn(
                                                        "flex items-center gap-1.5 text-[10px] bg-background border border-border px-2.5 py-1 rounded-md",
                                                        colData.primary_key && "border-amber-500/30 bg-amber-500/5",
                                                        colData.foreign_key?.is_fk && !colData.primary_key && "border-blue-500/30 bg-blue-500/5"
                                                    )}>
                                                        {colData.primary_key && <Key className="w-2.5 h-2.5 text-amber-500" />}
                                                        {colData.foreign_key?.is_fk && !colData.primary_key && <Link2 className="w-2.5 h-2.5 text-blue-500" />}
                                                        <span className="font-semibold">{colName}</span>
                                                        <span className="text-muted-foreground italic opacity-70">({colData.type})</span>
                                                    </div>
                                                ))}
                                                {table.columnCount > 10 && (
                                                    <span className="text-[10px] text-muted-foreground flex items-center pl-2">
                                                        +{table.columnCount - 10} more columns
                                                    </span>
                                                )}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            )}
            
            {activeTab === 'views' && (
                <div className="grid grid-cols-1 xl:grid-cols-4 gap-8">
                    {/* Sidebar */}
                    <div className="xl:col-span-1 space-y-6">
                        <div className="bg-card border border-border rounded-md p-6 shadow-sm">
                            <h3 className="text-sm font-bold text-muted-foreground uppercase tracking-wider mb-4">Views</h3>
                            <div className="space-y-4">
                                <div className="flex justify-between items-end">
                                    <span className="text-sm text-muted-foreground">DB Views</span>
                                    <span className="text-2xl font-bold">{mergedViews.filter(v => v.source === 'db').length}</span>
                                </div>
                                <div className="flex justify-between items-end">
                                    <span className="text-sm text-muted-foreground">Custom Views</span>
                                    <span className="text-2xl font-bold text-primary">{mergedViews.filter(v => v.source === 'custom').length}</span>
                                </div>
                                <div className="pt-4 border-t">
                                    <div className="flex items-center gap-2 text-xs text-muted-foreground">
                                        <Info className="w-3.5 h-3.5" />
                                        <span>Views bypass foreign key constraints for easier AI queries.</span>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div className="bg-purple-500/5 border border-purple-500/10 rounded-md p-6">
                            <h3 className="text-sm font-bold text-purple-600 dark:text-purple-400 mb-2">View Creation</h3>
                            <p className="text-xs text-purple-600/70 dark:text-purple-400/70 leading-relaxed">
                                Click <strong>Create View</strong> above to define a SQL view across your tables. Custom views are tracked by the platform for AI query context.
                            </p>
                        </div>
                    </div>

                    {/* Views Table */}
                    <div className="xl:col-span-3">
                        <div className="bg-card border border-border rounded-md shadow-sm min-h-[400px] overflow-hidden">
                            <div className="p-4 sm:p-6 border-b bg-muted/30 flex items-center justify-between gap-2">
                                <h3 className="font-bold flex items-center gap-2">
                                    <Eye className="w-5 h-5 text-primary" />
                                    Views
                                </h3>
                                <button
                                    onClick={() => refetchDBViews()}
                                    disabled={dbViewsLoading}
                                    className="flex items-center gap-1.5 text-xs text-muted-foreground hover:text-foreground transition-colors"
                                >
                                    <RefreshCcw className={cn("w-3.5 h-3.5", dbViewsLoading && "animate-spin")} />
                                    Refresh
                                </button>
                            </div>

                            {dbViewsLoading ? (
                                <div className="flex flex-col items-center justify-center py-24 gap-4">
                                    <Loader2 className="w-8 h-8 text-primary animate-spin" />
                                    <p className="text-muted-foreground animate-pulse text-sm">Loading views...</p>
                                </div>
                            ) : mergedViews.length === 0 ? (
                                <div className="flex flex-col items-center justify-center py-24 text-center px-10">
                                    <div className="w-16 h-16 bg-muted/50 rounded-md flex items-center justify-center mb-5">
                                        <Eye className="w-8 h-8 text-muted-foreground opacity-20" />
                                    </div>
                                    <h4 className="text-lg font-bold">No Views Found</h4>
                                    <p className="text-muted-foreground mt-2 max-w-sm text-sm">
                                        No views exist in the database. Click <strong>Create View</strong> to define a custom view.
                                    </p>
                                </div>
                            ) : (
                                <>
                                    <div className="grid grid-cols-[1fr_2fr_100px_44px] gap-3 px-6 py-3 bg-muted/20 border-b text-[10px] font-bold text-muted-foreground uppercase tracking-wider">
                                        <span>View Name</span>
                                        <span>Columns</span>
                                        <span>Source</span>
                                        <span></span>
                                    </div>
                                    <div className="divide-y divide-border">
                                        {mergedViews.map(({ name, info, source }) => (
                                            <div key={name} className="grid grid-cols-[1fr_2fr_100px_44px] gap-3 px-6 py-4 items-start hover:bg-muted/20 transition-colors group">
                                                <div className="min-w-0">
                                                    <div className="font-bold text-sm truncate flex items-center gap-1.5">
                                                        <Eye className="w-3.5 h-3.5 text-primary shrink-0" />
                                                        {name}
                                                    </div>
                                                    {info.description && (
                                                        <div className="text-xs text-muted-foreground mt-0.5 truncate">{info.description}</div>
                                                    )}
                                                </div>
                                                <div className="flex flex-wrap gap-1">
                                                    {Object.keys(info.columns || {}).slice(0, 6).map((col: string) => (
                                                        <span key={col} className="text-[10px] font-mono bg-muted px-1.5 py-0.5 rounded text-muted-foreground">
                                                            {col}
                                                        </span>
                                                    ))}
                                                    {Object.keys(info.columns || {}).length > 6 && (
                                                        <span className="text-[10px] text-muted-foreground px-1.5 py-0.5">
                                                            +{Object.keys(info.columns).length - 6} more
                                                        </span>
                                                    )}
                                                </div>
                                                <div>
                                                    <span className={cn(
                                                        "text-[10px] font-bold px-2.5 py-1 rounded-md uppercase tracking-wider",
                                                        source === 'db'
                                                            ? "bg-green-500/10 text-green-700 dark:text-green-400"
                                                            : "bg-primary/10 text-primary"
                                                    )}>
                                                        {source === 'db' ? 'DB' : 'Custom'}
                                                    </span>
                                                </div>
                                                <div className="flex justify-end">
                                                    {source === 'custom' && (
                                                        <button
                                                            onClick={() => handleDeleteCustomView(name)}
                                                            disabled={updateManual.isPending}
                                                            className="w-8 h-8 rounded-md flex items-center justify-center opacity-0 group-hover:opacity-100 hover:bg-red-500/10 hover:text-red-500 text-muted-foreground transition-all"
                                                            title="Remove custom view"
                                                        >
                                                            <Trash2 className="w-3.5 h-3.5" />
                                                        </button>
                                                    )}
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                </>
                            )}
                        </div>
                    </div>
                </div>
            )}

            {activeTab === 'relationships' && (
                <div className="grid grid-cols-1 xl:grid-cols-4 gap-8">
                    {/* Sidebar */}
                    <div className="xl:col-span-1 space-y-6">
                        <div className="bg-card border border-border rounded-md p-6 shadow-sm">
                            <h3 className="text-sm font-bold text-muted-foreground uppercase tracking-wider mb-4">Relationships</h3>
                            <div className="space-y-4">
                                <div className="flex justify-between items-end">
                                    <span className="text-sm text-muted-foreground">Auto-detected</span>
                                    <span className="text-2xl font-bold">{relationships.filter(r => r.source === 'introspected').length}</span>
                                </div>
                                <div className="flex justify-between items-end">
                                    <span className="text-sm text-muted-foreground">User-defined</span>
                                    <span className="text-2xl font-bold text-primary">{relationships.filter(r => r.source === 'user_defined').length}</span>
                                </div>
                                <div className="pt-4 border-t">
                                    <div className="flex items-center gap-2 text-xs text-muted-foreground">
                                        <Info className="w-3.5 h-3.5" />
                                        <span>These join paths are sent to the AI so it generates correct SQL without guessing.</span>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div className="bg-amber-500/5 border border-amber-500/15 rounded-md p-5">
                            <h3 className="text-sm font-bold text-amber-700 dark:text-amber-400 mb-2">Why this matters</h3>
                            <p className="text-xs text-amber-700/70 dark:text-amber-400/70 leading-relaxed">
                                Without FK definitions the AI guesses join columns and invents ones that don't exist (e.g., <code className="bg-amber-500/10 px-1 rounded">tenant_id</code>). Define relationships here to give the AI accurate join paths.
                            </p>
                        </div>
                    </div>

                    {/* Relationships table */}
                    <div className="xl:col-span-3">
                        <div className="bg-card border border-border rounded-md shadow-sm min-h-[400px] overflow-hidden">
                            <div className="p-4 sm:p-6 border-b bg-muted/30 flex items-center justify-between gap-2">
                                <h3 className="font-bold flex items-center gap-2">
                                    <Link2 className="w-5 h-5 text-primary" />
                                    Table Relationships
                                </h3>
                            </div>

                            {relLoading ? (
                                <div className="flex flex-col items-center justify-center py-24 gap-4">
                                    <Loader2 className="w-8 h-8 text-primary animate-spin" />
                                    <p className="text-muted-foreground animate-pulse text-sm">Loading relationships...</p>
                                </div>
                            ) : relationships.length === 0 ? (
                                <div className="flex flex-col items-center justify-center py-24 text-center px-10">
                                    <div className="w-16 h-16 bg-muted/50 rounded-md flex items-center justify-center mb-5">
                                        <Link2 className="w-8 h-8 text-muted-foreground opacity-20" />
                                    </div>
                                    <h4 className="text-lg font-bold">No Relationships Defined</h4>
                                    <p className="text-muted-foreground mt-2 max-w-sm text-sm">
                                        No foreign keys were found in the schema. Click <strong>Add Relationship</strong> to define how your tables connect.
                                    </p>
                                </div>
                            ) : (
                                <>
                                    {/* Header row */}
                                    <div className="grid grid-cols-[1fr_auto_1fr_120px_44px] gap-3 px-6 py-3 bg-muted/20 border-b text-[10px] font-bold text-muted-foreground uppercase tracking-wider">
                                        <span>From</span>
                                        <span></span>
                                        <span>To</span>
                                        <span>Source</span>
                                        <span></span>
                                    </div>
                                    <div className="divide-y divide-border">
                                        {relationships.map((rel, idx) => (
                                            <div key={idx} className="grid grid-cols-[1fr_auto_1fr_120px_44px] gap-3 px-6 py-4 items-center hover:bg-muted/20 transition-colors group">
                                                <div className="min-w-0">
                                                    <div className="font-bold text-sm truncate">{rel.from_table}</div>
                                                    <div className="text-xs text-muted-foreground font-mono truncate">.{rel.from_column}</div>
                                                </div>
                                                <ArrowRight className="w-4 h-4 text-muted-foreground shrink-0" />
                                                <div className="min-w-0">
                                                    <div className="font-bold text-sm truncate">{rel.to_table}</div>
                                                    <div className="text-xs text-muted-foreground font-mono truncate">.{rel.to_column}</div>
                                                </div>
                                                <div>
                                                    <span className={cn(
                                                        "text-[10px] font-bold px-2.5 py-1 rounded-md uppercase tracking-wider",
                                                        rel.source === 'introspected'
                                                            ? "bg-green-500/10 text-green-700 dark:text-green-400"
                                                            : "bg-primary/10 text-primary"
                                                    )}>
                                                        {rel.source === 'introspected' ? 'Auto' : 'Manual'}
                                                    </span>
                                                </div>
                                                <div className="flex justify-end">
                                                    {rel.source === 'user_defined' && (
                                                        <button
                                                            onClick={() => handleDeleteRelationship(rel.from_table, rel.from_column)}
                                                            disabled={deleteRelationship.isPending}
                                                            className="w-8 h-8 rounded-md flex items-center justify-center opacity-0 group-hover:opacity-100 hover:bg-red-500/10 hover:text-red-500 text-muted-foreground transition-all"
                                                            title="Remove user-defined relationship"
                                                        >
                                                            <Trash2 className="w-3.5 h-3.5" />
                                                        </button>
                                                    )}
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                </>
                            )}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
