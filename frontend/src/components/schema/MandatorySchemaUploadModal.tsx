/* eslint-disable @typescript-eslint/no-explicit-any */
import { useState } from 'react';
import { useSchema, useScanSchema, useUpdateSchemaManual } from '../../hooks/useSchema';
import { Database, AlertTriangle, Loader2, ChevronsRight, Server, ShieldCheck, Check, Key, CheckCircle, X, Search } from 'lucide-react';
import { useAuthStore } from '../../lib/auth';
import { cn } from '../../lib/utils';

import { SchemaMetadata, TableMetadata } from '../../types/schema';

export function MandatorySchemaUploadModal() {
    const { user } = useAuthStore();
    const hasWorkspace = !!user?.workspaceId;

    const { data: schemaData, isLoading } = useSchema();
    const scanSchema = useScanSchema();
    const updateManual = useUpdateSchemaManual();

    const [scanError, setScanError] = useState<string | null>(null);
    const [scannedMetadata, setScannedMetadata] = useState<SchemaMetadata | null>(null);
    const [selectedTables, setSelectedTables] = useState<Set<string>>(new Set());
    const [tableSearch, setTableSearch] = useState('');

    // Visibility Logic
    if (!hasWorkspace) return null;
    if (isLoading) return null;
    if (schemaData && schemaData.version > 0) return null;

    const handleScan = async () => {
        setScanError(null);
        try {
            const data = await scanSchema.mutateAsync();
            setScannedMetadata(data);
            setSelectedTables(new Set(Object.keys(data.tables || {})));
        } catch (e: any) {
            const msg = e.response?.data?.detail || e.message;
            setScanError(msg);
        }
    };

    const toggleTableSelection = (tableName: string) => {
        const next = new Set(selectedTables);
        if (next.has(tableName)) next.delete(tableName);
        else next.add(tableName);
        setSelectedTables(next);
    };

    const handleConfirm = async () => {
        if (!scannedMetadata) return;

        const tables = scannedMetadata.tables || {};
        const filteredTables = Object.fromEntries(
            Object.entries(tables).filter(([name]) => selectedTables.has(name))
        ) as unknown as Record<string, TableMetadata>;

        try {
            // Use existing views from schemaData if available, otherwise use empty object
            const schemaWithViews: SchemaMetadata = {
                tables: filteredTables,
                views: schemaData?.schema_metadata?.views || {}
            };
            await updateManual.mutateAsync(schemaWithViews);
        } catch (e: any) {
            setScanError(e.response?.data?.detail || e.message);
        }
    };

    // View 2: Table Selection
    if (scannedMetadata) {
        return (
            <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-md p-4">
                <div className="bg-card w-full max-w-4xl border border-border rounded-md shadow-2xl overflow-hidden relative flex flex-col max-h-[90vh] animate-in fade-in zoom-in duration-300">
                    <div className="p-4 sm:p-6 border-b flex justify-between items-center bg-muted/20">
                        <button
                            onClick={() => { setScannedMetadata(null); setScanError(null); setTableSearch(''); }}
                            className="h-11 w-11 inline-flex items-center justify-center hover:bg-muted rounded-md"
                        >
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
                        {scanError && (
                            <div className="mb-6 p-4 bg-error/10 border border-error/20 rounded-md flex items-center gap-3 text-error-foreground">
                                <AlertTriangle className="w-5 h-5 shrink-0" />
                                <p className="text-sm font-medium">{scanError}</p>
                            </div>
                        )}

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {Object.entries(scannedMetadata.tables || {})
                                .filter(([name]) => name.toLowerCase().includes(tableSearch.toLowerCase()))
                                .map(([name, tableData]) => {
                                    const data = tableData as TableMetadata;
                                    const isSelected = selectedTables.has(name);
                                    return (
                                        <div
                                            key={name}
                                            onClick={() => toggleTableSelection(name)}
                                            className={cn(
                                                "p-4 border rounded-md cursor-pointer transition-all flex gap-4 group",
                                                isSelected ? "bg-primary/5 border-primary shadow-sm" : "bg-muted/30 border-border border-dashed opacity-60 hover:opacity-100"
                                            )}
                                        >
                                            <div className={cn(
                                                "w-6 h-6 rounded-md flex items-center justify-center shrink-0 border transition-all",
                                                isSelected ? "bg-primary border-primary text-white" : "bg-card border-border group-hover:border-primary/50"
                                            )}>
                                                {isSelected && <Check className="w-4 h-4" />}
                                            </div>
                                            <div className="flex-1 overflow-hidden">
                                                <div className="font-bold truncate">{name}</div>
                                                <div className="text-[10px] text-muted-foreground flex gap-2">
                                                    <span>{Object.keys(data.columns || {}).length} columns</span>
                                                    {Object.values(data.columns || {}).some(c => c.primary_key) && (
                                                        <span className="text-warning-foreground flex items-center gap-0.5"><Key className="w-2.5 h-2.5" /> PK</span>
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
                            {selectedTables.size} / {Object.keys(scannedMetadata.tables || {}).length} tables selected
                        </div>
                        <button
                            onClick={() => { setScannedMetadata(null); setScanError(null); setTableSearch(''); }}
                            className="h-11 px-4 text-sm font-medium hover:text-foreground transition-colors"
                        >
                            Back to Scan
                        </button>
                        <button
                            onClick={handleConfirm}
                            disabled={selectedTables.size === 0 || updateManual.isPending}
                            className="bg-primary text-primary-foreground px-8 h-11 rounded-md font-bold shadow-lg shadow-primary/20 hover:opacity-90 transition-all inline-flex items-center justify-center gap-2 disabled:opacity-50"
                        >
                            {updateManual.isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <CheckCircle className="w-4 h-4" />}
                            Confirm & Save
                        </button>
                    </div>
                </div>
            </div>
        )
    }

    // View 1: Introspect Start
    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-md p-4">
            <div className="bg-card w-full max-w-lg border border-border rounded-md shadow-2xl overflow-hidden relative animate-in fade-in zoom-in duration-500">

                {/* Decorative background element */}
                <div className="absolute top-0 left-0 w-full h-32 bg-gradient-to-br from-primary/20 to-transparent pointer-events-none" />

                <div className="p-8 relative">
                    {/* Header */}
                    <div className="text-center mb-10">
                        <div className="w-16 h-16 bg-primary/10 rounded-md flex items-center justify-center mx-auto mb-6 rotate-3">
                            <Database className="w-8 h-8 text-primary" />
                        </div>
                        <h2 className="text-3xl font-bold tracking-tight">Finalize Workspace</h2>
                        <p className="text-muted-foreground mt-3 text-lg leading-relaxed">
                            We need to scan your database to map your tables and relationships.
                        </p>
                    </div>

                    {/* Status/Error */}
                    {scanError && (
                        <div className="mb-8 p-5 bg-error/10 border border-error/20 rounded-md flex items-start gap-4 animate-in slide-in-from-top-4 duration-300">
                            <AlertTriangle className="w-6 h-6 text-error shrink-0 mt-0.5" />
                            <div className="space-y-1">
                                <p className="text-sm font-bold text-error-foreground">Introspection Failed</p>
                                <p className="text-xs text-error-foreground/90 leading-relaxed">
                                    {scanError}
                                </p>
                            </div>
                        </div>
                    )}

                    {/* Features List */}
                    <div className="grid grid-cols-1 gap-4 mb-10">
                        <div className="flex items-center gap-4 p-4 bg-muted/40 rounded-md border border-border/50">
                            <div className="p-2 bg-background rounded-md shadow-sm">
                                <Server className="w-5 h-5 text-primary" />
                            </div>
                            <div>
                                <p className="text-sm font-bold">Auto-Discovery</p>
                                <p className="text-[11px] text-muted-foreground">Automatically pulls tables and column types</p>
                            </div>
                        </div>
                        <div className="flex items-center gap-4 p-4 bg-muted/40 rounded-md border border-border/50">
                            <div className="p-2 bg-background rounded-md shadow-sm">
                                <ShieldCheck className="w-5 h-5 text-success" />
                            </div>
                            <div>
                                <p className="text-sm font-bold">Relationship Mapping</p>
                                <p className="text-[11px] text-muted-foreground">Detects Primary and Foreign Key constraints</p>
                            </div>
                        </div>
                    </div>

                    {/* Main Action */}
                    <div className="space-y-4">
                        <button
                            onClick={handleScan}
                            disabled={scanSchema.isPending}
                            className="group w-full bg-primary text-primary-foreground h-16 rounded-md hover:opacity-90 disabled:opacity-50 disabled:cursor-not-allowed flex justify-center items-center gap-3 font-bold text-lg shadow-xl shadow-primary/20 transition-all active:scale-[0.98]"
                        >
                            {scanSchema.isPending ? (
                                <>
                                    <Loader2 className="w-6 h-6 animate-spin" /> Scanning DB...
                                </>
                            ) : (
                                <>
                                    Connect & Scan Schema
                                    <ChevronsRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
                                </>
                            )}
                        </button>

                        <div className="pt-4 text-center">
                            <button
                                onClick={() => useAuthStore.getState().logout()}
                                className="text-sm text-muted-foreground hover:text-error transition-colors font-medium border-b border-transparent hover:border-error/50 pb-0.5"
                            >
                                Logout / Switch Account
                            </button>
                        </div>
                    </div>

                    <p className="text-[10px] text-center text-muted-foreground mt-8 px-8 leading-tight">
                        Note: This uses the database credentials configured in your Organization Settings.
                    </p>
                </div>
            </div>
        </div>
    );
}
