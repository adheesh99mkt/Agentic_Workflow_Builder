import * as React from "react";
import { cn } from "../../lib/utils";

export interface ToggleProps extends Omit<React.InputHTMLAttributes<HTMLInputElement>, 'onChange' | 'size'> {
    checked?: boolean;
    onChange?: (checked: boolean) => void;
    label?: string;
    description?: string;
    size?: "sm" | "default" | "lg";
    disabled?: boolean;
}

const Toggle = React.forwardRef<HTMLInputElement, ToggleProps>(
    ({ className, checked, onChange, label, description, size = "default", disabled, id, ...props }, ref) => {
        const [internalChecked, setInternalChecked] = React.useState(checked || false);
        // eslint-disable-next-line react-hooks/rules-of-hooks
        const inputId = id || React.useId();

        React.useEffect(() => {
            if (checked !== undefined) {
                setInternalChecked(checked);
            }
        }, [checked]);

        const handleToggle = () => {
            if (disabled) return;
            const newValue = !internalChecked;
            setInternalChecked(newValue);
            onChange?.(newValue);
        };

        const sizes = {
            sm: {
                track: "h-5 w-9",
                thumb: "h-4 w-4",
                translate: "translate-x-4",
            },
            default: {
                track: "h-6 w-11",
                thumb: "h-5 w-5",
                translate: "translate-x-5",
            },
            lg: {
                track: "h-7 w-14",
                thumb: "h-6 w-6",
                translate: "translate-x-7",
            },
        };

        return (
            <div className={cn("flex items-start gap-3", className)}>
                <button
                    type="button"
                    role="switch"
                    aria-checked={internalChecked}
                    aria-labelledby={label ? inputId : undefined}
                    onClick={handleToggle}
                    disabled={disabled}
                    className={cn(
                        "relative inline-flex shrink-0 cursor-pointer rounded-md border-2 border-transparent transition-colors duration-200 ease-in-out",
                        "focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 focus:ring-offset-white dark:focus:ring-offset-slate-900",
                        sizes[size].track,
                        internalChecked
                            ? "bg-primary"
                            : "bg-slate-200 dark:bg-slate-700",
                        disabled && "opacity-50 cursor-not-allowed"
                    )}
                >
                    <span
                        className={cn(
                            "pointer-events-none inline-block transform rounded-md bg-white shadow-lg ring-0 transition duration-200 ease-in-out",
                            sizes[size].thumb,
                            internalChecked ? sizes[size].translate : "translate-x-0"
                        )}
                    />
                </button>

                {/* Hidden checkbox for form compatibility */}
                <input
                    ref={ref}
                    type="checkbox"
                    id={inputId}
                    checked={internalChecked}
                    onChange={(e) => {
                        setInternalChecked(e.target.checked);
                        onChange?.(e.target.checked);
                    }}
                    disabled={disabled}
                    className="sr-only"
                    {...props}
                />

                {(label || description) && (
                    <div className="flex flex-col">
                        {label && (
                            <label
                                htmlFor={inputId}
                                className={cn(
                                    "text-sm font-medium text-slate-900 dark:text-slate-100",
                                    disabled ? "opacity-50 cursor-not-allowed" : "cursor-pointer"
                                )}
                            >
                                {label}
                            </label>
                        )}
                        {description && (
                            <span className="text-sm text-slate-600 dark:text-slate-400">
                                {description}
                            </span>
                        )}
                    </div>
                )}
            </div>
        );
    }
);

Toggle.displayName = "Toggle";

export { Toggle };
