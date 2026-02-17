<#macro registrationLayout bodyClass="" displayInfo=false displayMessage=true>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>${msg("loginTitle",(realm.displayName!''))}</title>
    <link rel="icon" href="${url.resourcesPath}/img/favicon.ico" />
    
    <!-- Google Fonts -->
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    
    <script>
        tailwind.config = {
            theme: {
                extend: {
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
                        border: 'hsl(var(--border))',
                        secondary: {
                            DEFAULT: 'hsl(var(--secondary))',
                            foreground: 'hsl(var(--secondary-foreground))',
                        },
                        input: 'hsl(var(--input))',
                        ring: 'hsl(var(--ring))'
                    },
                    borderRadius: {
                        lg: 'var(--radius)',
                        md: 'calc(var(--radius) - 2px)',
                        sm: 'calc(var(--radius) - 4px)'
                    }
                }
            }
        }
    </script>
    
    <style type="text/css">
        :root {
            --background: 0 0% 100%;
            --foreground: 222.2 84% 4.9%;
            --card: 0 0% 100%;
            --card-foreground: 222.2 84% 4.9%;
            --primary: 222.2 47.4% 11.2%;
            --primary-foreground: 210 40% 98%;
            --secondary: 210 40% 96.1%;
            --secondary-foreground: 222.2 47.4% 11.2%;
            --muted: 210 40% 96.1%;
            --muted-foreground: 215.4 16.3% 46.9%;
            --accent: 210 40% 96.1%;
            --accent-foreground: 222.2 47.4% 11.2%;
            --destructive: 0 84.2% 60.2%;
            --destructive-foreground: 210 40% 98%;
            --border: 214.3 31.8% 91.4%;
            --input: 214.3 31.8% 91.4%;
            --ring: 222.2 84% 4.9%;
            --radius: 0.5rem;
        }

        /* Support for Dark Mode if the user's app is dark */
        @media (prefers-color-scheme: dark) {
            :root {
                --background: 222.2 84% 4.9%;
                --foreground: 210 40% 98%;
                --card: 222.2 84% 4.9%;
                --card-foreground: 210 40% 98%;
                --primary: 210 40% 98%;
                --primary-foreground: 222.2 47.4% 11.2%;
                --secondary: 217.2 32.6% 17.5%;
                --secondary-foreground: 210 40% 98%;
                --muted: 217.2 32.6% 17.5%;
                --muted-foreground: 215 20.2% 65.1%;
                --accent: 217.2 32.6% 17.5%;
                --accent-foreground: 210 40% 98%;
                --destructive: 0 62.8% 30.6%;
                --destructive-foreground: 210 40% 98%;
                --border: 217.2 32.6% 17.5%;
                --input: 217.2 32.6% 17.5%;
                --ring: 212.7 26.8% 83.9%;
            }
        }

        body {
            font-family: 'Inter', sans-serif;
            background-color: hsl(var(--background));
            color: hsl(var(--foreground));
        }

        /* Input styles matching frontend components */
        input[type="text"], input[type="email"], input[type="password"] {
            @apply flex h-11 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50;
        }

        /* Button styles matching frontend components */
        button[type="submit"] {
            @apply inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium ring-offset-background transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 h-11 px-4 py-2 bg-primary text-primary-foreground hover:bg-primary/90;
        }



        /* Auto-fill styling */
        input:-webkit-autofill,
        input:-webkit-autofill:hover,
        input:-webkit-autofill:focus,
        input:-webkit-autofill:active {
            -webkit-box-shadow: 0 0 0 30px hsl(var(--background)) inset !important;
            -webkit-text-fill-color: hsl(var(--foreground)) !important;
        }
    </style>
    
    <script src="${url.resourcesPath}/js/keycloak-theme.js"></script>
</head>

<body class="min-h-screen bg-background">
    <div class="flex flex-col md:flex-row h-screen overflow-hidden bg-background">
        <!-- Left Part: Non-scrollable / Fixed -->
        <div class="w-full md:w-1/2 flex flex-col items-center justify-center px-8 py-12 bg-muted md:h-full">
            <div class="text-center space-y-4 max-w-sm">
                <div class="flex justify-center mb-6">
                    <div class="w-32 h-32 flex items-center justify-center">
                        <img src="${url.resourcesPath}/assets/SGS_AI_new.png" alt="Logo" class="max-h-full object-contain" />
                    </div>
                </div>
                <h2 class="text-3xl font-bold tracking-tight text-foreground">
                    <#nested "header">
                </h2>
                <p class="text-lg text-muted-foreground">
                    <#if message?? && message.summary?? && message.summary?contains('password')>
                        Set your new password
                    <#elseif message?? && message.summary?? && message.summary?contains('Verify')>
                        Verify your email address
                    <#else>
                        Sign in to your AI workspace
                    </#if>
                </p>
            </div>
        </div>

        <!-- Right Part: Auto-scrollable -->
        <div class="w-full md:w-1/2 overflow-y-auto h-full px-4 py-12 flex flex-col items-center">
            <div class="w-full max-w-md my-auto space-y-8">
                <!-- Form Container -->
                <div class="bg-card border border-border rounded-xl p-6 sm:p-8 shadow-sm">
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
                
                <!-- Footer -->
                <div class="text-center text-sm text-muted-foreground pb-8">
                    &copy; 2026 Agentic workflow builder. All rights reserved.
                </div>
            </div>
        </div>
    </div>
</body>
</html>
</#macro>
