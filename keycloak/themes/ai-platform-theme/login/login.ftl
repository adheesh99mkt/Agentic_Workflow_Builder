<#import "template.ftl" as layout>
<@layout.registrationLayout displayInfo=social.displayInfo; section>
    <#if section = "header">
        Welcome back
    <#elseif section = "form">
        <form id="kc-form-login" onsubmit="login.disabled = true; return true;" action="${url.loginAction}" method="post" class="space-y-6">
            <div class="space-y-4">
                <#if !usernameEditDisabled??>
                    <div class="space-y-2">
                        <label for="username" class="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                            ${msg("email")}
                        </label>
                        <div class="relative group">
                            <div class="absolute left-3 top-2.5 text-muted-foreground transition-colors group-focus-within:text-primary">
                                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
                            </div>
                            <input tabindex="1" id="username" name="username" value="${(login.username!'')}" type="text" autofocus autocomplete="off"
                                   placeholder="Your email address"
                                   class="w-full pl-10 pr-4 py-2 bg-secondary/30 border border-border rounded-xl text-sm transition-all focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary/30" />
                        </div>
                    </div>
                </#if>

                <div class="space-y-2">
                    <div class="flex justify-between items-center">
                        <label for="password" class="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                            ${msg("password")}
                        </label>
                        <#if realm.resetPasswordAllowed>
                            <a tabindex="5" href="${url.loginResetCredentialsUrl}" class="text-[10px] font-bold uppercase text-primary hover:underline">
                                ${msg("doForgotPassword")}
                            </a>
                        </#if>
                    </div>
                    <div class="relative group">
                        <div class="absolute left-3 top-2.5 text-muted-foreground transition-colors group-focus-within:text-primary">
                            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
                        </div>
                        <input tabindex="2" id="password" name="password" type="password" autocomplete="off"
                               placeholder="••••••••"
                               class="w-full pl-10 pr-10 py-2 bg-secondary/30 border border-border rounded-xl text-sm transition-all focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary/30" />
                        <button type="button" onclick="togglePasswordVisibility('password', this)" class="absolute right-3 top-2.5 text-muted-foreground hover:text-primary transition-colors">
                            <svg id="password-eye" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="eye-icon"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                            <svg id="password-eye-off" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="eye-off-icon hidden"><path d="M9.88 9.88L1 1s4 8 11 8 11-8 11-8l-4.12 4.12M14.12 14.12L23 23M9.88 9.88A3 3 0 1 0 14.12 14.12M1 1l22 22"/></svg>
                        </button>
                    </div>
                </div>

                <script>
                    function togglePasswordVisibility(id, btn) {
                        const input = document.getElementById(id);
                        const eye = btn.querySelector('.eye-icon');
                        const eyeOff = btn.querySelector('.eye-off-icon');
                        
                        if (input.type === 'password') {
                            input.type = 'text';
                            eye.classList.add('hidden');
                            eyeOff.classList.remove('hidden');
                        } else {
                            input.type = 'password';
                            eye.classList.remove('hidden');
                            eyeOff.classList.add('hidden');
                        }
                    }
                </script>

                <#if realm.rememberMe && !usernameEditDisabled??>
                    <div class="flex items-center">
                        <input tabindex="3" id="rememberMe" name="rememberMe" type="checkbox" <#if login.rememberMe??>checked</#if>
                               class="w-4 h-4 rounded border-border text-primary focus:ring-primary/20" />
                        <label for="rememberMe" class="ml-2 text-xs text-muted-foreground hover:text-foreground cursor-pointer transition-colors">
                            ${msg("rememberMe")}
                        </label>
                    </div>
                </#if>
            </div>

            <div id="kc-form-buttons" class="pt-2">
                <input type="hidden" id="id-hidden-input" name="credentialId" <#if auth.selectedCredential?has_content>value="${auth.selectedCredential}"</#if>/>
                <button tabindex="4" name="login" id="kc-login" type="submit"
                        class="w-full h-11 bg-primary text-primary-foreground text-sm font-bold rounded-xl shadow-lg shadow-primary/20 transition-all hover:scale-[1.01] hover:shadow-primary/30 active:scale-[0.99] flex items-center justify-center gap-2">
                    ${msg("doLogIn")}
                    <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
                </button>
            </div>
        </form>
    <#elseif section = "info">
        <div id="kc-registration" class="pt-4 border-t border-border/50">
            <span class="text-xs text-muted-foreground">${msg("noAccount")} </span>
            <a tabindex="6" href="http://localhost:3000/signup" class="text-xs font-bold uppercase tracking-wider text-primary hover:underline">
                Create Workspace
            </a>
        </div>

        <#if social.providers??>
            <div id="kc-social-providers" class="mt-8 pt-6 border-t border-border">
                <p class="text-[10px] font-bold uppercase tracking-[0.2em] text-muted-foreground text-center mb-4">
                    Or continue with
                </p>
                <div class="grid grid-cols-1 gap-2">
                    <#list social.providers as p>
                        <a href="${p.loginUrl}" id="zocial-${p.alias}" class="flex items-center justify-center gap-2 py-2 px-4 border border-border rounded-xl text-sm font-medium hover:bg-secondary/50 transition-colors">
                            <#if p.iconClasses?has_content><i class="${p.iconClasses}"></i></#if>
                            <span>${p.displayName}</span>
                        </a>
                    </#list>
                </div>
            </div>
        </#if>
    </#if>
</@layout.registrationLayout>
