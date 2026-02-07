import React from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { cn } from '../../lib/utils';
import { useUIStore } from '../../lib/store';

export function TopNav() {
    const location = useLocation();
    const navigate = useNavigate();
    const { activeTab, setActiveTab } = useUIStore();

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
        <div className="h-14 border-b border-border bg-background flex items-center px-6">
            <div className="flex gap-6 h-full">
                {tabs.map((tab) => {
                    const isActive = location.pathname === tab.path || (tab.path !== '/agents' && location.pathname.startsWith(tab.path));

                    return (
                        <button
                            key={tab.id}
                            onClick={() => handleTabClick(tab)}
                            className={cn(
                                "h-full relative px-1 flex items-center text-sm font-medium transition-colors border-b-2",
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
