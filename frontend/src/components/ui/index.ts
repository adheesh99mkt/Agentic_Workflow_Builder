/**
 * Central UI Components Library
 *
 * Enterprise-grade, accessible, and customizable UI components
 * Built with Tailwind CSS and Lucide React icons
 *
 * All components support:
 * - Dark mode (via Tailwind dark: classes)
 * - Icon support (via Lucide React)
 * - Full TypeScript typing
 * - Accessible HTML and ARIA attributes
 * - Consistent styling and spacing
 */

// Form Components
export { Input, SearchBox } from "./input";
export type { InputProps, SearchBoxProps } from "./input";

export { Select } from "./select";
export type { SelectProps, SelectOption } from "./select";

export { Toggle } from "./toggle";
export type { ToggleProps } from "./toggle";

export { Textarea } from "./textarea";
export type { TextareaProps } from "./textarea";

// Layout Components
export {
    Card,
    CardHeader,
    CardTitle,
    CardDescription,
    CardContent,
    CardFooter,
} from "./card";
export type {
    CardProps,
    CardHeaderProps,
    CardTitleProps,
} from "./card";

export {
    Modal,
    ModalHeader,
    ModalTitle,
    ModalDescription,
    ModalBody,
    ModalFooter,
} from "./modal";
export type {
    ModalProps,
    ModalHeaderProps,
    ModalFooterProps,
} from "./modal";

// Data Display Components
export {
    Table,
    TableRoot,
    TableHeader,
    TableBody,
    TableRow,
    TableHead,
    TableCell,
} from "./table";
export type { TableProps, ColumnDef } from "./table";

export { Badge } from "./badge";
export type { BadgeProps } from "./badge";

export { SearchSelect } from "./search-select";
export type { SearchSelectProps, SearchSelectOption } from "./search-select";

// Typography Components
export { H1, H2, H3, H4, P, Small, Label } from "./typography";

// Interactive Components
export { Button } from "./button";
export type { ButtonProps } from "./button";

/**
 * Usage Examples:
 *
 * import { Button, Card, CardHeader, CardTitle, CardContent, SearchBox, Table, Badge } from '@/components/ui';
 *
 * // Button with icon
 * <Button variant="default" size="default">
 *   <PlusIcon className="h-4 w-4 mr-2" />
 *   Create Agent
 * </Button>
 *
 * // Card with sections
 * <Card variant="elevated" hover>
 *   <CardHeader icon={<Users className="h-5 w-5" />}>
 *     <CardTitle>Users</CardTitle>
 *   </CardHeader>
 *   <CardContent>
 *     {/* content }
 *   </CardContent>
 * </Card>
 *
 * // Table with sorting
 * <Table
 *   columns={[
 *     { key: 'name', header: 'Name', sortable: true },
 *     { key: 'email', header: 'Email', sortable: true },
 *     { key: 'role', header: 'Role', accessor: (row) => <Badge>{row.role}</Badge> },
 *   ]}
 *   data={users}
 *   keyExtractor={(user) => user.id}
 *   maxHeight="500px"
 *   stickyHeader
 * />
 *
 * // Modal
 * <Modal open={isOpen} onClose={() => setIsOpen(false)}>
 *   <ModalHeader icon={<Settings className="h-5 w-5" />}>
 *     <ModalTitle>Settings</ModalTitle>
 *     <ModalDescription>Configure your preferences</ModalDescription>
 *   </ModalHeader>
 *   <ModalBody>
 *     {/* content }
 *   </ModalBody>
 *   <ModalFooter>
 *     <Button variant="outline" onClick={() => setIsOpen(false)}>Cancel</Button>
 *     <Button onClick={handleSave}>Save</Button>
 *   </ModalFooter>
 * </Modal>
 */
