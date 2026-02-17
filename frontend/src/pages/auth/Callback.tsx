import React, { useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { Loader2 } from 'lucide-react';
import { useAuthStore } from '../../lib/auth';

export function Callback() {
    const navigate = useNavigate();
    const location = useLocation();
    const { init } = useAuthStore();
    const processedRef = React.useRef(false);

    useEffect(() => {
        if (processedRef.current) return;
        processedRef.current = true;

        const handleAuth = async () => {
            const params = new URLSearchParams(location.search);
            const code = params.get('code');

            // Retrieve PKCE verifier from session storage
            const codeVerifier = sessionStorage.getItem('pkce_verifier');

            if (!code || !codeVerifier) {
                console.error("Missing code or verifier in callback");
                navigate('/login?error=invalid_callback');
                return;
            }

            try {
                // Send code to backend for token exchange (Relative path for Proxy)
                const response = await fetch('/api/v1/profile/auth/callback', {
                    method: 'POST',
                    credentials: 'include',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        code,
                        code_verifier: codeVerifier,
                        redirect_uri: window.location.origin + '/callback'
                    })
                });

                if (!response.ok) {
                    const errData = await response.json().catch(() => ({ detail: "Unknown backend error" }));
                    console.error("Token Exchange Error Detail:", errData);
                    throw new Error(errData.detail || "Backend token exchange failed");
                }

                const data = await response.json();
                console.log("Saving ID Token for session logout hint");
                if (data.id_token) {
                    localStorage.setItem('id_token', data.id_token);
                }

                // Cleanup session storage
                sessionStorage.removeItem('pkce_verifier');

                // Initialize auth store (it will now find the tokens in Cookies)
                await init();

                // Redirect to dashboard
                navigate('/');
            } catch (err) {
                console.error("Callback error:", err);
                navigate('/login?error=auth_failed');
            }
        };

        handleAuth();
    }, [location, navigate, init]);

    return (
        <div className="min-h-screen h-[100dvh] bg-slate-50 flex items-center justify-center px-4">
            <div className="text-center space-y-4">
                <Loader2 className="w-10 h-10 animate-spin text-primary mx-auto" />
                <h2 className="text-xl font-semibold text-slate-800">Authenticating...</h2>
                <p className="text-slate-500">Completing your secure sign-in</p>
            </div>
        </div>
    );
}
