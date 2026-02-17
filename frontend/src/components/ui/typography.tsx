import { cn } from "../../lib/utils"

// Simple typography components
export const H1 = ({ className, ...props }: React.HTMLAttributes<HTMLHeadingElement>) => (
    <h1 className={cn("text-3xl text-balanced font-normal text-foreground", className)} {...props} />
)

export const H2 = ({ className, ...props }: React.HTMLAttributes<HTMLHeadingElement>) => (
    <h2 className={cn("text-2xl text-balanced font-normal text-foreground", className)} {...props} />
)

export const H3 = ({ className, ...props }: React.HTMLAttributes<HTMLHeadingElement>) => (
    <h3 className={cn("text-xl text-balanced font-normal text-foreground", className)} {...props} />
)

export const H4 = ({ className, ...props }: React.HTMLAttributes<HTMLHeadingElement>) => (
    <h4 className={cn("text-lg text-balanced font-normal text-foreground", className)} {...props} />
)

export const P = ({ className, ...props }: React.HTMLAttributes<HTMLParagraphElement>) => (
    <p className={cn("text-base font-normal text-foreground text-balance", className)} {...props} />
)

export const Small = ({ className, ...props }: React.HTMLAttributes<HTMLElement>) => (
    <small className={cn("text-sm text-muted-foreground", className)} {...props} />
)

export const Label = ({ className, required, children, ...props }: React.LabelHTMLAttributes<HTMLLabelElement> & { required?: boolean }) => (
    <label
        className={cn(
            "text-sm text-balanced font-normal text-foreground",
            required && "after:content-['*'] after:ml-0.5 after:text-destructive",
            className
        )}
        {...props}
    >
        {children}
    </label>
)