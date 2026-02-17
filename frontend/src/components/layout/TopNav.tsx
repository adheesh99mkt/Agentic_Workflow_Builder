import { useLocation, useNavigate } from 'react-router-dom';
import { cn } from '../../lib/utils';
import { useUIStore } from '../../lib/store';

export function TopNav() {
    const location = useLocation();
    const navigate = useNavigate();
    const { setActiveTab } = useUIStore();

    const tabs = [
        { id: 'my-agents', label: 'My Agents', path: '/agents' },
        { id: 'create-agent', label: 'Create Agent', path: '/agents/create' },
        { id: 'templates', label: 'Templates', path: '/templates' },
    ];

    // Sync tab with route if needed, or handle clicks
    const handleTabClick = (tab: typeof tabs[0]) => {
        setActiveTab(tab.id);
        navigate(tab.path);
    };

    return (
        <div className="custom-scroll h-14 border-b border-border bg-background flex items-center overflow-x-auto overflow-y-hidden pl-16 pr-3 sm:px-4 md:px-6">
            <div className="flex min-w-max gap-4 sm:gap-6 h-full">
                {tabs.map((tab) => {
                    const isActive = location.pathname === tab.path || (tab.path !== '/agents' && location.pathname.startsWith(tab.path));

                    return (
                        <button
                            key={tab.id}
                            onClick={() => handleTabClick(tab)}
                            className={cn(
                                "h-full min-h-11 relative px-2 sm:px-1 flex items-center whitespace-nowrap text-sm font-medium transition-colors border-b-2 touch-manipulation",
                                isActive
                                    ? "text-foreground border-primary"
                                    : "text-muted-foreground border-transparent hover:text-foreground hover:border-muted-foreground/20"
                            )}
                        >
                            {tab.label}
                        </button>
                    );
                })}
            </div>
        </div>
    );
}
