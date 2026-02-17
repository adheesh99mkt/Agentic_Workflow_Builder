/* eslint-disable @typescript-eslint/no-explicit-any */
import * as React from "react";
import {
    useReactTable,
    getCoreRowModel,
    getSortedRowModel,
    getPaginationRowModel,
    getFilteredRowModel,
    ColumnDef,
    flexRender,
    SortingState,
    ColumnFiltersState,
    PaginationState,
} from "@tanstack/react-table";
import { ChevronDown, ChevronUp, ChevronsUpDown, ChevronLeft, ChevronRight, ChevronsLeft, ChevronsRight } from "lucide-react";
import { cn } from "../../lib/utils";
import { Button } from "./button";

// ============================================================
// Table Props with Pagination
// ============================================================

export interface TableProps<T> {
    columns: ColumnDef<T, any>[];
    data: T[];
    // Pagination
    pagination?: boolean;
    pageSize?: number;
    pageSizeOptions?: number[];
    // Styling
    maxHeight?: string;
    striped?: boolean;
    hoverable?: boolean;
    bordered?: boolean;
    compact?: boolean;
    stickyHeader?: boolean;
    // State
    loading?: boolean;
    emptyMessage?: string;
    // Callbacks
    onRowClick?: (row: T) => void;
}

// ============================================================
// Main Table Component with TanStack Table
// ============================================================

function Table<T>({
    columns,
    data,
    pagination = false,
    pageSize = 10,
    pageSizeOptions = [10, 25, 50, 100],
    maxHeight,
    striped = false,
    hoverable = true,
    bordered = true,
    compact = false,
    stickyHeader = true,
    loading = false,
    emptyMessage = "No data available",
    onRowClick,
}: TableProps<T>) {
    const [sorting, setSorting] = React.useState<SortingState>([]);
    const [columnFilters, setColumnFilters] = React.useState<ColumnFiltersState>([]);
    const [paginationState, setPaginationState] = React.useState<PaginationState>({
        pageIndex: 0,
        pageSize: pageSize,
    });

    const table = useReactTable({
        data,
        columns,
        state: {
            sorting,
            columnFilters,
            pagination: paginationState,
        },
        onSortingChange: setSorting,
        onColumnFiltersChange: setColumnFilters,
        onPaginationChange: setPaginationState,
        getCoreRowModel: getCoreRowModel(),
        getSortedRowModel: getSortedRowModel(),
        getFilteredRowModel: getFilteredRowModel(),
        getPaginationRowModel: pagination ? getPaginationRowModel() : undefined,
        manualPagination: false,
    });

    const renderSortIcon = (isSorted: false | "asc" | "desc") => {
        if (isSorted === "asc") {
            return <ChevronUp className="h-4 w-4 text-primary" />;
        }
        if (isSorted === "desc") {
            return <ChevronDown className="h-4 w-4 text-primary" />;
        }
        return <ChevronsUpDown className="h-4 w-4 text-slate-400" />;
    };

    return (
        <div className="w-full space-y-4">
            {/* Table Container */}
            <div
                className={cn(
                    "w-full overflow-auto rounded-lg",
                    bordered && "border border-slate-200 dark:border-slate-700"
                )}
                style={{ maxHeight }}
            >
                <table className="w-full border-collapse">
                    <thead
                        className={cn(
                            "bg-slate-50 dark:bg-slate-800 text-slate-700 dark:text-slate-300",
                            stickyHeader && "sticky top-0 z-10"
                        )}
                    >
                        {table.getHeaderGroups().map((headerGroup) => (
                            <tr key={headerGroup.id}>
                                {headerGroup.headers.map((header) => (
                                    <th
                                        key={header.id}
                                        style={{
                                            width: header.getSize() !== 150 ? header.getSize() : undefined,
                                        }}
                                        className={cn(
                                            "font-semibold text-sm border-b border-slate-200 dark:border-slate-700 text-left",
                                            compact ? "px-3 py-2" : "px-4 py-3"
                                        )}
                                    >
                                        {header.isPlaceholder ? null : (
                                            <div
                                                className={cn(
                                                    "flex items-center gap-2",
                                                    header.column.getCanSort() && "cursor-pointer select-none hover:text-primary transition-colors"
                                                )}
                                                onClick={header.column.getToggleSortingHandler()}
                                            >
                                                {flexRender(
                                                    header.column.columnDef.header,
                                                    header.getContext()
                                                )}
                                                {header.column.getCanSort() && (
                                                    <span>{renderSortIcon(header.column.getIsSorted())}</span>
                                                )}
                                            </div>
                                        )}
                                    </th>
                                ))}
                            </tr>
                        ))}
                    </thead>

                    <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
                        {loading ? (
                            <tr>
                                <td
                                    colSpan={columns.length}
                                    className="px-4 py-12 text-center text-slate-600 dark:text-slate-400"
                                >
                                    <div className="flex items-center justify-center gap-3">
                                        <div className="h-5 w-5 animate-spin rounded-full border-2 border-primary border-t-transparent"></div>
                                        <span>Loading...</span>
                                    </div>
                                </td>
                            </tr>
                        ) : table.getRowModel().rows.length === 0 ? (
                            <tr>
                                <td
                                    colSpan={columns.length}
                                    className="px-4 py-12 text-center text-slate-600 dark:text-slate-400"
                                >
                                    {emptyMessage}
                                </td>
                            </tr>
                        ) : (
                            table.getRowModel().rows.map((row, index) => (
                                <tr
                                    key={row.id}
                                    onClick={() => onRowClick?.(row.original)}
                                    className={cn(
                                        "bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100",
                                        striped && index % 2 === 1 && "bg-slate-50 dark:bg-slate-800/50",
                                        hoverable && "hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors",
                                        onRowClick && "cursor-pointer"
                                    )}
                                >
                                    {row.getVisibleCells().map((cell) => (
                                        <td
                                            key={cell.id}
                                            className={cn(
                                                "text-sm",
                                                compact ? "px-3 py-2" : "px-4 py-3"
                                            )}
                                        >
                                            {flexRender(cell.column.columnDef.cell, cell.getContext())}
                                        </td>
                                    ))}
                                </tr>
                            ))
                        )}
                    </tbody>
                </table>
            </div>

            {/* Pagination Controls */}
            {pagination && !loading && data.length > 0 && (
                <div className="flex items-center justify-between px-2">
                    {/* Page Info */}
                    <div className="flex items-center gap-6 text-sm text-slate-600 dark:text-slate-400">
                        <span>
                            Showing{" "}
                            <span className="font-medium text-slate-900 dark:text-slate-100">
                                {table.getState().pagination.pageIndex * table.getState().pagination.pageSize + 1}
                            </span>{" "}
                            to{" "}
                            <span className="font-medium text-slate-900 dark:text-slate-100">
                                {Math.min(
                                    (table.getState().pagination.pageIndex + 1) * table.getState().pagination.pageSize,
                                    table.getFilteredRowModel().rows.length
                                )}
                            </span>{" "}
                            of{" "}
                            <span className="font-medium text-slate-900 dark:text-slate-100">
                                {table.getFilteredRowModel().rows.length}
                            </span>{" "}
                            results
                        </span>

                        {/* Page Size Selector */}
                        <div className="flex items-center gap-2">
                            <span>Rows per page:</span>
                            <select
                                value={table.getState().pagination.pageSize}
                                onChange={(e) => {
                                    table.setPageSize(Number(e.target.value));
                                }}
                                className="h-9 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 px-2 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-primary"
                            >
                                {pageSizeOptions.map((pageSize) => (
                                    <option key={pageSize} value={pageSize}>
                                        {pageSize}
                                    </option>
                                ))}
                            </select>
                        </div>
                    </div>

                    {/* Pagination Buttons */}
                    <div className="flex items-center gap-2">
                        <Button
                            variant="outline"
                            size="sm"
                            onClick={() => table.setPageIndex(0)}
                            disabled={!table.getCanPreviousPage()}
                        >
                            <ChevronsLeft className="h-5 w-5 text-muted-foreground group-hover:text-primary transition-colors" />
                        </Button>
                        <Button
                            variant="outline"
                            size="sm"
                            onClick={() => table.previousPage()}
                            disabled={!table.getCanPreviousPage()}
                        >
                            <ChevronLeft className="h-4 w-4" />
                        </Button>

                        <span className="flex items-center gap-1 text-sm text-slate-600 dark:text-slate-400">
                            <span>Page</span>
                            <span className="font-medium text-slate-900 dark:text-slate-100">
                                {table.getState().pagination.pageIndex + 1}
                            </span>
                            <span>of</span>
                            <span className="font-medium text-slate-900 dark:text-slate-100">
                                {table.getPageCount()}
                            </span>
                        </span>

                        <Button
                            variant="outline"
                            size="sm"
                            onClick={() => table.nextPage()}
                            disabled={!table.getCanNextPage()}
                        >
                            <ChevronRight className="h-4 w-4" />
                        </Button>
                        <Button
                            variant="outline"
                            size="sm"
                            onClick={() => table.setPageIndex(table.getPageCount() - 1)}
                            disabled={!table.getCanNextPage()}
                        >
                            <ChevronsRight className="h-4 w-4" />
                        </Button>
                    </div>
                </div>
            )}
        </div>
    );
}

Table.displayName = "Table";

// ============================================================
// Simple Table Components (for custom layouts)
// ============================================================

const TableRoot = React.forwardRef<HTMLTableElement, React.HTMLAttributes<HTMLTableElement>>(
    ({ className, ...props }, ref) => (
        <div className="w-full overflow-auto">
            <table
                ref={ref}
                className={cn("w-full caption-bottom text-sm border-collapse", className)}
                {...props}
            />
        </div>
    )
);
TableRoot.displayName = "TableRoot";

const TableHeader = React.forwardRef<HTMLTableSectionElement, React.HTMLAttributes<HTMLTableSectionElement>>(
    ({ className, ...props }, ref) => (
        <thead
            ref={ref}
            className={cn("bg-slate-50 dark:bg-slate-800", className)}
            {...props}
        />
    )
);
TableHeader.displayName = "TableHeader";

const TableBody = React.forwardRef<HTMLTableSectionElement, React.HTMLAttributes<HTMLTableSectionElement>>(
    ({ className, ...props }, ref) => (
        <tbody
            ref={ref}
            className={cn("divide-y divide-slate-200 dark:divide-slate-700", className)}
            {...props}
        />
    )
);
TableBody.displayName = "TableBody";

const TableRow = React.forwardRef<HTMLTableRowElement, React.HTMLAttributes<HTMLTableRowElement>>(
    ({ className, ...props }, ref) => (
        <tr
            ref={ref}
            className={cn(
                "border-b border-slate-200 dark:border-slate-700 transition-colors hover:bg-slate-50 dark:hover:bg-slate-800",
                className
            )}
            {...props}
        />
    )
);
TableRow.displayName = "TableRow";

const TableHead = React.forwardRef<HTMLTableCellElement, React.ThHTMLAttributes<HTMLTableCellElement>>(
    ({ className, ...props }, ref) => (
        <th
            ref={ref}
            className={cn(
                "h-12 px-4 text-left align-middle font-semibold text-slate-700 dark:text-slate-300",
                className
            )}
            {...props}
        />
    )
);
TableHead.displayName = "TableHead";

const TableCell = React.forwardRef<HTMLTableCellElement, React.TdHTMLAttributes<HTMLTableCellElement>>(
    ({ className, ...props }, ref) => (
        <td
            ref={ref}
            className={cn("p-4 align-middle text-slate-900 dark:text-slate-100", className)}
            {...props}
        />
    )
);
TableCell.displayName = "TableCell";

export { Table, TableRoot, TableHeader, TableBody, TableRow, TableHead, TableCell };
export type { ColumnDef };
