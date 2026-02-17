<#import "template.ftl" as layout>
<@layout.registrationLayout displayInfo=social.displayInfo; section>
    <#if section = "header">
        Welcome back
    <#elseif section = "form">
        <form id="kc-form-login" onsubmit="login.disabled = true; return true;" action="${url.loginAction}" method="post" class="space-y-6">
            <div class="space-y-4">
                <#if !usernameEditDisabled??>
                    <div class="space-y-2">
                        <label for="username" class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">
                            Email
                        </label>
                        <div class="relative">
                            <div class="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 dark:text-slate-400">
                                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
                            </div>
                            <input tabindex="1" id="username" name="username" value="${(login.username!'')}" type="text" autofocus autocomplete="off"
                                   placeholder="Your email address"
                                   class="flex h-11 w-full rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 px-3 py-2 text-sm placeholder:text-slate-500 dark:placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent pl-10" />
                        </div>
                    </div>
                </#if>

                <div class="space-y-2">
                    <div class="flex justify-between items-center">
                        <label for="password" class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">
                            Password
                        </label>
                        <#if realm.resetPasswordAllowed>
                            <a tabindex="5" href="${url.loginResetCredentialsUrl}" class="text-sm font-medium text-primary hover:underline">
                                Forgot password?
                            </a>
                        </#if>
                    </div>
                    <div class="relative">
                        <div class="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 dark:text-slate-400">
                            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
                        </div>
                        <input tabindex="2" id="password" name="password" type="password" autocomplete="off"
                               placeholder="••••••••"
                               class="flex h-11 w-full rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 px-3 py-2 text-sm placeholder:text-slate-500 dark:placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent pl-10 pr-10" />
                        <button type="button" onclick="togglePasswordVisibility('password', this)" class="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 transition-colors">
                            <svg id="password-eye" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="eye-icon"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                            <svg id="password-eye-off" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="eye-off-icon hidden"><path d="M9.88 9.88L1 1s4 8 11 8 11-8 11-8l-4.12 4.12M14.12 14.12L23 23M9.88 9.88A3 3 0 1 0 14.12 14.12M1 1l22 22"/></svg>
                        </button>
                    </div>
                </div>



                <#if realm.rememberMe && !usernameEditDisabled??>
                    <div class="flex items-center">
                        <input tabindex="3" id="rememberMe" name="rememberMe" type="checkbox" <#if login.rememberMe??>checked</#if>
                               class="w-4 h-4 rounded border-input text-primary focus:ring-primary/20" />
                        <label for="rememberMe" class="ml-2 text-sm text-muted-foreground hover:text-foreground cursor-pointer transition-colors">
                            Remember me
                        </label>
                    </div>
                </#if>
            </div>

            <div id="kc-form-buttons" class="pt-2">
                <input type="hidden" id="id-hidden-input" name="credentialId" <#if auth.selectedCredential?has_content>value="${auth.selectedCredential}"</#if>/>
                <button tabindex="4" name="login" id="kc-login" type="submit"
                        class="inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium ring-offset-background transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 h-11 px-4 py-2 w-full bg-primary text-primary-foreground hover:bg-primary/90">
                    ${msg("doLogIn")}
                </button>
            </div>
        </form>
    <#elseif section = "info">
        <div id="kc-registration" class="pt-4 border-t border-border text-center">
            <span class="text-sm text-muted-foreground">${msg("noAccount")} </span>
            <a tabindex="6" href="http://localhost:3000/signup" class="text-sm font-medium text-primary hover:underline">
                Create Account
            </a>
        </div>

        <#if social.providers??>
            <div id="kc-social-providers" class="mt-8 pt-6 border-t border-border">
                <p class="text-sm font-medium text-muted-foreground text-center mb-4">
                    Or continue with
                </p>
                <div class="grid grid-cols-1 gap-2">
                    <#list social.providers as p>
                        <a href="${p.loginUrl}" id="zocial-${p.alias}" class="flex items-center justify-center gap-2 py-2 px-4 border border-border rounded-md text-sm font-medium hover:bg-accent hover:text-accent-foreground transition-colors">
                            <#if p.iconClasses?has_content><i class="${p.iconClasses}"></i></#if>
                            <span>${p.displayName}</span>
                        </a>
                    </#list>
                </div>
            </div>
        </#if>
    </#if>
</@layout.registrationLayout>
