import * as React from "react";
import { cn } from "../../lib/utils";
import { themeColors } from "../../lib/theme-utils";

export interface BadgeProps extends React.HTMLAttributes<HTMLDivElement> {
    variant?: "default" | "success" | "warning" | "error" | "info" | "secondary" | "outline";
    size?: "sm" | "default" | "lg";
    icon?: React.ReactNode;
    dot?: boolean;
}

const Badge = React.forwardRef<HTMLDivElement, BadgeProps>(
    ({ className, variant = "default", size = "default", icon, dot, children, ...props }, ref) => {
        const variants = {
            default: `${themeColors.bg.primary}/10 ${themeColors.text.primary} ${themeColors.border.primary}/20`,
            success: `${themeColors.bg.success}/10 ${themeColors.text.success} ${themeColors.border.success}/20`,
            warning: `${themeColors.bg.warning}/10 ${themeColors.text.warning} ${themeColors.border.warning}/20`,
            error: `${themeColors.bg.error}/10 ${themeColors.text.error} ${themeColors.border.error}/20`,
            info: `${themeColors.bg.info}/10 ${themeColors.text.info} ${themeColors.border.info}/20`,
            secondary: `${themeColors.bg.secondary} ${themeColors.text.secondary} ${themeColors.border.primary}`,
            outline: `bg-transparent ${themeColors.text.secondary} ${themeColors.border.primary}`,
        };

        const sizes = {
            sm: "text-xs px-2 py-0.5 gap-1",
            default: "text-sm px-2.5 py-1 gap-1.5",
            lg: "text-base px-3 py-1.5 gap-2",
        };

        const dotColors = {
            default: themeColors.bg.primary,
            success: themeColors.bg.success,
            warning: themeColors.bg.warning,
            error: themeColors.bg.error,
            info: themeColors.bg.info,
            secondary: themeColors.bg.secondary,
            outline: themeColors.bg.secondary,
        };

        return (
            <div
                ref={ref}
                className={cn(
                    "inline-flex items-center font-medium rounded-full border",
                    variants[variant],
                    sizes[size],
                    className
                )}
                {...props}
            >
                {dot && (
                    <span className={cn("h-2 w-2 rounded-full flex-shrink-0", dotColors[variant])} />
                )}
                {icon && <span className="flex-shrink-0">{icon}</span>}
                {children}
            </div>
        );
    }
);

Badge.displayName = "Badge";

export { Badge };
