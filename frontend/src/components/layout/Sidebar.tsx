import { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../../lib/auth';
import { useUIStore } from '../../lib/store';
import { useUserMenu } from '../../hooks/useAuth';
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
    Server,
    ChevronDown
} from 'lucide-react';

// Define MenuItem type locally to avoid import conflicts
interface MenuItem {
    id: string;
    name: string;
    display_name: string;
    route: string;
    icon?: string;
    parent_id?: string;
    display_order: number;
    children?: MenuItem[];
    category?: string;
    category_display_name?: string;
    category_sort_order?: number;
}

export function Sidebar() {
    const { sidebarOpen, toggleSidebar } = useUIStore();
    const { user, logout } = useAuthStore();
    const { data: menuItems = [], isLoading } = useUserMenu();
    const navigate = useNavigate();
    
    // State for expanded categories - all expanded by default
    const [expandedCategories, setExpandedCategories] = useState<Set<string>>(
        new Set(['cat_home', 'cat_studio', 'cat_developer', 'cat_administration', 'cat_settings'])
    );

    // Mock sessions
    const [sessions] = useState([
        { id: 1, label: 'Sales Report Agent', date: '2h ago' },
        { id: 2, label: 'Inventory Analysis', date: '5h ago' },
    ]);

    // Icon mapping for dynamic menu items
    const iconMap: Record<string, React.ComponentType<{ className?: string }>> = {
        'LayoutDashboard': LayoutDashboard,
        'Bot': Bot,
        'BotIcon': Bot,
        'TemplateIcon': Library,
        'Library': Library,
        'Server': Server,
        'Database': Database,
        'Key': Key,
        'Building2': Building2,
        'Users': Users,
        'UsersIcon': Users,
        'BuildingIcon': Building2,
        'UserIcon': Users,
        'Palette': Shield,
        'Shield': Shield,
        'Code': Server,
        'FileText': Library,
        'Table': Database,
        'Settings': Shield,
        'Building': Building2,
        'UserCheck': Users,
        'User': Users,
        'dashboard': LayoutDashboard,
        'agents': Bot,
        'templates': Library,
        'db_config': Server,
        'db_schema': Database,
        'api_key': Key,
        'consumers': Building2,
        'workspaces': Building2,
        'users': Users,
        'view_profile': Users,
        'theme': Shield,
        'home': LayoutDashboard,
        'studio': Bot,
        'developer': Server,
        'administration': Shield,
        'profile': Users,
        'settings': Shield
    };

    // Show loading state
    if (isLoading) {
        return (
            <aside className="fixed inset-y-0 left-0 z-50 h-[100svh] w-72 bg-card border-r border-border flex items-center justify-center">
                <div className="text-center">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary mx-auto"></div>
                    <p className="mt-2 text-sm text-muted-foreground">Loading menu...</p>
                </div>
            </aside>
        );
    }

    // Get icon component
    const getIcon = (iconName?: string): React.ComponentType<{ className?: string }> => {
        if (!iconName) return Bot;
        return iconMap[iconName] || Bot;
    };

    const toggleCategory = (categoryName: string) => {
        setExpandedCategories(prev => {
            const newSet = new Set(prev);
            if (newSet.has(categoryName)) {
                newSet.delete(categoryName);
            } else {
                newSet.add(categoryName);
            }
            return newSet;
        });
    };

    const handleNewChat = () => {
        navigate('/chat/new');
        if (window.matchMedia('(max-width: 767px)').matches && sidebarOpen) {
            toggleSidebar();
        }
    };

    const handleLogout = () => {
        logout();
        navigate('/login');
        if (window.matchMedia('(max-width: 767px)').matches && sidebarOpen) {
            toggleSidebar();
        }
    };

    const handleNavClick = () => {
        if (window.matchMedia('(max-width: 767px)').matches && sidebarOpen) {
            toggleSidebar();
        }
    };

    return (
        <>
            {sidebarOpen && (
                <button
                    type="button"
                    aria-label="Close navigation menu"
                    className="fixed inset-0 z-40 bg-black/40 backdrop-blur-[1px] md:hidden"
                    onClick={toggleSidebar}
                />
            )}

            <aside
                className={cn(
                    "fixed inset-y-0 left-0 z-50 h-[100svh] overflow-hidden bg-card border-r border-border transition-[transform,width] duration-300 flex shrink-0 flex-col shadow-sm md:static md:z-auto",
                    sidebarOpen
                        ? "translate-x-0 w-72 max-w-[86vw] md:max-w-none md:w-72"
                        : "-translate-x-full w-0 md:translate-x-0 md:w-16"
                )}
            >
                {/* Header */}
                <div className="h-14 flex items-center px-2 sm:px-4 border-b border-border/50">
                    {sidebarOpen ? (
                        <div className="flex w-full min-w-0 items-center justify-between gap-2 px-1 sm:px-2">
                            <div className="flex min-w-0 items-center gap-2">
                                <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
                                    <Bot className="w-5 h-5 text-primary-foreground" />
                                </div>
                                <span className="truncate font-bold text-base sm:text-lg tracking-tight">
                                    AI Agent Builder
                                </span>
                            </div>
                            <button
                                onClick={toggleSidebar}
                                aria-label="Collapse sidebar"
                                className="ml-auto w-11 h-11 flex items-center justify-center rounded-md text-muted-foreground hover:text-foreground hover:bg-muted transition"
                            >
                                <ChevronLeft className="w-4 h-4" />
                            </button>
                        </div>
                    ) : (
                        <button
                            onClick={toggleSidebar}
                            aria-label="Expand sidebar"
                            className="group w-11 h-11 bg-primary rounded-lg flex items-center justify-center transition-colors"
                        >
                            <Bot className="w-5 h-5 text-primary-foreground group-hover:hidden" />
                            <ChevronRight className="w-5 h-5 text-primary-foreground hidden group-hover:block" />
                        </button>
                    )}
                </div>

                {/* New Session Button */}
                <div className="p-3">
                    <Button
                        onClick={handleNewChat}
                        className={cn(
                            "w-full flex items-center gap-2 justify-center transition-all",
                            !sidebarOpen && "px-0 w-11 h-11 mx-auto rounded-full"
                        )}
                        variant="default"
                    >
                        <Plus className="w-4 h-4" />
                        {sidebarOpen && <span>New Session</span>}
                    </Button>
                </div>

                {/* Scrollable Content */}
                <div className="custom-scroll flex-1 overflow-y-auto py-2 space-y-4">
                    {/* Render categories with their items */}
                    {menuItems.map((category: MenuItem) => {
                        const isExpanded = expandedCategories.has(category.id);
                        const CategoryIcon = getIcon(category.icon);

                        return (
                            <div key={category.id} className="px-2">
                                {/* Category Header */}
                                <div
                                    className={cn(
                                        "flex min-h-11 items-center gap-3 px-3 py-2.5 rounded-md transition-all text-sm font-medium cursor-pointer",
                                        "text-muted-foreground hover:bg-muted hover:text-foreground",
                                        !sidebarOpen && "justify-center px-0 w-11 h-11 mx-auto"
                                    )}
                                    onClick={() => toggleCategory(category.id)}
                                    title={!sidebarOpen ? category.display_name : undefined}
                                >
                                    <CategoryIcon className="w-5 h-5 flex-shrink-0" />
                                    {sidebarOpen && (
                                        <>
                                            <span className="flex-1">{category.display_name}</span>
                                            <ChevronDown className={cn("w-4 h-4 transition-transform", isExpanded && "rotate-180")} />
                                        </>
                                    )}
                                </div>

                                {/* Category Items */}
                                {sidebarOpen && isExpanded && category.children && (
                                    <div className="ml-6 mt-1 flex flex-col gap-1">
                                        {category.children.map((item: MenuItem) => {
                                            const ItemIcon = getIcon(item.icon);
                                            // Use the route attribute directly for navigation
                                            const navigationRoute = item.route || '/';

                                            console.log(`Menu item: ${item.display_name}`, {
                                                route: item.route,
                                                navigationRoute,
                                                menuItem: item
                                            });

                                            return (
                                                <NavLink
                                                    key={item.id}
                                                    to={navigationRoute}
                                                    className={({ isActive }) => cn(
                                                        "flex items-center gap-2 px-2 py-1.5 rounded-md transition-all text-sm",
                                                        isActive
                                                            ? "bg-primary/10 text-primary hover:bg-primary/15"
                                                            : "text-muted-foreground hover:bg-muted hover:text-foreground"
                                                    )}
                                                    onClick={handleNavClick}
                                                >
                                                    <ItemIcon className="w-4 h-4 flex-shrink-0" />
                                                    <span>{item.display_name || item.name}</span>
                                                </NavLink>
                                            );
                                        })}
                                    </div>
                                )}
                            </div>
                        );
                    })}

                    {/* History Section */}
                    {sidebarOpen && (
                        <div className="px-3">
                            <h3 className="text-xs font-semibold text-muted-foreground mb-2 px-2 uppercase tracking-wider">
                                History
                            </h3>
                            <div className="flex flex-col gap-1 opacity-70">
                                {sessions.map((s) => (
                                    <div key={s.id} className="text-xs px-2 py-1 truncate text-muted-foreground">{s.label}</div>
                                ))}
                            </div>
                        </div>
                    )}

                    {/* Settings Category */}
                    <div className="px-2">
                        <div
                            className={cn(
                                "flex min-h-11 items-center gap-3 px-3 py-2.5 rounded-md transition-all text-sm font-medium cursor-pointer",
                                "text-muted-foreground hover:bg-muted hover:text-foreground",
                                !sidebarOpen && "justify-center px-0 w-11 h-11 mx-auto"
                            )}
                            onClick={() => toggleCategory('cat_settings')}
                            title={!sidebarOpen ? 'Settings' : undefined}
                        >
                            <Shield className="w-5 h-5 flex-shrink-0" />
                            {sidebarOpen && (
                                <>
                                    <span className="flex-1">Settings</span>
                                    <ChevronDown className={cn("w-4 h-4 transition-transform", expandedCategories.has('cat_settings') && "rotate-180")} />
                                </>
                            )}
                        </div>

                        {/* Settings Sub-items - Dynamic from backend menu */}
                        {sidebarOpen && expandedCategories.has('cat_settings') && (
                            <div className="ml-6 mt-1 flex flex-col gap-1">
                                {/* Render dynamic menu items for settings category */}
                                {menuItems
                                    .filter((item: MenuItem) => item.category === 'settings')
                                    .sort((a: MenuItem, b: MenuItem) => (a.display_order || 0) - (b.display_order || 0))
                                    .map((item: MenuItem) => {
                                        const ItemIcon = getIcon(item.icon);
                                        // Use the route attribute directly for navigation
                                        const navigationRoute = item.route || '#';

                                        return (
                                            <NavLink
                                                key={item.id}
                                                to={navigationRoute}
                                                className={({ isActive }) => cn(
                                                    "flex items-center gap-2 px-2 py-1.5 rounded-md transition-all text-sm",
                                                    isActive
                                                        ? "bg-primary/10 text-primary hover:bg-primary/15"
                                                        : "text-muted-foreground hover:bg-muted hover:text-foreground"
                                                )}
                                                onClick={handleNavClick}
                                            >
                                                <ItemIcon className="w-4 h-4 flex-shrink-0" />
                                                <span>{item.display_name || item.name}</span>
                                            </NavLink>
                                        );
                                    })}

                                {/* Logout button at the bottom */}
                                <div className="pt-2 mt-2 border-t border-border">
                                    <Button 
                                        variant="ghost" 
                                        className="w-full justify-start text-destructive hover:text-destructive hover:bg-destructive/10"
                                        onClick={handleLogout}
                                    >
                                        <LogOut className="w-4 h-4 mr-2" />
                                        Logout
                                    </Button>
                                </div>
                            </div>
                        )}
                    </div>
                </div>

                {/* Footer */}
                <div className="p-3 border-t border-border bg-card">
                    <div className={cn(
                        "flex min-h-11 items-center gap-3 px-2 py-2 rounded-md hover:bg-muted transition-colors cursor-pointer",
                        !sidebarOpen && "justify-center px-0"
                    )}>
                        <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-primary to-accent flex items-center justify-center text-primary-foreground font-bold text-xs uppercase">
                            {user?.name?.[0] || 'U'}
                        </div>

                        {sidebarOpen && (
                            <div className="flex-1 min-w-0">
                                <div className="text-sm font-medium truncate">{user?.name || 'User'}</div>
                                <div className="text-xs text-muted-foreground truncate">{user?.email || 'user@example.com'}</div>
                            </div>
                        )}

                        {sidebarOpen && (
                            <Button variant="ghost" size="icon" className="h-11 w-11 text-muted-foreground hover:text-error" onClick={handleLogout}>
                                <LogOut className="w-4 h-4" />
                            </Button>
                        )}
                    </div>
                </div>
            </aside>
        </>
    );
}