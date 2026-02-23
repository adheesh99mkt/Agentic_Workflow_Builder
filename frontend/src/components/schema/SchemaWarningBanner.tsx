import { useSchema } from '../../hooks/useSchema';
import { AlertTriangle, ChevronsRight, X } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useAuthStore } from '../../lib/auth';
import { Button } from '../ui';
import { useState } from 'react';

export function SchemaWarningBanner() {
    const { user } = useAuthStore();
    const { data: schemaData, isLoading } = useSchema();
    const [isOpen, setIsOpen] = useState(true);

    // Only show if user has workspace and loading is done
    if (!user?.workspaceId || isLoading ) return null;

    // If schema is already populated, don't show the warning
    if (schemaData && schemaData.version > 0) return null;

    const isAdmin = !user?.roles?.some(role => ['workspace_user'].includes(role));


    return (
        isOpen && <div className="fixed right-3 bottom-3 sm:right-5 sm:bottom-5 z-[60] w-[calc(100vw-1.5rem)] max-w-sm rounded-2xl border border-warning/30 bg-warning/10 shadow-xl animate-in slide-in-from-bottom-3 duration-300">
            <div className="p-4 flex items-start gap-3 min-w-0">
                <div className="w-8 h-8 bg-warning/20 rounded-lg flex items-center justify-center shrink-0">
                    <AlertTriangle className="w-4 h-4 text-warning-foreground" />
                </div>
                <div className="min-w-0 flex-1">
                    <p className="text-sm font-bold text-warning-foreground">
                        Workspace Setup Incomplete
                    </p>
                    <p className="text-xs text-warning-foreground/80">
                        {isAdmin
                            ? "Your agents cannot function until you scan your database schema."
                            : "Contact your administrator to complete the workspace database setup."}
                    </p>
                    {isAdmin && (
                        <Link
                            to="/database"
                            className="mt-3 h-10 inline-flex items-center justify-center gap-2 bg-warning hover:bg-warning/80 text-warning-foreground text-xs font-bold px-4 rounded-xl transition-all shadow-lg shadow-warning/20 active:scale-95"
                        >
                            Start Database Introspection
                            <ChevronsRight className="w-3.5 h-3.5" />
                        </Link>
                    )}
                    <Button
                        onClick={() => {setIsOpen(false)}}
                        className="mt-3 h-10 inline-flex items-center justify-center gap-2 bg-destructive hover:bg-destructive/80 text-destructive-foreground text-xs font-bold px-4 rounded-xl transition-all shadow-lg shadow-destructive/20 active:scale-95"
                    >
                        <X className="w-3.5 h-3.5" />
                    </Button>
                </div>
            </div>
        </div>
    );
}
