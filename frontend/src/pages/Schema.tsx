/* eslint-disable @typescript-eslint/no-explicit-any */
import { useState, useMemo } from 'react';
import { useSchema, useUpdateSchemaManual, useScanSchema } from '../hooks/useSchema';
import { CheckCircle, AlertTriangle, Database, RefreshCcw, Search, Table as TableIcon, Key, Info, Terminal, X, Check, Loader2, Settings2 } from 'lucide-react';
import { cn } from '../lib/utils';
import { SchemaMetadata, TableMetadata } from '../types/schema';
import { Button } from '../components/ui/button';
import { Textarea } from '../components/ui/textarea';
import { H1, H4, P, Small } from '../components/ui/typography';

export function Schema() {
    const { data: schemaData, isLoading, error } = useSchema();
    const scanSchema = useScanSchema();
    const updateManual = useUpdateSchemaManual();
    const [scanError, setScanError] = useState<string | null>(null);
    const [isJsonModalOpen, setIsJsonModalOpen] = useState(false);
    const [jsonInput, setJsonInput] = useState('');
    const [scannedMetadata, setScannedMetadata] = useState<SchemaMetadata | null>(null);
    const [selectedTables, setSelectedTables] = useState<Set<string>>(new Set());
    const [isEditingExisting, setIsEditingExisting] = useState(false);
    const [tableSearch, setTableSearch] = useState('');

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
        setSelectedTables(new Set(Object.keys(schemaData.schema_metadata.tables)));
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

        const filteredTables = Object.fromEntries(
            Object.entries(scannedMetadata.tables).filter(([name]) => selectedTables.has(name))
        ) as unknown as Record<string, TableMetadata>;

        try {
            await updateManual.mutateAsync({ tables: filteredTables });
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

    return (
        <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto">
            {/* Header section with Actions */}
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6 mb-10">
                <div className="space-y-1">
                    <h1 className="text-3xl sm:text-4xl font-bold tracking-tight">Data Schema</h1>
                    <p className="text-muted-foreground text-base sm:text-lg">Automated database mapping for AI context optimization.</p>
                </div>

                <div className="flex w-full md:w-auto flex-col sm:flex-row items-stretch sm:items-center gap-3">
                    <button
                        onClick={handleEditExisting}
                        disabled={tables.length === 0}
                        className="bg-secondary text-secondary-foreground px-6 h-11 rounded-2xl font-bold hover:bg-muted transition-all inline-flex items-center justify-center gap-2 disabled:opacity-50"
                    >
                        <Settings2 className="w-5 h-5" />
                        Manage Tables
                    </button>
                    <button
                        onClick={handleIntrospect}
                        disabled={scanSchema.isPending}
                        className="bg-primary text-primary-foreground px-6 h-11 rounded-2xl font-bold shadow-lg shadow-primary/20 hover:opacity-90 transition-all inline-flex items-center justify-center gap-2 disabled:opacity-50"
                    >
                        {scanSchema.isPending ? (
                            <RefreshCcw className="w-5 h-5 animate-spin" />
                        ) : (
                            <Search className="w-5 h-5" />
                        )}
                        {tables.length > 0 ? 'Update & Sync' : 'Scan Database Now'}
                    </button>
                </div>
            </div>

            {/* Manual JSON Modal */}
            {isJsonModalOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-background/80 backdrop-blur-sm">
                    <div className="bg-card border border-border w-full max-w-2xl rounded-3xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
                        <div className="p-4 sm:p-6 border-b flex justify-between items-center gap-3">
                            <div>
                                <H1>Manual Schema Import</H1>
                                <P className="text-muted-foreground">Paste your database metadata JSON below.</P>
                            </div>
                            <Button 
                                variant="ghost" 
                                size="icon" 
                                onClick={() => setIsJsonModalOpen(false)}
                                className="h-11 w-11"
                            >
                                <X className="w-5 h-5" />
                            </Button>
                        </div>

                        <div className="custom-scroll p-4 sm:p-6 overflow-y-auto space-y-4">
                            <div className="bg-blue-500/5 border border-blue-500/10 p-4 rounded-xl space-y-2">
                                <H4 className="text-xs font-bold text-blue-600 dark:text-blue-400 uppercase flex items-center gap-2">
                                    <Terminal className="w-3.5 h-3.5" /> pgAdmin Script
                                </H4>
                                <Small className="text-blue-600/70 dark:text-blue-400/70">
                                    If you can't connect, run the SQL script I gave you in pgAdmin to generate this JSON.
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
                            <Button
                                variant="outline"
                                onClick={() => setIsJsonModalOpen(false)}
                            >
                                Cancel
                            </Button>
                            <Button
                                onClick={handleManualSubmit}
                                disabled={!jsonInput.trim() || updateManual.isPending}
                                className="gap-2"
                            >
                                {updateManual.isPending ? <RefreshCcw className="w-4 h-4 animate-spin" /> : <CheckCircle className="w-4 h-4" />}
                                Save Metadata
                            </Button>
                        </div>
                    </div>
                </div>
            )}

            {/* Scan Results Selection Modal */}
            {scannedMetadata && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-background/80 backdrop-blur-sm">
                    <div className="bg-card border border-border w-full max-w-4xl rounded-3xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
                        <div className="p-4 sm:p-6 border-b flex justify-between items-center gap-3 bg-muted/20">
                            <div>
                                <h1 className="text-xl font-bold">
                                    {isEditingExisting ? 'Manage Tables' : 'Tables Discovered'}
                                </h1>
                                <p className="text-sm text-muted-foreground">
                                    {isEditingExisting
                                        ? "Toggle visibility of tables currently in your metadata."
                                        : "Select the tables you want the AI to be able to query."}
                                </p>
                            </div>
                            <button onClick={() => { setScannedMetadata(null); setTableSearch(''); }} className="h-11 w-11 inline-flex items-center justify-center hover:bg-muted rounded-full">
                                <X className="w-5 h-5" />
                            </button>
                        </div>

                        <div className="p-4 border-b bg-muted/5">
                            <div className="relative">
                                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                                <input
                                    type="text"
                                    placeholder="Search tables..."
                                    className="w-full pl-10 pr-4 h-11 bg-background border border-border rounded-xl text-sm focus:ring-2 focus:ring-primary/20 outline-none"
                                    value={tableSearch}
                                    onChange={(e) => setTableSearch(e.target.value)}
                                    autoFocus
                                />
                            </div>
                        </div>

                        <div className="custom-scroll p-4 sm:p-6 overflow-y-auto flex-1">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {Object.entries(scannedMetadata.tables)
                                    .filter(([name]) => name.toLowerCase().includes(tableSearch.toLowerCase()))
                                    .map(([name, data]) => {
                                        const isSelected = selectedTables.has(name);
                                        return (
                                            <div
                                                key={name}
                                                onClick={() => toggleTableSelection(name)}
                                                className={cn(
                                                    "p-4 border rounded-2xl cursor-pointer transition-all flex gap-4 group",
                                                    isSelected ? "bg-primary/5 border-primary shadow-sm" : "bg-muted/30 border-border border-dashed opacity-60 hover:opacity-100"
                                                )}
                                            >
                                                <div className={cn(
                                                    "w-6 h-6 rounded-lg flex items-center justify-center shrink-0 border transition-all",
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
                            <div className="text-sm font-bold flex-1 order-1 sm:order-none">
                                {selectedTables.size} tables selected for mapping
                            </div>
                            <Button
                                variant="outline"
                                onClick={() => setScannedMetadata(null)}
                                className="h-11 px-4 text-sm font-medium hover:text-foreground transition-colors"
                            >
                                Cancel
                            </Button>
                            <Button
                                onClick={handleConfirmScan}
                                disabled={selectedTables.size === 0 || updateManual.isPending}
                                className="px-8 h-11 rounded-xl font-bold shadow-lg shadow-primary/20 hover:opacity-90 transition-all inline-flex items-center justify-center gap-2 disabled:opacity-50"
                            >
                                {updateManual.isPending ? <RefreshCcw className="w-4 h-4 animate-spin" /> : <CheckCircle className="w-4 h-4" />}
                                Confirm & Save Metadata
                            </Button>
                        </div>
                    </div>
                </div>
            )}

            {/* Error States */}
            {(error || scanError) && (
                <div className="mb-8 p-4 bg-red-500/10 border border-red-500/20 rounded-2xl flex items-center gap-3 text-red-600 dark:text-red-400">
                    <AlertTriangle className="w-5 h-5 shrink-0" />
                    <p className="text-sm font-medium">{scanError || "Failed to load schema information."}</p>
                </div>
            )}

            <div className="grid grid-cols-1 xl:grid-cols-4 gap-8">
                {/* Stats / Info Sidebar */}
                <div className="xl:col-span-1 space-y-6">
                    <div className="bg-card border border-border rounded-3xl p-6 shadow-sm">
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

                    <div className="bg-blue-500/5 border border-blue-500/10 rounded-3xl p-6">
                        <h3 className="text-sm font-bold text-blue-600 dark:text-blue-400 mb-2">Automated Extraction</h3>
                        <p className="text-xs text-blue-600/70 dark:text-blue-400/70 leading-relaxed">
                            We pull constraints, indexes, and descriptions directly from your database's information_schema.
                            Manual CSV uploads are deprecated for security and accuracy.
                        </p>
                    </div>
                </div>

                {/* Tables Grid */}
                <div className="xl:col-span-3">
                    <div className="bg-card border border-border rounded-3xl shadow-sm min-h-[600px] overflow-hidden">
                        <div className="p-4 sm:p-6 border-b bg-muted/30 flex flex-wrap justify-between items-center gap-2">
                            <h3 className="font-bold flex items-center gap-2">
                                <Database className="w-5 h-5 text-primary" />
                                Detected Tables
                            </h3>
                            {schemaData && (
                                <span className="text-[10px] font-bold bg-green-500/10 text-green-600 px-3 py-1 rounded-full inline-flex items-center gap-1.5 uppercase tracking-tighter">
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
                                <div className="w-20 h-20 bg-muted/50 rounded-full flex items-center justify-center mb-6">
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
                                            <div className="flex items-center gap-2">
                                                {/* Action buttons could go here */}
                                            </div>
                                        </div>

                                        {/* Columns Preview */}
                                        <div className="mt-4 flex flex-wrap gap-2">
                                            {table.columns && Object.entries(table.columns).slice(0, 10).map(([colName, colData], cIdx: number) => (
                                                <div key={cIdx} className={cn(
                                                    "flex items-center gap-1.5 text-[10px] bg-background border border-border px-2.5 py-1 rounded-lg",
                                                    colData.primary_key && "border-amber-500/30 bg-amber-500/5"
                                                )}>
                                                    {colData.primary_key && <Key className="w-2.5 h-2.5 text-amber-500" />}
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
        </div>
    );
}

