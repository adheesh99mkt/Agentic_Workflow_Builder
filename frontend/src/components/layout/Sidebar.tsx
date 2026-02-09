import { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../../lib/auth';
import { useUIStore } from '../../lib/store';
import { cn } from '../../lib/utils';
import { Button } from '../ui/button';
import {
    LayoutDashboard,
    Bot,
    Database,
    Library,
    Users,
    Building2,
    Shield,
    LogOut,
    ChevronLeft,
    ChevronRight,
    Plus,
    Key,
    Server
} from 'lucide-react';

export function Sidebar() {
    const { sidebarOpen, toggleSidebar } = useUIStore();
    const { user, logout } = useAuthStore();
    const navigate = useNavigate();

    // Role Helpers
    const roles = user?.roles || [];
    const isPlatformAdmin = roles.includes('platform_admin'); // Super Admin
    const isTenantAdmin = roles.includes('tenant_admin');     // Admin
    const isAnyAdmin = isPlatformAdmin || isTenantAdmin;

    // Navigation Configuration
    // 1. Common
    const commonItems = [
        { icon: LayoutDashboard, label: 'Dashboard', href: '/' },
    ];

    // 2. Studio (Building Agents)
    const studioItems = [
        { icon: Bot, label: 'Agents', href: '/agents' },
        { icon: Library, label: 'Blueprints', href: '/library' },
    ];

    // 3. Developer (Integration & Data) - B2B Focus
    const developerItems = [
        { icon: Server, label: 'Database Details', href: '/database' },
        { icon: Database, label: 'Data Schema', href: '/schema' },
        { icon: Key, label: 'API Keys', href: '/api-keys' },
    ];

    // 4. Administration
    const adminItems = [];

    if (isPlatformAdmin) {
        adminItems.push({ icon: Building2, label: 'Tenants', href: '/tenants' });
    }

    if (isPlatformAdmin || isTenantAdmin) {
        adminItems.push({ icon: Users, label: 'Users', href: '/users' });
        adminItems.push({ icon: Shield, label: 'Roles & Perms', href: '/roles' });
    }

    // Mock sessions for now
    const [sessions] = useState([
        { id: 1, label: 'Sales Report Agent', date: '2h ago', status: 'completed' },
        { id: 2, label: 'Inventory Analysis', date: '5h ago', status: 'running' },
    ]);

    const handleNewChat = () => {
        console.log("Starting new session...");
        navigate('/chat/new');
    };

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <aside
            className={cn(
                "h-screen bg-card border-r border-border transition-all duration-300 flex flex-col shadow-sm",
                sidebarOpen ? "w-72" : "w-16"
            )}
        >
            {/* Header / Brand */}
            <div className="h-14 flex items-center px-4 border-b border-border/50">
                {sidebarOpen ? (
                    <div className="flex items-center justify-between gap-8 px-2">
                        <div className="flex items-center gap-2">
                            <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
                                <Bot className="w-5 h-5 text-primary-foreground" />
                            </div>
                            <span className="font-bold text-lg tracking-tight">
                                AI Agent Builder
                            </span>
                        </div>

                        <button
                            onClick={toggleSidebar}
                            className="ml-auto w-8 h-8 flex items-center justify-center rounded-md
                 text-muted-foreground hover:text-foreground hover:bg-muted transition"
                        >
                            <ChevronLeft className="w-4 h-4" />
                        </button>
                    </div>
                ) : (
                    <button
                        onClick={toggleSidebar}
                        className="group w-8 h-8 bg-primary rounded-lg
               flex items-center justify-center
               transition-colors"
                    >
                        {/* Bot icon (default) */}
                        <Bot
                            className="w-5 h-5 text-primary-foreground
                 group-hover:hidden"
                        />

                        {/* Expand icon (on hover) */}
                        <ChevronRight
                            className="w-5 h-5 text-primary-foreground
                 hidden group-hover:block"
                        />
                    </button>
                )}

            </div>

            {/* Main Action: New session */}
            <div className="p-3">
                <Button
                    onClick={handleNewChat}
                    className={cn(
                        "w-full flex items-center gap-2 justify-center transition-all",
                        !sidebarOpen && "px-0 w-10 h-10 mx-auto rounded-full"
                    )}
                    variant="default"
                >
                    <Plus className="w-4 h-4" />
                    {sidebarOpen && <span>New Session</span>}
                </Button>
            </div>

            {/* Scrollable Content */}
            <div className="flex-1 overflow-y-auto py-2 space-y-6">

                {/* Main Menu */}
                <div className="px-2">
                    <nav className="flex flex-col gap-1">
                        {commonItems.map((item) => (
                            <NavLink
                                key={item.href}
                                to={item.href}
                                className={({ isActive }) => cn(
                                    "flex items-center gap-3 px-3 py-2 rounded-md transition-all text-sm font-medium",
                                    isActive
                                        ? "bg-primary/10 text-primary hover:bg-primary/15"
                                        : "text-muted-foreground hover:bg-muted hover:text-foreground",
                                    !sidebarOpen && "justify-center px-0 w-10 h-10 mx-auto"
                                )}
                                title={!sidebarOpen ? item.label : undefined}
                            >
                                <item.icon className="w-5 h-5 flex-shrink-0" />
                                {sidebarOpen && <span>{item.label}</span>}
                            </NavLink>
                        ))}
                    </nav>
                </div>

                {/* Studio Section */}
                <div className="px-2">
                    {sidebarOpen && (
                        <h3 className="text-xs font-semibold text-muted-foreground mb-2 px-2 uppercase tracking-wider">
                            Studio
                        </h3>
                    )}
                    <nav className="flex flex-col gap-1">
                        {studioItems.map((item) => (
                            <NavLink
                                key={item.href}
                                to={item.href}
                                className={({ isActive }) => cn(
                                    "flex items-center gap-3 px-3 py-2 rounded-md transition-all text-sm font-medium",
                                    isActive
                                        ? "bg-primary/10 text-primary hover:bg-primary/15"
                                        : "text-muted-foreground hover:bg-muted hover:text-foreground",
                                    !sidebarOpen && "justify-center px-0 w-10 h-10 mx-auto"
                                )}
                                title={!sidebarOpen ? item.label : undefined}
                            >
                                <item.icon className="w-5 h-5 flex-shrink-0" />
                                {sidebarOpen && <span>{item.label}</span>}
                            </NavLink>
                        ))}
                    </nav>
                </div>

                {/* Developer Section */}
                {isAnyAdmin && (
                    <div className="px-2">
                        {sidebarOpen && (
                            <h3 className="text-xs font-semibold text-muted-foreground mb-2 px-2 uppercase tracking-wider">
                                Developer
                            </h3>
                        )}
                        <nav className="flex flex-col gap-1">
                            {developerItems.map((item) => (
                                <NavLink
                                    key={item.href}
                                    to={item.href}
                                    className={({ isActive }) => cn(
                                        "flex items-center gap-3 px-3 py-2 rounded-md transition-all text-sm font-medium",
                                        isActive
                                            ? "bg-primary/10 text-primary hover:bg-primary/15"
                                            : "text-muted-foreground hover:bg-muted hover:text-foreground",
                                        !sidebarOpen && "justify-center px-0 w-10 h-10 mx-auto"
                                    )}
                                    title={!sidebarOpen ? item.label : undefined}
                                >
                                    <item.icon className="w-5 h-5 flex-shrink-0" />
                                    {sidebarOpen && <span>{item.label}</span>}
                                </NavLink>
                            ))}
                        </nav>
                    </div>
                )}

                {/* Admin Section */}
                {adminItems.length > 0 && (
                    <div className="px-2">
                        {sidebarOpen && (
                            <h3 className="text-xs font-semibold text-muted-foreground mb-2 px-2 uppercase tracking-wider">
                                Administration
                            </h3>
                        )}
                        <nav className="flex flex-col gap-1">
                            {adminItems.map((item) => (
                                <NavLink
                                    key={item.href}
                                    to={item.href}
                                    className={({ isActive }) => cn(
                                        "flex items-center gap-3 px-3 py-2 rounded-md transition-all text-sm font-medium",
                                        isActive
                                            ? "bg-primary/10 text-primary hover:bg-primary/15"
                                            : "text-muted-foreground hover:bg-muted hover:text-foreground",
                                        !sidebarOpen && "justify-center px-0 w-10 h-10 mx-auto"
                                    )}
                                    title={!sidebarOpen ? item.label : undefined}
                                >
                                    <item.icon className="w-5 h-5 flex-shrink-0" />
                                    {sidebarOpen && <span>{item.label}</span>}
                                </NavLink>
                            ))}
                        </nav>
                    </div>
                )}

                {/* Recent Activity (Optional - kept for now) */}
                {sidebarOpen && (
                    <div className="px-3">
                        <h3 className="text-xs font-semibold text-muted-foreground mb-2 px-2 uppercase tracking-wider">
                            History
                        </h3>
                        <div className="flex flex-col gap-1 opacity-70">
                            {/* Mock items */}
                            {sessions.map((s) => (
                                <div key={s.id} className="text-xs px-2 py-1 truncate text-muted-foreground">{s.label}</div>
                            ))}
                        </div>
                    </div>
                )}

            </div>

            {/* Footer: User & Controls */}
            <div className="p-3 border-t border-border bg-card">

                <div className={cn(
                    "flex items-center gap-3 px-2 py-2 rounded-md hover:bg-muted transition-colors cursor-pointer",
                    !sidebarOpen && "justify-center px-0"
                )}>
                    <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-primary to-purple-500 flex items-center justify-center text-primary-foreground font-bold text-xs uppercase">
                        {user?.name?.[0] || 'U'}
                    </div>

                    {sidebarOpen && (
                        <div className="flex-1 min-w-0">
                            <div className="text-sm font-medium truncate">{user?.name || 'User'}</div>
                            <div className="text-xs text-muted-foreground truncate">{user?.email || 'user@example.com'}</div>
                        </div>
                    )}

                    {sidebarOpen && (
                        <Button variant="ghost" size="icon" className="h-8 w-8 text-muted-foreground hover:text-destructive" onClick={handleLogout}>
                            <LogOut className="w-4 h-4" />
                        </Button>
                    )}
                </div>
            </div>
        </aside>
    );
}
