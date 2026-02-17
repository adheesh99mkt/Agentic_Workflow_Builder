import * as React from "react";
import { cn } from "../../lib/utils";
import { themeVariants, themeColors } from "../../lib/theme-utils";

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
    variant?: "default" | "outlined" | "elevated" | "ghost";
    padding?: "none" | "sm" | "default" | "lg";
    hover?: boolean;
    clickable?: boolean;
}

const Card = React.forwardRef<HTMLDivElement, CardProps>(
    ({ className, variant = "default", padding = "default", hover = false, clickable = false, ...props }, ref) => {
        const variants = {
            default: themeVariants.card.default,
            outlined: themeVariants.card.outlined,
            elevated: themeVariants.card.elevated,
            ghost: themeVariants.card.ghost,
        };

        const paddings = {
            none: "p-0",
            sm: "p-3",
            default: "p-4",
            lg: "p-6",
        };

        return (
            <div
                ref={ref}
                className={cn(
                    "rounded-lg transition-all",
                    variants[variant],
                    paddings[padding],
                    hover && `hover:shadow-md ${themeColors.border.primary}`,
                    clickable && "cursor-pointer active:scale-[0.98]",
                    className
                )}
                {...props}
            />
        );
    }
);

Card.displayName = "Card";

export interface CardHeaderProps extends React.HTMLAttributes<HTMLDivElement> {
    icon?: React.ReactNode;
    action?: React.ReactNode;
}

const CardHeader = React.forwardRef<HTMLDivElement, CardHeaderProps>(
    ({ className, icon, action, children, ...props }, ref) => {
        return (
            <div
                ref={ref}
                className={cn("flex items-center justify-between gap-3 mb-4", className)}
                {...props}
            >
                <div className="flex items-center gap-3 flex-1">
                    {icon && <span className="text-primary flex-shrink-0">{icon}</span>}
                    {children}
                </div>
                {action && <div className="flex-shrink-0">{action}</div>}
            </div>
        );
    }
);

CardHeader.displayName = "CardHeader";

export interface CardTitleProps extends React.HTMLAttributes<HTMLHeadingElement> {
    size?: "sm" | "default" | "lg";
}

const CardTitle = React.forwardRef<HTMLHeadingElement, CardTitleProps>(
    ({ className, size = "default", ...props }, ref) => {
        const sizes = {
            sm: "text-sm font-semibold",
            default: "text-base font-semibold",
            lg: "text-lg font-bold",
        };

        return (
            <h3
                ref={ref}
                className={cn("leading-tight", sizes[size], className)}
                {...props}
            />
        );
    }
);

CardTitle.displayName = "CardTitle";

const CardDescription = React.forwardRef<HTMLParagraphElement, React.HTMLAttributes<HTMLParagraphElement>>(
    ({ className, ...props }, ref) => {
        return (
            <p
                ref={ref}
                className={cn("text-sm", className)}
                {...props}
            />
        );
    }
);

CardDescription.displayName = "CardDescription";

const CardContent = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
    ({ className, ...props }, ref) => {
        return <div ref={ref} className={cn("", className)} {...props} />;
    }
);

CardContent.displayName = "CardContent";

const CardFooter = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
    ({ className, ...props }, ref) => {
        return (
            <div
                ref={ref}
                className={cn("flex items-center justify-end gap-2 mt-4 pt-4 border-t", className)}
                {...props}
            />
        );
    }
);

CardFooter.displayName = "CardFooter";

export { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter };
