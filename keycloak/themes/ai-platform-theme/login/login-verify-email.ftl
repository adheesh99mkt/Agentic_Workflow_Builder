<#import "template.ftl" as layout>
<@layout.registrationLayout displayInfo=true; section>
    <#if section = "header">
        ${msg("emailVerifyTitle")}
    <#elseif section = "form">
        <div class="text-center space-y-4">
            <div class="flex justify-center">
                <div class="w-16 h-16 rounded-full flex items-center justify-center" style="background-color: hsl(var(--primary) / 0.1); color: hsl(var(--primary))">
                    <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
                </div>
            </div>
            <p class="text-sm text-muted-foreground">
                ${msg("emailVerifyInstruction1", user.email)}
            </p>
        </div>
    <#elseif section = "info">
        <div class="pt-6 border-t border-border">
            <p class="text-xs text-muted-foreground mb-4">
                ${msg("emailVerifyInstruction2")}
                <br>
                <a href="${url.loginAction}" class="text-primary font-bold hover:underline">${msg("doClickHere")}</a> ${msg("emailVerifyInstruction3")}
            </p>
        </div>
    </#if>
</@layout.registrationLayout>
