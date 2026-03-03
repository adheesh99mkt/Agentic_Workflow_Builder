import { Outlet, useLocation } from 'react-router-dom';
import { TopBar } from './TopBar';
import { TopNav } from './TopNav';
import { SchemaWarningBanner } from '../schema/SchemaWarningBanner';
import { useTheme } from '../../components/theme/ThemeProvider';

export function MainLayout() {
    const location = useLocation();
    useTheme();

    const showTopNav = ['/agents'].some(path => location.pathname === path);

    return (
        <div className="flex flex-col min-h-screen h-[100svh] w-full overflow-hidden bg-background text-foreground">
            <TopBar />
            {showTopNav && <TopNav />}
            <main className="custom-scroll min-w-0 flex-1 overflow-y-auto overflow-x-hidden bg-secondary/10">
                <Outlet />
            </main>
            <SchemaWarningBanner />
        </div>
    );
}
