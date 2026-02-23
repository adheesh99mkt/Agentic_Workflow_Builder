/* eslint-disable @typescript-eslint/no-explicit-any */
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTemplates } from '../hooks/useTemplates';
import { Search, ChevronsRight, Briefcase, ShoppingCart, Landmark, Activity, Settings, Truck, GraduationCap, Building2, ShieldCheck, Hotel, Building, AlertCircle } from 'lucide-react';

const industryIcons: Record<string, any> = {
    "retail": ShoppingCart,
    "fintech": Landmark,
    "saas": Settings,
    "healthcare": Activity,
    "manufacturing": Settings,
    "logistics": Truck,
    "education": GraduationCap,
    "real estate": Building2,
    "insurance": ShieldCheck,
    "hospitality": Hotel,
    "enterprise": Building
};

export function Templates() {
    const navigate = useNavigate();
    const [search, setSearch] = useState('');
    const [selectedCategory, setSelectedCategory] = useState<string | undefined>(undefined);
    const [selectedOrg, setSelectedOrg] = useState<string | undefined>(undefined);

    const { data, isLoading, error } = useTemplates(selectedCategory);

    if (isLoading) {
        return (
            <div className="p-4 sm:p-6 lg:p-8 space-y-8 animate-pulse">
                <div className="h-10 w-48 bg-secondary rounded-md" />
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {[1, 2, 3, 4, 5, 6].map(i => <div key={i} className="h-48 bg-secondary rounded-xl" />)}
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="p-4 sm:p-6 lg:p-8 text-center text-red-500">
                Failed to load templates. {(error as any)?.message}
            </div>
        );
    }

    let templates = data?.templates || [];
    const categories = data?.categories || [];
    const organizationTypes = data?.organization_types || [];

    // Local filtering for better UX
    if (search) {
        templates = templates.filter(t =>
            t.name.toLowerCase().includes(search.toLowerCase()) ||
            t.description.toLowerCase().includes(search.toLowerCase())
        );
    }

    if (selectedOrg) {
        templates = templates.filter(t => t.organization_type === selectedOrg);
    }

    return (
        <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto space-y-8">
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
                <div>
                    <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-primary to-primary/60">
                        Template Gallery
                    </h1>
                    <p className="text-muted-foreground mt-2">
                        Get started instantly with pre-built AI assistants for your industry.
                    </p>
                </div>
            </div>

            <div className="flex flex-col lg:flex-row gap-4">
                <div className="relative flex-1">
                    <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
                    <input
                        type="text"
                        placeholder="Search templates..."
                        className="w-full pl-10 pr-4 h-11 bg-secondary/30 border border-border rounded-lg focus:ring-2 focus:ring-primary/20 focus:outline-none transition-all"
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                    />
                </div>
                <div className="flex flex-col sm:flex-row gap-2 w-full lg:w-auto">
                    <select
                        className="bg-card border border-border rounded-lg px-3 h-11 text-sm focus:ring-2 focus:ring-primary/20 outline-none w-full sm:w-auto"
                        value={selectedOrg || ''}
                        onChange={(e) => setSelectedOrg(e.target.value || undefined)}
                    >
                        <option value="">All Industries</option>
                        {organizationTypes.map(o => (
                            <option key={o} value={o}>{o}</option>
                        ))}
                    </select>

                    <select
                        className="bg-card border border-border rounded-lg px-3 h-11 text-sm focus:ring-2 focus:ring-primary/20 outline-none w-full sm:w-auto"
                        value={selectedCategory || ''}
                        onChange={(e) => setSelectedCategory(e.target.value || undefined)}
                    >
                        <option value="">All Functional Areas</option>
                        {categories.map(c => (
                            <option key={c} value={c}>{c}</option>
                        ))}
                    </select>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {templates.map((template) => {
                    const Icon = industryIcons[template.category.toLowerCase()] || Briefcase;
                    return (
                        <div
                            key={template.id}
                            className="group relative bg-card border border-border rounded-2xl p-6 hover:border-primary/50 transition-all hover:shadow-[0_8px_30px_rgb(0,0,0,0.04)] dark:hover:shadow-[0_8px_30px_rgb(0,0,0,0.2)] flex flex-col overflow-hidden"
                        >
                            <div className="absolute top-0 right-0 p-3 opacity-10 group-hover:opacity-20 transition-opacity">
                                <Icon className="w-16 h-16" />
                            </div>

                            <div className="flex items-center gap-3 mb-4">
                                <div className="p-2 bg-primary/10 rounded-lg text-primary">
                                    <Icon className="w-5 h-5" />
                                </div>
                                <span className="text-xs font-bold uppercase tracking-widest text-muted-foreground/80">{template.category}</span>
                            </div>

                            <h3 className="font-bold text-xl mb-2 group-hover:text-primary transition-colors">{template.name}</h3>
                            <p className="text-sm text-muted-foreground leading-relaxed mb-6 flex-1 line-clamp-2">
                                {template.description}
                            </p>

                            <div className="flex flex-wrap items-center justify-between gap-2 pt-4 border-t border-border/50">
                                <div className="flex gap-1.5">
                                    {template.tags.slice(0, 2).map(tag => (
                                        <span key={tag} className="text-[10px] font-medium bg-secondary px-2 py-0.5 rounded-full text-muted-foreground">
                                            {tag}
                                        </span>
                                    ))}
                                </div>
                                <button
                                    onClick={() => navigate(`/agents/create?template=${template.id}`)}
                                    className="h-11 inline-flex items-center gap-2 bg-primary text-primary-foreground px-4 rounded-xl text-sm font-semibold hover:opacity-90 transition-all transform hover:translate-x-1"
                                >
                                    Use <ChevronsRight className="w-4 h-4" />
                                </button>
                            </div>
                        </div>
                    );
                })}
            </div>

            {templates.length === 0 && (
                <div className="text-center py-20 border-2 border-dashed border-border rounded-3xl">
                    <div className="inline-flex p-4 bg-secondary rounded-full mb-4">
                        <AlertCircle className="w-8 h-8 text-muted-foreground" />
                    </div>
                    <h3 className="text-lg font-semibold">No templates found</h3>
                    <p className="text-muted-foreground">Try adjusting your search or filters.</p>
                </div>
            )}
        </div>
    );
}
