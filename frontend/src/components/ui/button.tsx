import * as React from "react"
import { cn } from "../../lib/utils"
import { themeVariants } from "../../lib/theme-utils"

export interface ButtonProps
    extends React.ButtonHTMLAttributes<HTMLButtonElement> {
    variant?: "default" | "destructive" | "outline" | "secondary" | "ghost" | "link"
    size?: "default" | "sm" | "lg" | "icon"
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
    ({ className, variant = "default", size = "default", ...props }, ref) => {

        // Base styles
        const baseStyles = "inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium text-balance font-thin rounded-md mt-2 transition-all ring-offset-background transition-colors touch-manipulation select-none min-h-11 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50"

        // Variants using theme-aware classes
        const variants = {
            default: themeVariants.button.primary,
            destructive: themeVariants.button.destructive,
            outline: themeVariants.button.outline,
            secondary: themeVariants.button.secondary,
            ghost: themeVariants.button.ghost,
            link: themeVariants.button.link,
        }

        // Sizes
        const sizes = {
            default: "h-11 px-4 py-2",
            sm: "h-11 rounded-md px-3",
            lg: "h-12 rounded-md px-8",
            icon: "h-11 w-11",
        }

        return (
            <button
                className={cn(baseStyles, variants[variant], sizes[size], className)}
                ref={ref}
                {...props}
            />
        )
    }
)
Button.displayName = "Button"

export { Button }
