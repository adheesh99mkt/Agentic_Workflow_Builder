<#import "template.ftl" as layout>
<@layout.registrationLayout displayInfo=true; section>
    <#if section = "header">
        Create your account
    <#elseif section = "form">
        <form id="kc-register-form" action="${url.registrationAction}" method="post" class="space-y-4">
            <div class="grid grid-cols-2 gap-4">
                <div class="space-y-2">
                    <label for="firstName" class="text-xs font-semibold uppercase tracking-wider text-muted-foreground">${msg("firstName")}</label>
                    <div class="relative group">
                        <div class="absolute left-3 top-2.5 text-muted-foreground transition-colors group-focus-within:text-primary">
                            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
                        </div>
                        <input type="text" id="firstName" name="firstName" value="${(register.formData.firstName!'')}"
                               class="w-full pl-10 pr-4 py-2 bg-secondary/30 border border-border rounded-xl text-sm transition-all focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary/30" />
                    </div>
                </div>
                <div class="space-y-2">
                    <label for="lastName" class="text-xs font-semibold uppercase tracking-wider text-muted-foreground">${msg("lastName")}</label>
                    <div class="relative group">
                        <div class="absolute left-3 top-2.5 text-muted-foreground transition-colors group-focus-within:text-primary">
                            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
                        </div>
                        <input type="text" id="lastName" name="lastName" value="${(register.formData.lastName!'')}"
                               class="w-full pl-10 pr-4 py-2 bg-secondary/30 border border-border rounded-xl text-sm transition-all focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary/30" />
                    </div>
                </div>
            </div>

            <div class="space-y-2">
                <label for="email" class="text-xs font-semibold uppercase tracking-wider text-muted-foreground">${msg("email")}</label>
                <div class="relative group">
                    <div class="absolute left-3 top-2.5 text-muted-foreground transition-colors group-focus-within:text-primary">
                        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
                    </div>
                    <input type="text" id="email" name="email" value="${(register.formData.email!'')}" autocomplete="email"
                           class="w-full pl-10 pr-4 py-2 bg-secondary/30 border border-border rounded-xl text-sm transition-all focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary/30" />
                </div>
            </div>

            <#if !passwordRequired??>
                <div class="grid grid-cols-2 gap-4">
                    <div class="space-y-2">
                        <label for="password" class="text-xs font-semibold uppercase tracking-wider text-muted-foreground">${msg("password")}</label>
                        <div class="relative group">
                            <div class="absolute left-3 top-2.5 text-muted-foreground transition-colors group-focus-within:text-primary">
                                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
                            </div>
                            <input type="password" id="password" name="password" autocomplete="new-password"
                                   class="w-full pl-10 pr-10 py-2 bg-secondary/30 border border-border rounded-xl text-sm transition-all focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary/30" />
                            <button type="button" onclick="togglePasswordVisibility('password', this)" class="absolute right-3 top-2.5 text-muted-foreground hover:text-primary transition-colors">
                                <svg class="eye-icon" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                                <svg class="eye-off-icon hidden" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 1l22 22M9.88 9.88A3 3 0 1 0 14.12 14.12"/><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/></svg>
                            </button>
                        </div>
                    </div>
                    <div class="space-y-2">
                        <label for="password-confirm" class="text-xs font-semibold uppercase tracking-wider text-muted-foreground">${msg("passwordConfirm")}</label>
                        <div class="relative group">
                            <div class="absolute left-3 top-2.5 text-muted-foreground transition-colors group-focus-within:text-primary">
                                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
                            </div>
                            <input type="password" id="password-confirm" name="password-confirm"
                                   class="w-full pl-10 pr-10 py-2 bg-secondary/30 border border-border rounded-xl text-sm transition-all focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary/30" />
                            <button type="button" onclick="togglePasswordVisibility('password-confirm', this)" class="absolute right-3 top-2.5 text-muted-foreground hover:text-primary transition-colors">
                                <svg class="eye-icon" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                                <svg class="eye-off-icon hidden" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 1l22 22M9.88 9.88A3 3 0 1 0 14.12 14.12"/><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/></svg>
                            </button>
                        </div>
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
            </#if>

            <div class="pt-4">
                <button type="submit" class="w-full h-11 bg-primary text-primary-foreground text-sm font-bold rounded-xl shadow-lg shadow-primary/20 transition-all hover:scale-[1.01] hover:shadow-primary/30 active:scale-[0.99] flex items-center justify-center gap-2">
                    ${msg("doRegister")}
                    <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
                </button>
            </div>
            
            <div class="text-center pt-2">
                <a href="${url.loginUrl}" class="text-xs font-bold uppercase tracking-wider text-primary hover:underline">
                    ${kcSanitize(msg("backToLogin"))?no_esc}
                </a>
            </div>
        </form>
    </#if>
</@layout.registrationLayout>
