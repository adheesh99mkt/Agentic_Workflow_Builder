import * as React from "react";
import { X } from "lucide-react";
import { cn } from "../../lib/utils";


export interface ModalProps {
    open: boolean;
    onClose: () => void;
    children: React.ReactNode;
    size?: "sm" | "default" | "lg" | "xl" | "full";
    closeOnOverlayClick?: boolean;
    showCloseButton?: boolean;
}

const Modal: React.FC<ModalProps> = ({
    open,
    onClose,
    children,
    size = "default",
    closeOnOverlayClick = true,
    showCloseButton = true,
}) => {
    React.useEffect(() => {
        if (open) {
            document.body.style.overflow = "hidden";
        } else {
            document.body.style.overflow = "unset";
        }

        return () => {
            document.body.style.overflow = "unset";
        };
    }, [open]);

    React.useEffect(() => {
        const handleEscape = (e: KeyboardEvent) => {
            if (e.key === "Escape" && open) {
                onClose();
            }
        };

        document.addEventListener("keydown", handleEscape);
        return () => document.removeEventListener("keydown", handleEscape);
    }, [open, onClose]);

    if (!open) return null;

    const sizes = {
        sm: "max-w-md",
        default: "max-w-lg",
        lg: "max-w-2xl",
        xl: "max-w-4xl",
        full: "max-w-7xl",
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
            {/* Overlay */}
            <div
                className="fixed inset-0 bg-black/50 backdrop-blur-sm transition-opacity"
                onClick={closeOnOverlayClick ? onClose : undefined}
            />

            {/* Modal Content */}
            <div
                className={cn(
                    "relative z-50 w-full bg-white dark:bg-slate-800 rounded-lg shadow-xl",
                    "max-h-[90vh] overflow-hidden flex flex-col",
                    "animate-in fade-in-0 zoom-in-95 duration-200",
                    sizes[size]
                )}
                onClick={(e) => e.stopPropagation()}
            >
                {showCloseButton && (
                    <button
                        onClick={onClose}
                        className="absolute right-4 top-4 z-10 rounded-sm opacity-70 ring-offset-background transition-opacity hover:opacity-100 focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2"
                    >
                        <X className="h-5 w-5 text-slate-600 dark:text-slate-400" />
                        <span className="sr-only">Close</span>
                    </button>
                )}

                {children}
            </div>
        </div>
    );
};

Modal.displayName = "Modal";

export interface ModalHeaderProps extends React.HTMLAttributes<HTMLDivElement> {
    icon?: React.ReactNode;
}

const ModalHeader = React.forwardRef<HTMLDivElement, ModalHeaderProps>(
    ({ className, icon, children, ...props }, ref) => {
        return (
            <div
                ref={ref}
                className={cn(
                    "flex items-center gap-3 px-6 py-4 border-b border-slate-200 dark:border-slate-700",
                    className
                )}
                {...props}
            >
                {icon && <span className="text-primary flex-shrink-0">{icon}</span>}
                {children}
            </div>
        );
    }
);

ModalHeader.displayName = "ModalHeader";

const ModalTitle = React.forwardRef<HTMLHeadingElement, React.HTMLAttributes<HTMLHeadingElement>>(
    ({ className, ...props }, ref) => {
        return (
            <h2
                ref={ref}
                className={cn("text-lg font-semibold text-slate-900 dark:text-slate-100", className)}
                {...props}
            />
        );
    }
);

ModalTitle.displayName = "ModalTitle";

const ModalDescription = React.forwardRef<HTMLParagraphElement, React.HTMLAttributes<HTMLParagraphElement>>(
    ({ className, ...props }, ref) => {
        return (
            <p
                ref={ref}
                className={cn("text-sm text-slate-600 dark:text-slate-400 mt-1", className)}
                {...props}
            />
        );
    }
);

ModalDescription.displayName = "ModalDescription";

const ModalBody = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
    ({ className, ...props }, ref) => {
        return (
            <div
                ref={ref}
                className={cn("flex-1 overflow-y-auto px-6 py-4", className)}
                {...props}
            />
        );
    }
);

ModalBody.displayName = "ModalBody";

export interface ModalFooterProps extends React.HTMLAttributes<HTMLDivElement> {
    align?: "left" | "center" | "right" | "between";
}

const ModalFooter = React.forwardRef<HTMLDivElement, ModalFooterProps>(
    ({ className, align = "right", ...props }, ref) => {
        const alignments = {
            left: "justify-start",
            center: "justify-center",
            right: "justify-end",
            between: "justify-between",
        };

        return (
            <div
                ref={ref}
                className={cn(
                    "flex items-center gap-3 px-6 py-4 border-t border-slate-200 dark:border-slate-700",
                    alignments[align],
                    className
                )}
                {...props}
            />
        );
    }
);

ModalFooter.displayName = "ModalFooter";

export { Modal, ModalHeader, ModalTitle, ModalDescription, ModalBody, ModalFooter };
