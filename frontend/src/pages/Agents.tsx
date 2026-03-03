/* eslint-disable @typescript-eslint/no-explicit-any */
import React, { useState, useEffect } from 'react';
import { Trash2, AlertCircle } from 'lucide-react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAgents, useDeleteAgent } from '../hooks/useAgents';

export function Agents() {
    const navigate = useNavigate();
    const location = useLocation();
    const { data: agents, isLoading, error } = useAgents();
    const deleteAgent = useDeleteAgent();
    const [deletingId, setDeletingId] = useState<string | null>(null);
    
    // Handle redirect for the create agent path
    useEffect(() => {
        if (location.pathname === '/agents/create') {
            navigate('/create-agent');
        }
    }, [location.pathname, navigate]);
    
    // Don't render anything if on the create path - let the redirect happen
    if (location.pathname === '/agents/create') {
        return (
            <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto">
                <div className="flex justify-center items-center h-64">
                    <div className="animate-spin rounded-md h-8 w-8 border-b-2 border-primary"></div>
                </div>
            </div>
        );
    }
    
    if (isLoading) {
        return (
            <div className="flex items-center justify-center h-full">
                <div className="animate-spin rounded-md h-8 w-8 border-b-2 border-primary"></div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="p-8 text-center bg-red-50 dark:bg-red-900/10 rounded-md m-8">
                <AlertCircle className="w-8 h-8 mx-auto text-red-500 mb-2" />
                <h3 className="text-lg font-semibold text-red-700 dark:text-red-400">Failed to load agents</h3>
                <p className="text-sm text-red-600 dark:text-red-300">
                    {(error as any)?.response?.status === 401 ? 'Please sign in again.' : 'Check your connection to the '}
                </p>
            </div>
        );
    }

    const handleDelete = async (e: React.MouseEvent, id: string) => {
        e.stopPropagation();
        if (confirm('Are you sure you want to delete this agent?')) {
            setDeletingId(id);
            await deleteAgent.mutateAsync(id);
            setDeletingId(null);
        }
    };

    return (
        <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto">
            <div>
                <div className="flex justify-between items-center mb-6">
                    <h2 className="text-2xl font-bold">My Agents</h2>
                    <button 
                        onClick={() => navigate('/create-agent')}
                        className="bg-primary text-primary-foreground px-4 py-2 rounded-md font-medium hover:opacity-90 inline-flex items-center justify-center gap-2 shadow-sm transition-all active:scale-95"
                    >
                        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="lucide lucide-plus">
                            <path d="M5 12h14" />
                            <path d="M12 5v14" />
                        </svg>
                        Create Agent
                    </button>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {agents?.map((agent) => (
                        <div
                            key={agent.id}
                            onClick={() => navigate(`/agents/${agent.id}`)}
                            className="bg-card border border-border rounded-md p-5 sm:p-6 hover:shadow-md transition-shadow cursor-pointer relative group"
                        >
                            <div className="flex justify-between items-start mb-4">
                                <h3 className="font-semibold text-lg truncate pr-8">{agent.name}</h3>
                                <span className={`px-2 py-1 rounded-md text-xs uppercase font-medium ${agent.status === 'active'
                                        ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-300'
                                        : 'bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-300'
                                    }`}>
                                    {agent.status}
                                </span>
                            </div>

                            <p className="text-sm text-muted-foreground mb-4 line-clamp-2">
                                {agent.description || 'No description provided.'}
                            </p>

                            <div className="flex justify-between items-center text-xs text-muted-foreground mt-4 pt-4 border-t border-border">
                                <span>{new Date(agent.created_at).toLocaleDateString()}</span>
                                <span>{agent.engine_type}</span>
                            </div>

                            <button
                                onClick={(e) => handleDelete(e, agent.id)}
                                className="absolute top-3 right-3 h-11 w-11 inline-flex items-center justify-center text-muted-foreground hover:text-red-500 opacity-100 md:opacity-0 md:group-hover:opacity-100 transition-opacity"
                                disabled={deletingId === agent.id}
                            >
                                <Trash2 className="w-4 h-4" />
                            </button>
                        </div>
                    ))}

                    {agents?.length === 0 && (
                        <div className="col-span-full text-center py-12 text-muted-foreground bg-card/50 border border-dashed border-border rounded-md">
                            <p>No agents yet. Create your first one!</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
