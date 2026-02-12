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

    // Icon mapping for dynamic menu items
    const iconMap: Record<string, any> = {
        'dashboard': LayoutDashboard,
        'bot': Bot,
        'library': Library,
        'server': Server,
        'database': Database,
        'key': Key,
        'building': Building2,
        'users': Users,
        'shield': Shield,
    };

    // Get menu items from backend (dynamic based on workspace role permissions)
    const menuItems = user?.menuItems || [];
    console.log("Menu items from backend:", menuItems);

    // Group menu items by section based on URL patterns
    const commonItems = menuItems.filter(item => item.url_pattern === '/' || item.url_pattern.includes('dashboard'));
    const studioItems = menuItems.filter(item =>
        item.url_pattern.includes('/agents') ||
        item.url_pattern.includes('/library') ||
        item.url_pattern.includes('/blueprints')
    );
    const developerItems = menuItems.filter(item =>
        item.url_pattern.includes('/database') ||
        item.url_pattern.includes('/schema') ||
        item.url_pattern.includes('/api-keys')
    );
    const adminItems = menuItems.filter(item =>
        item.url_pattern.includes('/tenants') ||
        item.url_pattern.includes('/users') ||
        item.url_pattern.includes('/roles')
    );

    // Convert backend menu items to navigation items
    const toNavItem = (item: any) => {
        const iconName = item.icon?.toLowerCase() || 'bot';
        return {
            icon: iconMap[iconName] || Bot,
            label: item.name,
            href: item.url_pattern.replace('/*', ''),  // Remove wildcard for routing
        };
    };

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
                        {commonItems.map((menuItem) => {
                            const navItem = toNavItem(menuItem);
                            return (
                                <NavLink
                                    key={navItem.href}
                                    to={navItem.href}
                                    className={({ isActive }) => cn(
                                        "flex items-center gap-3 px-3 py-2 rounded-md transition-all text-sm font-medium",
                                        isActive
                                            ? "bg-primary/10 text-primary hover:bg-primary/15"
                                            : "text-muted-foreground hover:bg-muted hover:text-foreground",
                                        !sidebarOpen && "justify-center px-0 w-10 h-10 mx-auto"
                                    )}
                                    title={!sidebarOpen ? navItem.label : undefined}
                                >
                                    <navItem.icon className="w-5 h-5 flex-shrink-0" />
                                    {sidebarOpen && <span>{navItem.label}</span>}
                                </NavLink>
                            );
                        })}
                    </nav>
                </div>

                {/* Studio Section */}
                {studioItems.length > 0 && (
                    <div className="px-2">
                        {sidebarOpen && (
                            <h3 className="text-xs font-semibold text-muted-foreground mb-2 px-2 uppercase tracking-wider">
                                Studio
                            </h3>
                        )}
                        <nav className="flex flex-col gap-1">
                            {studioItems.map((menuItem) => {
                                const navItem = toNavItem(menuItem);
                                return (
                                    <NavLink
                                        key={navItem.href}
                                        to={navItem.href}
                                        className={({ isActive }) => cn(
                                            "flex items-center gap-3 px-3 py-2 rounded-md transition-all text-sm font-medium",
                                            isActive
                                                ? "bg-primary/10 text-primary hover:bg-primary/15"
                                                : "text-muted-foreground hover:bg-muted hover:text-foreground",
                                            !sidebarOpen && "justify-center px-0 w-10 h-10 mx-auto"
                                        )}
                                        title={!sidebarOpen ? navItem.label : undefined}
                                    >
                                        <navItem.icon className="w-5 h-5 flex-shrink-0" />
                                        {sidebarOpen && <span>{navItem.label}</span>}
                                    </NavLink>
                                );
                            })}
                        </nav>
                    </div>
                )}

                {/* Developer Section */}
                {developerItems.length > 0 && (
                    <div className="px-2">
                        {sidebarOpen && (
                            <h3 className="text-xs font-semibold text-muted-foreground mb-2 px-2 uppercase tracking-wider">
                                Developer
                            </h3>
                        )}
                        <nav className="flex flex-col gap-1">
                            {developerItems.map((menuItem) => {
                                const navItem = toNavItem(menuItem);
                                return (
                                    <NavLink
                                        key={navItem.href}
                                        to={navItem.href}
                                        className={({ isActive }) => cn(
                                            "flex items-center gap-3 px-3 py-2 rounded-md transition-all text-sm font-medium",
                                            isActive
                                                ? "bg-primary/10 text-primary hover:bg-primary/15"
                                                : "text-muted-foreground hover:bg-muted hover:text-foreground",
                                            !sidebarOpen && "justify-center px-0 w-10 h-10 mx-auto"
                                        )}
                                        title={!sidebarOpen ? navItem.label : undefined}
                                    >
                                        <navItem.icon className="w-5 h-5 flex-shrink-0" />
                                        {sidebarOpen && <span>{navItem.label}</span>}
                                    </NavLink>
                                );
                            })}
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
                            {adminItems.map((menuItem) => {
                                const navItem = toNavItem(menuItem);
                                return (
                                    <NavLink
                                        key={navItem.href}
                                        to={navItem.href}
                                        className={({ isActive }) => cn(
                                            "flex items-center gap-3 px-3 py-2 rounded-md transition-all text-sm font-medium",
                                            isActive
                                                ? "bg-primary/10 text-primary hover:bg-primary/15"
                                                : "text-muted-foreground hover:bg-muted hover:text-foreground",
                                            !sidebarOpen && "justify-center px-0 w-10 h-10 mx-auto"
                                        )}
                                        title={!sidebarOpen ? navItem.label : undefined}
                                    >
                                        <navItem.icon className="w-5 h-5 flex-shrink-0" />
                                        {sidebarOpen && <span>{navItem.label}</span>}
                                    </NavLink>
                                );
                            })}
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
