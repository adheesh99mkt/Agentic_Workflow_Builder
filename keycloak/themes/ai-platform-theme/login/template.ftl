<#macro registrationLayout bodyClass="" displayInfo=false displayMessage=true>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>${msg("loginTitle",(realm.displayName!''))}</title>
    <link rel="icon" href="${url.resourcesPath}/img/favicon.ico" />

    <!-- Google Fonts: Inter (same as React app) -->
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">

    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>

    <!-- Tailwind config: mirrors index.css CSS variable tokens -->
    <script>
        tailwind.config = {
            darkMode: 'class',
            theme: {
                extend: {
                    fontFamily: {
                        sans: ['Inter', 'system-ui', 'sans-serif'],
                    },
                    colors: {
                        background: 'hsl(var(--background))',
                        foreground: 'hsl(var(--foreground))',
                        primary: {
                            DEFAULT: 'hsl(var(--primary))',
                            foreground: 'hsl(var(--primary-foreground))',
                        },
                        card: {
                            DEFAULT: 'hsl(var(--card))',
                            foreground: 'hsl(var(--card-foreground))',
                        },
                        muted: {
                            DEFAULT: 'hsl(var(--muted))',
                            foreground: 'hsl(var(--muted-foreground))',
                        },
                        secondary: {
                            DEFAULT: 'hsl(var(--secondary))',
                            foreground: 'hsl(var(--secondary-foreground))',
                        },
                        accent: {
                            DEFAULT: 'hsl(var(--accent))',
                            foreground: 'hsl(var(--accent-foreground))',
                        },
                        destructive: {
                            DEFAULT: 'hsl(var(--destructive))',
                            foreground: 'hsl(var(--destructive-foreground))',
                        },
                        border: 'hsl(var(--border))',
                        input: 'hsl(var(--input))',
                        ring: 'hsl(var(--ring))',
                        success: 'hsl(var(--success))',
                    },
                    borderRadius: {
                        lg: 'var(--radius)',
                        md: 'calc(var(--radius) - 2px)',
                        sm: 'calc(var(--radius) - 4px)',
                    },
                }
            }
        }
    </script>

    <style>
        /* ─── CSS Variables (exact match with frontend/src/index.css) ─── */
        :root {
            /* Core */
            --background: 0 0% 100%;
            --foreground: 222.2 47.4% 11.2%;

            /* Cards */
            --card: 0 0% 100%;
            --card-foreground: 222.2 47.4% 11.2%;
            --popover: 0 0% 100%;
            --popover-foreground: 222.2 47.4% 11.2%;

            /* Primary: vibrant blue (matches app) */
            --primary: 221 83% 53%;
            --primary-foreground: 210 40% 98%;

            /* Secondary */
            --secondary: 210 40% 96.1%;
            --secondary-foreground: 222.2 47.1% 20%;

            /* Muted */
            --muted: 210 40% 96.1%;
            --muted-foreground: 215.4 16.3% 46.9%;

            /* Accent */
            --accent: 210 40% 96.1%;
            --accent-foreground: 222.2 47.1% 20%;

            /* Semantic */
            --destructive: 0 84.2% 60.2%;
            --destructive-foreground: 210 40% 98%;
            --success: 142.1 76.2% 36.3%;
            --success-foreground: 0 0% 100%;
            --warning: 24.6 95% 53.1%;

            /* Borders & Inputs */
            --border: 214.3 31.8% 91.4%;
            --input: 214.3 31.8% 91.4%;
            --ring: 221 83% 53%;

            --radius: 0.5rem;
        }

        /* Dark mode */
        .dark, @media (prefers-color-scheme: dark) {
            :root {
                --background: 222.2 47.4% 6%;
                --foreground: 210 40% 98%;
                --card: 222.2 47.4% 8%;
                --card-foreground: 210 40% 98%;
                --popover: 222.2 47.4% 8%;
                --popover-foreground: 210 40% 98%;
                --primary: 210 40% 98%;
                --primary-foreground: 222.2 47.4% 11.2%;
                --secondary: 217.2 32.6% 15%;
                --secondary-foreground: 210 40% 98%;
                --muted: 217.2 32.6% 15%;
                --muted-foreground: 215 20.2% 65.1%;
                --accent: 217.2 32.6% 15%;
                --accent-foreground: 210 40% 98%;
                --destructive: 0 62.8% 30.6%;
                --destructive-foreground: 210 40% 98%;
                --border: 217.2 32.6% 17.5%;
                --input: 217.2 32.6% 17.5%;
                --ring: 212.7 26.8% 83.9%;
            }
        }

        /* ─── Base ─── */
        *, *::before, *::after { box-sizing: border-box; }

        body {
            font-family: 'Inter', system-ui, sans-serif;
            background-color: hsl(var(--background));
            color: hsl(var(--foreground));
            margin: 0;
            -webkit-font-smoothing: antialiased;
        }

        /* ─── Input styles ─── */
        /* Base: no padding set here — Tailwind pl-*/pr-* on the element handle it */
        input[type="text"],
        input[type="email"],
        input[type="password"] {
            display: flex;
            height: 2.75rem;
            width: 100%;
            border-radius: calc(var(--radius) - 2px);
            border: 1px solid hsl(var(--border));
            background-color: hsl(var(--background));
            font-size: 0.875rem;
            line-height: 1.25rem;
            font-family: inherit;
            color: hsl(var(--foreground));
            transition: border-color 0.15s, box-shadow 0.15s;
            outline: none;
            box-sizing: border-box;
        }
        /* Thick focus ring matching React app (focus:ring-2 focus:ring-ring) */
        input[type="text"]:focus,
        input[type="email"]:focus,
        input[type="password"]:focus {
            border-color: hsl(var(--ring));
            box-shadow: 0 0 0 3px hsl(var(--ring) / 0.35);
        }
        input[type="text"]::placeholder,
        input[type="email"]::placeholder,
        input[type="password"]::placeholder {
            color: hsl(var(--muted-foreground));
        }

        /* ─── Custom scrollbar (matches React app) ─── */
        ::-webkit-scrollbar { width: 5px; height: 5px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb {
            background: hsl(var(--muted-foreground) / 0.25);
            border-radius: 9999px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: hsl(var(--muted-foreground) / 0.45);
        }
        * { scrollbar-width: thin; scrollbar-color: hsl(var(--muted-foreground) / 0.25) transparent; }

        /* ─── Auto-fill ─── */
        input:-webkit-autofill,
        input:-webkit-autofill:hover,
        input:-webkit-autofill:focus,
        input:-webkit-autofill:active {
            -webkit-box-shadow: 0 0 0 30px hsl(var(--background)) inset !important;
            -webkit-text-fill-color: hsl(var(--foreground)) !important;
        }

        /* ─── Animations matching AuthLayout Framer Motion ─── */
        @keyframes slideInLeft {
            from { opacity: 0; transform: translateX(-50px); }
            to   { opacity: 1; transform: translateX(0); }
        }
        @keyframes slideInRight {
            from { opacity: 0; transform: translateX(50px); }
            to   { opacity: 1; transform: translateX(0); }
        }
        @keyframes fadeSlideUp {
            from { opacity: 0; transform: translateY(20px); }
            to   { opacity: 1; transform: translateY(0); }
        }
        @keyframes blobPulse {
            0%, 100% { transform: scale(1) rotate(0deg); }
            50%       { transform: scale(1.2) rotate(10deg); }
        }
        @keyframes blobPulseAlt {
            0%, 100% { transform: scale(1) rotate(0deg); }
            50%       { transform: scale(1.3) rotate(-12deg); }
        }
        @keyframes dotPulse {
            0%, 100% { opacity: 1; }
            50%       { opacity: 0.4; }
        }

        .anim-slide-left  { animation: slideInLeft  0.8s cubic-bezier(0.16, 1, 0.3, 1) both; }
        .anim-slide-right { animation: slideInRight 0.8s cubic-bezier(0.16, 1, 0.3, 1) 0.2s both; }
        .anim-fade-up-1   { animation: fadeSlideUp 0.7s ease-out 0.3s both; }
        .anim-fade-up-2   { animation: fadeSlideUp 0.7s ease-out 0.5s both; }
        .anim-fade-up-3   { animation: fadeSlideUp 0.6s ease-out 0.4s both; }
        .anim-fade-up-4   { animation: fadeSlideUp 0.5s ease-out 0.8s both; }

        .blob-1 { animation: blobPulse    15s ease-in-out infinite alternate; }
        .blob-2 { animation: blobPulseAlt 18s ease-in-out 1s infinite alternate; }
        .blob-3 { animation: blobPulse    15s ease-in-out 0.5s infinite alternate; }
        .blob-4 { animation: blobPulseAlt 18s ease-in-out 1.5s infinite alternate; }

        .dot-pulse { animation: dotPulse 2s ease-in-out infinite; }
    </style>

    <script src="${url.resourcesPath}/js/keycloak-theme.js"></script>

    <!-- Live brand theme: fetches platform workspace theme and applies CSS vars -->
    <script>
        (function () {
            // Backend runs on 8000; Keycloak on 8080 — use absolute URL to avoid hitting Keycloak
            var backendOrigin = window.location.protocol + '//' + window.location.hostname + ':8000';
            fetch(backendOrigin + '/api/v1/theme/public-vars')
                .then(function (r) { return r.ok ? r.json() : null; })
                .then(function (data) {
                    if (!data || !data.primary_hsl) return;
                    var root = document.documentElement;
                    root.style.setProperty('--primary', data.primary_hsl);
                    root.style.setProperty('--ring',    data.primary_hsl);
                })
                .catch(function () { /* silently fall back to CSS-defined defaults */ });
        })();
    </script>
</head>

<body class="min-h-screen bg-background">
    <div class="flex flex-col md:flex-row h-screen overflow-hidden bg-background">

        <!-- ═══ Left Panel: Branding (bg-muted, matches AuthLayout) ═══ -->
        <div class="w-full md:w-1/2 h-1/3 md:h-full flex flex-col items-center justify-center px-6 py-8 md:py-12 bg-muted relative overflow-hidden anim-slide-left">

            <!-- Decorative blobs (50% opacity, matching AuthLayout) -->
            <div class="absolute inset-0 pointer-events-none" style="opacity:0.5">
                <div class="blob-1 absolute top-1/4 left-1/4 w-40 h-40 rounded-full blur-3xl"
                     style="background-color: hsl(var(--primary) / 0.2)"></div>
                <div class="blob-2 absolute bottom-1/4 right-1/4 w-36 h-36 rounded-full blur-3xl"
                     style="background-color: hsl(var(--secondary) / 0.4)"></div>
            </div>

            <!-- Content -->
            <div class="h-full flex-1 flex flex-col items-center justify-center z-10 relative">

                <!-- Logo -->
                <div class="anim-fade-up-1 space-y-2">
                    <div class="w-28 h-28 flex items-center justify-center bg-transparent rounded-xl p-3">
                        <img src="${url.resourcesPath}/assets/SGS_AI_new.png" alt="SGS AI" class="max-h-full object-contain" />
                    </div>
                </div>

                <!-- Title + subtitle -->
                <div class="anim-fade-up-2 space-y-2 text-center mt-2">
                    <h1 class="text-2xl md:text-3xl font-bold tracking-tight text-foreground">
                        <#nested "header">
                    </h1>
                    <p class="text-sm md:text-base font-light text-muted-foreground leading-relaxed max-w-xs">
                        <#if message?? && message.summary?? && message.summary?contains('password')>
                            Set your new password securely
                        <#elseif message?? && message.summary?? && message.summary?contains('Verify')>
                            Verify your email address
                        <#else>
                            Sign in to your AI workspace
                        </#if>
                    </p>
                </div>

            </div>
        </div>

        <!-- ═══ Right Panel: Form ═══ -->
        <div class="w-full md:w-1/2 h-2/3 md:h-full overflow-y-auto px-6 py-8 flex flex-col items-center justify-center relative anim-slide-right">

            <!-- Right panel decorative blobs (20% opacity) -->
            <div class="absolute inset-0 pointer-events-none" style="opacity:0.2">
                <div class="blob-3 absolute top-1/3 right-1/4 w-36 h-36 rounded-full blur-3xl"
                     style="background: linear-gradient(135deg, hsl(var(--primary) / 0.15), hsl(var(--secondary) / 0.15))"></div>
                <div class="blob-4 absolute bottom-1/3 left-1/4 w-32 h-32 rounded-full blur-3xl"
                     style="background: linear-gradient(135deg, hsl(var(--secondary) / 0.15), hsl(var(--accent) / 0.15))"></div>
            </div>

            <div class="w-full max-w-md my-auto space-y-8 relative z-10">

                <!-- Secure auth badge (matches AuthLayout) -->
                <div class="anim-fade-up-3 text-center">
                    <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full mb-3"
                         style="background-color: hsl(var(--primary) / 0.08)">
                        <div class="dot-pulse w-1.5 h-1.5 rounded-full" style="background-color: hsl(var(--primary))"></div>
                        <span class="text-xs font-medium" style="color: hsl(var(--primary))">Secure Authentication</span>
                    </div>
                </div>

                <!-- Form Card -->
                <div class="anim-fade-up-3 bg-card border border-border rounded-xl p-6 sm:p-8 shadow-sm">

                    <#if displayMessage && message?has_content>
                        <div class="mb-6 p-4 rounded-xl border flex items-start gap-3 text-sm
                            <#if message.type = 'success'>bg-green-50 border-green-100 text-green-700 dark:bg-green-950 dark:border-green-900 dark:text-green-300
                            <#elseif message.type = 'warning'>bg-amber-50 border-amber-100 text-amber-700 dark:bg-amber-950 dark:border-amber-900 dark:text-amber-300
                            <#elseif message.type = 'error'>bg-red-50 border-red-100 text-red-700 dark:bg-red-950 dark:border-red-900 dark:text-red-300
                            <#else>bg-blue-50 border-blue-100 text-blue-700 dark:bg-blue-950 dark:border-blue-900 dark:text-blue-300</#if>">
                            <#if message.type = 'error'>
                                <svg class="w-5 h-5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                            <#else>
                                <svg class="w-5 h-5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                            </#if>
                            <span>${kcSanitize(message.summary)?no_esc}</span>
                        </div>
                    </#if>

                    <#nested "form">
                </div>

                <#nested "info">

                <!-- Footer (matches AuthLayout footer) -->
                <div class="anim-fade-up-4 text-center">
                    <div class="inline-flex items-center gap-1.5 text-xs text-muted-foreground">
                        <div class="dot-pulse w-1.5 h-1.5 rounded-full" style="background-color: hsl(var(--success))"></div>
                        <span>End-to-end encrypted</span>
                        <div class="w-px h-2.5 bg-border"></div>
                        <span>All rights reserved under SGS &copy; 2026</span>
                    </div>
                </div>
            </div>
        </div>

    </div>
</body>
</html>
</#macro>
