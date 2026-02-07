import React from 'react';
import { NavLink } from 'react-router-dom';
import {
    LayoutDashboard,
    Bot,
    FileText,
    Play,
    Database,
    ChevronLeft,
    ChevronRight,
    Settings,
    MessageSquare,
    History
} from 'lucide-react';
import { useUIStore } from '../../lib/store';
import { cn } from '../../lib/utils';

export function Sidebar() {
    const { sidebarOpen, toggleSidebar } = useUIStore();

    const navItems = [
        { icon: LayoutDashboard, label: 'Dashboard', href: '/' },
        { icon: Bot, label: 'My Agents', href: '/agents' },
        { icon: FileText, label: 'Templates', href: '/templates' },
        { icon: Play, label: 'Executions', href: '/executions' },
        { icon: Database, label: 'Schema', href: '/schema' },
    ];

    const sessions = [
        { id: 1, label: 'Sales Report Agent', date: '2h ago' },
        { id: 2, label: 'Inventory Analysis', date: '5h ago' },
        { id: 3, label: 'New Custom Agent', date: '1d ago' },
    ];

    return (
        <aside
            className={cn(
                "h-screen bg-card border-r border-border transition-all duration-300 flex flex-col",
                sidebarOpen ? "w-64" : "w-16"
            )}
        >
            {/* Header */}
            <div className="h-14 flex items-center px-4 border-b border-border">
                {sidebarOpen ? (
                    <span className="font-bold text-lg truncate">AI Platform</span>
                ) : (
                    <span className="font-bold text-lg">AI</span>
                )}
            </div>

            {/* Main Nav */}
            <nav className="flex-1 py-4 flex flex-col gap-1 px-2">
                {navItems.map((item) => (
                    <NavLink
                        key={item.href}
                        to={item.href}
                        className={({ isActive }) => cn(
                            "flex items-center gap-3 px-3 py-2 rounded-md transition-colors text-sm font-medium",
                            isActive
                                ? "bg-primary text-primary-foreground"
                                : "text-muted-foreground hover:bg-muted hover:text-foreground",
                            !sidebarOpen && "justify-center px-0"
                        )}
                        title={!sidebarOpen ? item.label : undefined}
                    >
                        <item.icon className="w-5 h-5 flex-shrink-0" />
                        {sidebarOpen && <span>{item.label}</span>}
                    </NavLink>
                ))}

                <div className="my-4 border-t border-border" />

                {/* Sessions (Only visible when open) */}
                {sidebarOpen && (
                    <div className="px-2">
                        <h3 className="text-xs font-semibold text-muted-foreground mb-2 px-2">RECENT SESSIONS</h3>
                        <div className="flex flex-col gap-1">
                            {sessions.map((session) => (
                                <button
                                    key={session.id}
                                    className="flex items-center gap-3 px-3 py-2 rounded-md text-sm text-foreground hover:bg-muted text-left"
                                >
                                    <MessageSquare className="w-4 h-4 text-muted-foreground" />
                                    <div className="flex-1 truncate">
                                        <div className="truncate">{session.label}</div>
                                        <div className="text-[10px] text-muted-foreground">{session.date}</div>
                                    </div>
                                </button>
                            ))}
                        </div>
                    </div>
                )}
            </nav>

            {/* Footer / Toggle */}
            <div className="p-4 border-t border-border">
                <button
                    onClick={toggleSidebar}
                    className="flex items-center gap-2 text-muted-foreground hover:text-foreground transition-colors w-full"
                >
                    {sidebarOpen ? (
                        <>
                            <ChevronLeft className="w-5 h-5" />
                            <span className="text-sm">Collapse</span>
                        </>
                    ) : (
                        <ChevronRight className="w-5 h-5 mx-auto" />
                    )}
                </button>
            </div>
        </aside>
    );
}
