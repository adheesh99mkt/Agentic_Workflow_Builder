import { useState, useRef, useEffect } from 'react';
import { NavLink } from 'react-router-dom';
// import { useAuthStore } from '../../lib/auth';
import { useUserMenu } from '../../hooks/useAuth';
import { cn } from '../../lib/utils';
import {
    LayoutDashboard, Bot, Database, Library, Users, Building2, Shield,
    Key, Server, ChevronDown, Menu, X
} from 'lucide-react';

interface MenuItem {
    id: string;
    name: string;
    display_name: string;
    route: string;
    icon?: string;
    parent_id?: string;
    display_order: number;
    children?: MenuItem[];
}

const iconMap: Record<string, React.ComponentType<{ className?: string }>> = {
    'LayoutDashboard': LayoutDashboard, 'Bot': Bot, 'BotIcon': Bot,
    'TemplateIcon': Library, 'Library': Library, 'Server': Server,
    'Database': Database, 'Key': Key, 'Building2': Building2,
    'Users': Users, 'UsersIcon': Users, 'BuildingIcon': Building2,
    'UserIcon': Users, 'Palette': Shield, 'Shield': Shield,
    'Code': Server, 'FileText': Library, 'Table': Database,
    'Settings': Shield, 'Building': Building2, 'UserCheck': Users, 'User': Users,
    'dashboard': LayoutDashboard, 'agents': Bot, 'templates': Library,
    'db_config': Server, 'db_schema': Database, 'api_key': Key,
    'consumers': Building2, 'workspaces': Building2, 'users': Users,
    'view_profile': Users, 'theme': Shield, 'home': LayoutDashboard,
    'studio': Bot, 'developer': Server, 'administration': Shield,
    'profile': Users, 'settings': Shield,
};

const getIcon = (iconName?: string): React.ComponentType<{ className?: string }> => {
    if (!iconName) return Bot;
    return iconMap[iconName] || Bot;
};

export function TopBar() {
    // const {logout } = useAuthStore(); // user is used in mobile menu
    const { data: menuItems = [], isLoading } = useUserMenu();
    // const navigate = useNavigate();
    const [openCategory, setOpenCategory] = useState<string | null>(null);
    const [mobileOpen, setMobileOpen] = useState(false);
    // const [userMenuOpen, setUserMenuOpen] = useState(false); // user menu is hidden
    const navRef = useRef<HTMLElement>(null);

    // Close all dropdowns on outside click
    useEffect(() => {
        const handleClick = (e: MouseEvent) => {
            if (navRef.current && !navRef.current.contains(e.target as Node)) {
                setOpenCategory(null);
                // setUserMenuOpen(false); // user menu is hidden
            }
        };
        document.addEventListener('mousedown', handleClick);
        return () => document.removeEventListener('mousedown', handleClick);
    }, []);

    // const handleLogout = () => {
    //     logout();
    //     navigate('/login');
    // };

    return (
        <nav
            ref={navRef}
            className="relative h-14 shrink-0 bg-card border-b border-border flex items-center px-4 gap-3 z-50"
        >
            {/* Logo */}
            <NavLink to="/" className="flex items-center gap-2 shrink-0 mr-2">
                <img src="/SGS_AI_new.png" className="w-7 h-7" alt="logo" />
                <span className="font-bold text-base tracking-tight hidden sm:block">AI Platform</span>
            </NavLink>

            <div className="w-px h-6 bg-border shrink-0 hidden md:block" />

            {/* Desktop navigation */}
            <div className="hidden md:flex items-center gap-0.5 flex-1">
                {!isLoading && menuItems.map((category: MenuItem) => {
                    const CategoryIcon = getIcon(category.icon);
                    const isOpen = openCategory === category.id;
                    const hasChildren = !!category.children?.length;

                    return (
                        <div
                            key={category.id}
                            className="relative shrink-0"
                            onMouseEnter={() => setOpenCategory(category.id)}
                            onMouseLeave={() => setOpenCategory(null)}
                        >
                            <button
                                className={cn(
                                    "flex items-center gap-1.5 px-3 py-1.5 rounded-md text-sm font-medium transition-colors whitespace-nowrap",
                                    isOpen
                                        ? "bg-primary/10 text-primary"
                                        : "text-muted-foreground hover:bg-muted hover:text-foreground"
                                )}
                            >
                                <CategoryIcon className="w-4 h-4 shrink-0" />
                                <span>{category.display_name}</span>
                                {hasChildren && (
                                    <ChevronDown className={cn("w-3.5 h-3.5 transition-transform", isOpen && "rotate-180")} />
                                )}
                            </button>

                            {/* Dropdown — stays open while hovering button or panel */}
                            {isOpen && hasChildren && (
                                <div className="absolute top-full left-0 pt-1 min-w-[180px] z-[100]">
                                <div className="bg-card border border-border rounded-lg shadow-lg py-1">
                                    {category.children!.map((item: MenuItem) => {
                                        const ItemIcon = getIcon(item.icon);
                                        return (
                                            <NavLink
                                                key={item.id}
                                                to={item.route || '/'}
                                                onClick={() => setOpenCategory(null)}
                                                className={({ isActive }) => cn(
                                                    "flex items-center gap-2 px-3 py-2 text-sm transition-colors",
                                                    isActive
                                                        ? "bg-primary/10 text-primary"
                                                        : "text-muted-foreground hover:bg-muted hover:text-foreground"
                                                )}
                                            >
                                                <ItemIcon className="w-4 h-4 shrink-0" />
                                                <span>{item.display_name || item.name}</span>
                                            </NavLink>
                                        );
                                    })}
                                </div>
                                </div>
                            )}
                        </div>
                    );
                })}
            </div>

            {/* Mobile hamburger */}
            <button
                className="md:hidden ml-auto p-2 rounded-md text-muted-foreground hover:bg-muted transition-colors"
                onClick={() => setMobileOpen(!mobileOpen)}
                aria-label="Toggle menu"
            >
                {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>

            {/* User profile — desktop */}
            {/* User icon menu hidden as per requirement */}
            {/* 
            <div className="hidden md:flex items-center ml-auto relative shrink-0">
                <button
                    onClick={() => setUserMenuOpen(!userMenuOpen)}
                    className="flex items-center gap-2 px-2 py-1.5 rounded-md hover:bg-muted transition-colors"
                >
                    <div className="w-7 h-7 rounded-md bg-gradient-to-tr from-primary to-accent flex items-center justify-center text-primary-foreground font-bold text-xs uppercase shrink-0">
                        {user?.name?.[0] || 'U'}
                    </div>
                    <span className="text-sm font-medium hidden lg:block max-w-[120px] truncate">
                        {user?.name || 'User'}
                    </span>
                    <ChevronDown className={cn("w-3.5 h-3.5 text-muted-foreground transition-transform", userMenuOpen && "rotate-180")} />
                </button>

                {userMenuOpen && (
                    <div className="absolute top-full right-0 mt-1.5 min-w-[200px] bg-card border border-border rounded-lg shadow-lg py-1 z-50">
                        <div className="px-3 py-2 border-b border-border">
                            <div className="text-sm font-medium truncate">{user?.name || 'User'}</div>
                            <div className="text-xs text-muted-foreground truncate">{user?.email || ''}</div>
                        </div>
                        <button
                            onClick={handleLogout}
                            className="w-full flex items-center gap-2 px-3 py-2 text-sm text-muted-foreground hover:bg-muted hover:text-destructive transition-colors"
                        >
                            <LogOut className="w-4 h-4 shrink-0" />
                            <span>Sign out</span>
                        </button>
                    </div>
                )}
            </div>
            */}

            {/* Mobile expanded menu */}
            {mobileOpen && (
                <div className="absolute top-14 left-0 right-0 bg-card border-b border-border shadow-lg z-50 max-h-[80vh] overflow-y-auto md:hidden">
                    <div className="p-3 flex flex-col gap-1">
                        {menuItems.map((category: MenuItem) => (
                            <div key={category.id} className="mb-2">
                                <div className="text-xs font-semibold text-muted-foreground uppercase tracking-wider px-2 py-1">
                                    {category.display_name}
                                </div>
                                {category.children?.map((item: MenuItem) => {
                                    const ItemIcon = getIcon(item.icon);
                                    return (
                                        <NavLink
                                            key={item.id}
                                            to={item.route || '/'}
                                            onClick={() => setMobileOpen(false)}
                                            className={({ isActive }) => cn(
                                                "flex items-center gap-2 px-3 py-2 rounded-md text-sm transition-colors",
                                                isActive
                                                    ? "bg-primary/10 text-primary"
                                                    : "text-muted-foreground hover:bg-muted hover:text-foreground"
                                            )}
                                        >
                                            <ItemIcon className="w-4 h-4 shrink-0" />
                                            <span>{item.display_name || item.name}</span>
                                        </NavLink>
                                    );
                                })}
                            </div>
                        ))}

                        {/* User profile section in mobile menu hidden as per requirement */}
                        {/* 
                        <div className="border-t border-border pt-2 mt-1">
                            <div className="flex items-center gap-2 px-3 py-2 mb-1">
                                <div className="w-7 h-7 rounded-md bg-gradient-to-tr from-primary to-accent flex items-center justify-center text-primary-foreground font-bold text-xs uppercase shrink-0">
                                    {user?.name?.[0] || 'U'}
                                </div>
                                <div className="min-w-0">
                                    <div className="text-sm font-medium truncate">{user?.name || 'User'}</div>
                                    <div className="text-xs text-muted-foreground truncate">{user?.email || ''}</div>
                                </div>
                            </div>
                            <button
                                onClick={() => { handleLogout(); setMobileOpen(false); }}
                                className="w-full flex items-center gap-2 px-3 py-2 rounded-md text-sm text-muted-foreground hover:bg-muted hover:text-destructive transition-colors"
                            >
                                <LogOut className="w-4 h-4 shrink-0" />
                                <span>Sign out</span>
                            </button>
                        </div>
                        */}
                    </div>
                </div>
            )}
        </nav>
    );
}
