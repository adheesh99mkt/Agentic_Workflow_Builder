<#import "template.ftl" as layout>
<@layout.registrationLayout displayInfo=true; section>
    <#if section = "header">
        ${msg("updatePasswordTitle")}
    <#elseif section = "form">
        <form id="kc-passwd-update-form" class="space-y-6" action="${url.loginAction}" method="post">
            <input type="text" id="username" name="username" value="${username}" style="display:none;" autocomplete="username" readonly />
            <input type="password" id="password" name="password" style="display:none;" autocomplete="current-password" readonly />

            <div class="space-y-4">
                <div class="space-y-2">
                    <label for="password-new" class="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                        ${msg("passwordNew")}
                    </label>
                    <div class="relative group">
                        <div class="absolute left-3 top-2.5 text-muted-foreground transition-colors group-focus-within:text-primary">
                            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
                        </div>
                        <input type="password" id="password-new" name="password-new" class="w-full pl-10 pr-4 py-2 bg-secondary/30 border border-border rounded-xl text-sm transition-all focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary/30" autocomplete="new-password" autofocus />
                    </div>
                </div>

                <div class="space-y-2">
                    <label for="password-confirm" class="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                        ${msg("passwordConfirm")}
                    </label>
                    <div class="relative group">
                        <div class="absolute left-3 top-2.5 text-muted-foreground transition-colors group-focus-within:text-primary">
                            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
                        </div>
                        <input type="password" id="password-confirm" name="password-confirm" class="w-full pl-10 pr-4 py-2 bg-secondary/30 border border-border rounded-xl text-sm transition-all focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary/30" autocomplete="new-password" />
                    </div>
                </div>
            </div>

            <div id="kc-form-buttons" class="pt-4">
                <button type="submit" class="w-full h-11 bg-primary text-primary-foreground text-sm font-bold rounded-xl shadow-lg shadow-primary/20 transition-all hover:scale-[1.01] hover:shadow-primary/30 active:scale-[0.99] flex items-center justify-center gap-2">
                    ${msg("doSubmit")}
                </button>
            </div>
        </form>
    </#if>
</@layout.registrationLayout>
