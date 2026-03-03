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
            default: `bg-${themeColors.primary}/10 text-${themeColors.primary} border-${themeColors.primary}/20`,
            warning: `bg-${themeColors.warning}/10 text-${themeColors.warning} border-${themeColors.warning}/20`,
            success: `bg-${themeColors.success}/10 text-${themeColors.success} border-${themeColors.success}/20`,
            error: `bg-${themeColors.error}/10 text-${themeColors.error} border-${themeColors.error}/20`,
            info: `bg-${themeColors.info}/10 text-${themeColors.info} border-${themeColors.info}/20`,
            secondary: `bg-${themeColors.secondary} text-${themeColors.secondaryForeground} border-${themeColors.secondary}`,
            outline: `bg-transparent text-${themeColors.secondaryForeground} border-${themeColors.secondary}`,
        };

        const sizes = {
            sm: "text-xs px-2 py-0.5 gap-1",
            default: "text-sm px-2.5 py-1 gap-1.5",
            lg: "text-base px-3 py-1.5 gap-2",
        };

        const dotColors = {
            default: themeColors.primary,
            success: themeColors.success,
            warning: themeColors.warning,
            error: themeColors.error,
            info: themeColors.info,
            secondary: themeColors.secondary,
            outline: themeColors.secondary,
        };

        return (
            <div
                ref={ref}
                className={cn(
                    "inline-flex items-center font-medium rounded-md border",
                    variants[variant],
                    sizes[size],
                    className
                )}
                {...props}
            >
                {dot && (
                    <span className={cn("h-2 w-2 rounded-md flex-shrink-0", dotColors[variant])} />
                )}
                {icon && <span className="flex-shrink-0">{icon}</span>}
                {children}
            </div>
        );
    }
);

Badge.displayName = "Badge";

export { Badge };
