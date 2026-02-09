import { Outlet, useLocation } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { TopNav } from './TopNav';

import { SchemaWarningBanner } from '../schema/SchemaWarningBanner';

export function MainLayout() {
    const location = useLocation();

    // Only show TopNav on Agents/Templates pages where tabs are relevant
    const showTopNav = ['/agents', '/templates'].some(path => location.pathname.startsWith(path));

    return (
        <div className="flex h-screen w-full bg-background overflow-hidden text-foreground relative">
            <Sidebar />
            <div className="flex-1 flex flex-col h-full overflow-hidden">
                <SchemaWarningBanner />
                {showTopNav && <TopNav />}
                <main className="flex-1 overflow-auto bg-secondary/10">
                    <Outlet />
                </main>
            </div>
        </div>
    );
}
