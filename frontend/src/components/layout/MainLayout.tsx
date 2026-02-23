import { Outlet, useLocation } from 'react-router-dom';
import { Menu } from 'lucide-react';
import { Sidebar } from './Sidebar';
import { TopNav } from './TopNav';
import { useUIStore } from '../../lib/store';
import { SchemaWarningBanner } from '../schema/SchemaWarningBanner';
import { useTheme } from '../../components/theme/ThemeProvider';

export function MainLayout() {
    const location = useLocation();
    const { sidebarOpen, toggleSidebar } = useUIStore();
    useTheme(); // Ensure theme is applied

    // Only show TopNav on Agents/Templates pages where tabs are relevant
    const showTopNav = ['/agents', '/templates'].some(path => location.pathname.startsWith(path));

    return (
        <div className="relative flex min-h-screen h-[100svh] w-full overflow-hidden bg-background text-foreground">
            <Sidebar />
            <div className="flex min-w-0 flex-1 flex-col overflow-hidden">
                {!sidebarOpen && (
                    <button
                        type="button"
                        aria-label="Open navigation menu"
                        onClick={toggleSidebar}
                        className="fixed left-3 top-3 z-40 h-11 w-11 rounded-lg border border-border bg-card/90 text-foreground shadow-sm backdrop-blur md:hidden"
                    >
                        <Menu className="mx-auto h-5 w-5" />
                    </button>
                )}
                {showTopNav && <TopNav />}
                <main className="custom-scroll min-w-0 flex-1 overflow-y-auto overflow-x-hidden bg-secondary/10">
                    <Outlet />
                </main>
            </div>
            <SchemaWarningBanner />
        </div>
    );
}
