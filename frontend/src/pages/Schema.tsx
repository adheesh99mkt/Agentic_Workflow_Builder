import React, { useRef, useState } from 'react';
import { useSchema, useUploadSchema } from '../hooks/useSchema';
import { Upload, FileText, CheckCircle, AlertTriangle, Download, Database } from 'lucide-react';
import { schemaService } from '../services/schemaService';

export function Schema() {
    const { data: schemaData, isLoading, error } = useSchema();
    const uploadSchema = useUploadSchema();
    const fileInputRef = useRef<HTMLInputElement>(null);
    const [selectedFile, setSelectedFile] = useState<File | null>(null);

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            setSelectedFile(e.target.files[0]);
        }
    };

    const handleUpload = async () => {
        if (!selectedFile) return;
        try {
            await uploadSchema.mutateAsync(selectedFile);
            setSelectedFile(null);
            if (fileInputRef.current) fileInputRef.current.value = '';
        } catch (e: any) {
            alert("Upload failed: " + (e.response?.data?.detail || e.message));
        }
    };

    return (
        <div className="p-8">
            <div className="flex justify-between items-center mb-8">
                <div>
                    <h1 className="text-3xl font-bold">Data Schema</h1>
                    <p className="text-muted-foreground mt-2">Manage your database schema metadata for the AI agents.</p>
                </div>
                <button
                    onClick={() => schemaService.downloadTemplate()}
                    className="text-primary hover:underline text-sm flex items-center gap-2"
                >
                    <Download className="w-4 h-4" /> Download Template CSV
                </button>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Upload Card */}
                <div className="lg:col-span-1">
                    <div className="bg-card border border-border rounded-lg p-6 shadow-sm">
                        <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
                            <Upload className="w-5 h-5 text-primary" /> Upload Schema
                        </h3>
                        <div className="border-2 border-dashed border-border rounded-lg p-8 text-center bg-secondary/20">
                            <input
                                type="file"
                                accept=".csv"
                                className="hidden"
                                ref={fileInputRef}
                                onChange={handleFileChange}
                            />
                            <div className="flex flex-col items-center gap-2 cursor-pointer" onClick={() => fileInputRef.current?.click()}>
                                <FileText className="w-10 h-10 text-muted-foreground mb-2" />
                                {selectedFile ? (
                                    <span className="font-medium text-foreground">{selectedFile.name}</span>
                                ) : (
                                    <span className="text-sm text-muted-foreground">Click to select CSV file</span>
                                )}
                            </div>
                        </div>

                        <div className="mt-4">
                            <button
                                onClick={handleUpload}
                                disabled={!selectedFile || uploadSchema.isPending}
                                className="w-full bg-primary text-primary-foreground py-2 rounded-md hover:opacity-90 disabled:opacity-50 flex justify-center items-center gap-2"
                            >
                                {uploadSchema.isPending ? 'Uploading...' : 'Upload Schema'}
                            </button>
                        </div>
                    </div>
                </div>

                {/* Valid Tables Card */}
                <div className="lg:col-span-2">
                    <div className="bg-card border border-border rounded-lg p-6 shadow-sm min-h-[400px]">
                        <h3 className="font-semibold text-lg mb-4 flex items-center gap-2">
                            <Database className="w-5 h-5 text-primary" /> Current Schema
                        </h3>

                        {isLoading && <div className="text-center py-10">Loading schema...</div>}

                        {error && (
                            <div className="text-center py-10 text-muted-foreground bg-secondary/30 rounded-lg">
                                <AlertTriangle className="w-10 h-10 mx-auto mb-2 opacity-50" />
                                <p>No schema uploaded yet or failed to fetch.</p>
                                <p className="text-xs mt-2">Upload a CSV to get started.</p>
                            </div>
                        )}

                        {schemaData && schemaData.schema_metadata && (
                            <div className="space-y-4">
                                <div className="flex items-center gap-2 text-sm text-green-600 dark:text-green-400 mb-4 bg-green-50 dark:bg-green-900/20 p-2 rounded">
                                    <CheckCircle className="w-4 h-4" />
                                    <span>Version {schemaData.version} Active</span>
                                </div>

                                <div className="border rounded-md divide-y divide-border">
                                    {schemaData.schema_metadata.tables?.map((table: any, idx: number) => (
                                        <div key={idx} className="p-4 hover:bg-muted/30">
                                            <div className="font-medium flex justify-between">
                                                <span>{table.name}</span>
                                                <span className="text-xs text-muted-foreground bg-secondary px-2 py-1 rounded">{table.columns?.length || 0} columns</span>
                                            </div>
                                            <p className="text-sm text-muted-foreground mt-1">{table.description}</p>
                                            <div className="mt-2 flex flex-wrap gap-1">
                                                {table.columns?.slice(0, 5).map((col: any, cIdx: number) => (
                                                    <span key={cIdx} className="text-[10px] bg-secondary border border-border px-1 rounded text-muted-foreground">
                                                        {col.name}
                                                    </span>
                                                ))}
                                                {(table.columns?.length || 0) > 5 && (
                                                    <span className="text-[10px] text-muted-foreground pl-1">+{table.columns.length - 5} more</span>
                                                )}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
