import { useSchema } from '../../hooks/useSchema';
import { AlertTriangle, ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useAuthStore } from '../../lib/auth';

export function SchemaWarningBanner() {
    const { user } = useAuthStore();
    const { data: schemaData, isLoading } = useSchema();

    // Only show if user has workspace and loading is done
    if (!user?.workspaceId || isLoading) return null;

    // If schema is already populated, don't show the warning
    if (schemaData && schemaData.version > 0) return null;

    const isAdmin = !user?.roles?.some(role => ['tenant_user'].includes(role));
    console.log('SchemaWarningBanner - User Roles:', user);
    console.log('SchemaWarningBanner - Is Admin:', isAdmin);


    return (
        <div className="bg-amber-500/10 border-b border-amber-500/20 px-6 py-3 flex items-center justify-between animate-in slide-in-from-top duration-500 relative z-40">
            <div className="flex items-center gap-3">
                <div className="w-8 h-8 bg-amber-500/20 rounded-lg flex items-center justify-center">
                    <AlertTriangle className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                </div>
                <div>
                    <p className="text-sm font-bold text-amber-800 dark:text-amber-200">
                        Workspace Setup Incomplete
                    </p>
                    <p className="text-xs text-amber-700/80 dark:text-amber-400/80">
                        {isAdmin
                            ? "Your agents cannot function until you scan your database schema."
                            : "Contact your administrator to complete the workspace database setup."}
                    </p>
                </div>
            </div>

            {isAdmin && (
                <Link
                    to="/database"
                    className="flex items-center gap-2 bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold px-4 py-2 rounded-xl transition-all shadow-lg shadow-amber-600/20 active:scale-95"
                >
                    Start Database Introspection
                    <ArrowRight className="w-3.5 h-3.5" />
                </Link>
            )}
        </div>
    );
}
