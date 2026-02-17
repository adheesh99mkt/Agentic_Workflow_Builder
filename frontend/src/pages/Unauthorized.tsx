import { useNavigate } from 'react-router-dom';
import { ShieldX, Home, ChevronsLeft  } from 'lucide-react';
import { Button } from '../components/ui/button';

export default function Unauthorized() {
    const navigate = useNavigate();

    return (
        <div className="min-h-screen flex items-center justify-center bg-background p-4">
            <div className="max-w-md w-full px-4 sm:px-6 py-8 text-center">
                {/* Icon */}
                <div className="flex justify-center mb-6">
                    <div className="w-20 h-20 bg-destructive/10 rounded-full flex items-center justify-center">
                        <ShieldX className="w-10 h-10 text-destructive" />
                    </div>
                </div>

                {/* Title */}
                <h1 className="text-3xl font-bold text-foreground mb-3">
                    Access Denied
                </h1>

                {/* Message */}
                <p className="text-muted-foreground mb-2">
                    You don't have permission to access this page.
                </p>
                <p className="text-sm text-muted-foreground mb-8">
                    If you believe this is an error, please contact your workspace administrator.
                </p>

                {/* Actions */}
                <div className="flex flex-col gap-3">
                    <Button
                        onClick={() => navigate(-1)}
                        variant="outline"
                        className="w-full"
                    >
                        <ChevronsLeft  className="w-5 h-5 text-muted-foreground group-hover:text-primary transition-colors" />
                        Go Back
                    </Button>
                    <Button
                        onClick={() => navigate('/')}
                        className="w-full"
                    >
                        <Home className="w-5 h-5 text-muted-foreground group-hover:text-primary transition-colors" />
                        Go to Dashboard
                    </Button>
                </div>

                {/* Footer Note */}
                <div className="mt-8 pt-6 border-t border-border">
                    <p className="text-xs text-muted-foreground">
                        Your session is still active. You can continue using other permitted features.
                    </p>
                </div>
            </div>
        </div>
    );
}
