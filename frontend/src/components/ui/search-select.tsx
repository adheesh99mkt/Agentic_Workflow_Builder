import * as React from "react";
import { Search, X, Check } from "lucide-react";
import { cn } from "../../lib/utils";

export interface SearchSelectOption {
  value: string;
  label: string;
  icon?: React.ReactNode;
  disabled?: boolean;
}

export interface SearchSelectProps extends Omit<React.SelectHTMLAttributes<HTMLSelectElement>, 'onChange'> {
  options: SearchSelectOption[];
  value?: string;
  onChange?: (value: string) => void;
  placeholder?: string;
  error?: string;
  label?: string;
  required?: boolean;
  icon?: React.ReactNode;
  searchable?: boolean;
  disabled?: boolean;
}

const SearchSelect = React.forwardRef<HTMLDivElement, SearchSelectProps>(
  ({ 
    className, 
    options, 
    value, 
    onChange, 
    placeholder, 
    error, 
    label, 
    required, 
    icon, 
    searchable = true,
    disabled,
    ...props 
  }) => {
    const [isOpen, setIsOpen] = React.useState(false);
    const [selectedValue, setSelectedValue] = React.useState(value || "");
    const [searchTerm, setSearchTerm] = React.useState("");
    const containerRef = React.useRef<HTMLDivElement>(null);
    const searchInputRef = React.useRef<HTMLInputElement>(null);

    const selectedOption = options.find(opt => opt.value === selectedValue);

    React.useEffect(() => {
      if (value !== undefined) {
        setSelectedValue(value);
      }
    }, [value]);

    React.useEffect(() => {
      const handleClickOutside = (event: MouseEvent) => {
        if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
          setIsOpen(false);
        }
      };

      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const handleSelect = (optionValue: string) => {
      setSelectedValue(optionValue);
      onChange?.(optionValue);
      setIsOpen(false);
      setSearchTerm("");
    };

    const filteredOptions = React.useMemo(() => {
      if (!searchTerm) return options;
      return options.filter(option =>
        option.label.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }, [options, searchTerm]);

    const handleOpen = (e: React.MouseEvent) => {
      e.stopPropagation(); // Prevent event bubbling to document
      if (disabled) return;
      setIsOpen(!isOpen);
      if (!isOpen) {
        setTimeout(() => searchInputRef.current?.focus(), 0);
      }
    };

    return (
      <div className="w-full" ref={containerRef}>
        {label && (
          <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">
            {label}
            {required && <span className="text-red-500 ml-1">*</span>}
          </label>
        )}

        <div className="relative">
          {/* Hidden native select for form compatibility */}
          <select
            value={selectedValue}
            onChange={(e) => handleSelect(e.target.value)}
            className="sr-only"
            disabled={disabled}
            {...props}
          >
            <option value="">{placeholder || "Select..."}</option>
            {options.map((opt) => (
              <option key={opt.value} value={opt.value} disabled={opt.disabled}>
                {opt.label}
              </option>
            ))}
          </select>

          {/* Custom select button */}
          <button
            type="button"
            onClick={handleOpen}
            className={cn(
              "w-full min-h-11 px-3 py-2 text-left bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded-md shadow-sm",
              "focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent",
              "hover:border-slate-400 dark:hover:border-slate-500 transition-colors",
              "flex items-center justify-between gap-2",
              error && "border-red-500 focus:ring-red-500",
              disabled && "opacity-50 cursor-not-allowed bg-slate-50 dark:bg-slate-900",
              className
            )}
            disabled={disabled}
          >
            <div className="flex items-center gap-2 flex-1 truncate">
              {icon && <span className="flex-shrink-0 text-slate-500 dark:text-slate-400">{icon}</span>}
              <span className={cn(
                "truncate text-sm",
                selectedOption ? "text-slate-900 dark:text-slate-100" : "text-slate-500 dark:text-slate-400"
              )}>
                {selectedOption?.label || placeholder || "Select..."}
              </span>
            </div>
            <span className="flex-shrink-0">
              <svg
                className="h-4 w-4 text-slate-500 dark:text-slate-400 transition-transform"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d={isOpen ? "M5 15l7-7 7 7" : "M19 9l-7 7-7-7"}
                />
              </svg>
            </span>
          </button>

          {/* Dropdown menu */}
          {isOpen && (
            <div className="absolute z-50 w-full mt-1 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-md shadow-lg max-h-60 overflow-hidden">
              {searchable && (
                <div className="p-2 border-b border-slate-200 dark:border-slate-700">
                  <div className="relative">
                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-500 dark:text-slate-400" />
                    <input
                      ref={searchInputRef}
                      type="text"
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      onClick={(e) => e.stopPropagation()} // Prevent event bubbling
                      placeholder="Search..."
                      className="w-full h-9 pl-10 pr-8 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-sm focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                    />
                    {searchTerm && (
                      <button
                        type="button"
                        onClick={() => setSearchTerm("")}
                        className="absolute right-2 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200 transition-colors"
                      >
                        <X className="h-4 w-4" />
                      </button>
                    )}
                  </div>
                </div>
              )}
              
              <div className="max-h-40 overflow-y-auto">
                {filteredOptions.length === 0 ? (
                  <div className="px-3 py-2 text-sm text-slate-500 dark:text-slate-400">
                    No options available
                  </div>
                ) : (
                  filteredOptions.map((option) => (
                    <button
                      key={option.value}
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation(); // Prevent event bubbling
                        if (!option.disabled) handleSelect(option.value);
                      }}
                      disabled={option.disabled}
                      className={cn(
                        "w-full px-3 py-2 text-left text-sm flex items-center justify-between gap-2",
                        "hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors",
                        option.disabled && "opacity-50 cursor-not-allowed",
                        selectedValue === option.value && "bg-primary/10 dark:bg-primary/20"
                      )}
                    >
                      <div className="flex items-center gap-2 flex-1 truncate">
                        {option.icon && <span className="flex-shrink-0">{option.icon}</span>}
                        <span className="truncate text-slate-900 dark:text-slate-100">{option.label}</span>
                      </div>
                      {selectedValue === option.value && (
                        <Check className="h-4 w-4 text-primary text-semibold flex-shrink-0" />
                      )}
                    </button>
                  ))
                )}
              </div>
            </div>
          )}
        </div>

        {error && (
          <p className="mt-1.5 text-sm text-red-600 dark:text-red-400">{error}</p>
        )}
      </div>
    );
  }
);

SearchSelect.displayName = "SearchSelect";

export { SearchSelect };