import * as React from "react"
import { cn } from "../../lib/utils"

export interface TextareaProps
    extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
    resize?: "none" | "both" | "horizontal" | "vertical" | "auto"
}

const Textarea = React.forwardRef<HTMLTextAreaElement, TextareaProps>(
    ({ className, resize = "vertical", ...props }, ref) => {
        const resizeClasses = {
            none: "resize-none",
            both: "resize",
            horizontal: "resize-x",
            vertical: "resize-y",
            auto: "resize"
        }

        return (
            <textarea
                className={cn(
                    "flex min-h-[80px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50",
                    resizeClasses[resize],
                    className
                )}
                ref={ref}
                {...props}
            />
        )
    }
)
Textarea.displayName = "Textarea"

export { Textarea }