import * as React from "react";
import { Search, X } from "lucide-react";
import { cn } from "../../lib/utils";
import { themeVariants } from "../../lib/theme-utils";

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
    error?: string;
    label?: string;
    labelClassName?: string;
    helperText?: string;
    iconLeft?: React.ReactNode;
    iconRight?: React.ReactNode;
}

const Input = React.forwardRef<HTMLInputElement, InputProps>(
    ({ className, type, error, label, labelClassName, helperText, iconLeft=null, iconRight=null, required, ...props }, ref) => {
        return (
            <div className="w-full">
                {label && (
                    <label className={cn(
                        "block text-base font-medium mb-1.5",
                        labelClassName
                    )}>
                        {label}
                        {required && <span className="ml-1">*</span>}
                    </label>
                )}

                <div className="relative">
                    {iconLeft && (
                        <div className="absolute left-3 top-1/2 -translate-y-1/2">
                            {iconLeft}
                        </div>
                    )}

                    <input
                        type={type}
                        className={cn(
                            "flex h-11 w-full rounded-md px-3 py-2 text-sm",
                            themeVariants.input.default,
                            error && themeVariants.input.error,
                            iconLeft && "pl-10",
                            iconRight && "pr-10",
                            className
                        )}
                        ref={ref}
                        required={required}
                        {...props}
                    />

                    {iconRight && (
                        <div className="absolute right-3 top-1/2 -translate-y-1/2">
                            {iconRight}
                        </div>
                    )}
                </div>

                {helperText && !error && (
                    <p className="mt-1.5 text-sm">{helperText}</p>
                )}

                {error && (
                    <p className="mt-1.5 text-sm">{error}</p>
                )}
            </div>
        );
    }
);

Input.displayName = "Input";

export interface SearchBoxProps extends Omit<InputProps, 'type' | 'icon'> {
    onClear?: () => void;
    showClearButton?: boolean;
}

const SearchBox = React.forwardRef<HTMLInputElement, SearchBoxProps>(
    ({ className, value, onChange, onClear, showClearButton = true, placeholder = "Search...", ...props }, ref) => {
        const [internalValue, setInternalValue] = React.useState(value || "");

        React.useEffect(() => {
            if (value !== undefined) {
                setInternalValue(value);
            }
        }, [value]);

        const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
            setInternalValue(e.target.value);
            onChange?.(e);
        };

        const handleClear = () => {
            setInternalValue("");
            onClear?.();
            // Trigger onChange with empty value
            const event = { target: { value: "" } } as React.ChangeEvent<HTMLInputElement>;
            onChange?.(event);
        };

        return (
            <div className="relative w-full">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4" />

                <input
                    ref={ref}
                    type="search"
                    value={internalValue}
                    onChange={handleChange}
                    placeholder={placeholder}
                    className={cn(
                        "flex h-11 w-full rounded-md pl-10 pr-10 py-2 text-sm",
                        themeVariants.input.default,
                        className
                    )}
                    {...props}
                />

                {showClearButton && internalValue && (
                    <button
                        type="button"
                        onClick={handleClear}
                        className="absolute right-3 top-1/2 -translate-y-1/2 transition-colors"
                    >
                        <X className="h-4 w-4" />
                    </button>
                )}
            </div>
        );
    }
);

SearchBox.displayName = "SearchBox";

export { Input, SearchBox };
