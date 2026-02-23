import { useState, useEffect, useRef } from 'react';
import { Send, Bot, User, Play, Sparkles, Loader2, CheckCircle2, ChevronRight, Layers, Activity } from 'lucide-react';
import { cn } from '../lib/utils';
import ReactMarkdown from 'react-markdown';
import { useCreateAgent } from '../hooks/useAgents';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { Input } from '../components/ui/input';
import { Select } from '../components/ui/select';
import { Button } from '../components/ui/button';

import { useCloneTemplate } from '../hooks/useTemplates';
import { useSession, useSendMessage, useConfirmAgent } from '../hooks/useSessions';

export function CreateAgent() {
    const navigate = useNavigate();
    const [searchParams] = useSearchParams();
    const templateId = searchParams.get('template');
    // const { data: templateData } = useTemplate(templateId || ''); // Will use later for template info display

    const cloneTemplate = useCloneTemplate();
    const createAgent = useCreateAgent();
    const confirmAgent = useConfirmAgent();
    const sendMessage = useSendMessage();

    const [sessionId, setSessionId] = useState<string | null>(null);
    const { data: sessionData } = useSession(sessionId);

    const [input, setInput] = useState('');
    const [agentName, setAgentName] = useState('');
    const [engineType, setEngineType] = useState('domain'); // Default to domain for templates
    const [isConfirmed, setIsConfirmed] = useState(false);

    const scrollRef = useRef<HTMLDivElement>(null);
    const cloneCalledRef = useRef(false);

    // Initial setup — cloneTemplate.mutate is intentionally excluded from deps;
    // it's a stable React Query reference but the wrapping object changes each render.
    // eslint-disable-next-line react-hooks/exhaustive-deps
    useEffect(() => {
        if (templateId && !cloneCalledRef.current) {
            cloneCalledRef.current = true;
            cloneTemplate.mutate({ id: templateId }, {
                onSuccess: (data) => {
                    setSessionId(data.session_id);
                    // Set agent name from template context if available
                    if (data.agent_id) {
                        setAgentName(`${data.agent_id} (Customized)`);
                    }
                },
                onError: () => {
                    cloneCalledRef.current = false;
                }
            });
        }
    }, [templateId]);

    // Scroll to bottom on new messages
    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [sessionData?.messages]);

    const handleSend = async () => {
        if (!input.trim()) return;

        if (sessionId) {
            const currentMessage = input;
            setInput('');
            await sendMessage.mutateAsync({ sessionId, message: currentMessage });
        } else {
            // Legacy / Manual Create
            setInput('');
            // Optional: simulate or just store locally until "Create"
        }
    };

    const handleConfirm = async () => {
        if (!sessionId) return;

        try {
            await confirmAgent.mutateAsync({ sessionId, activate: true });
            setIsConfirmed(true);
            setTimeout(() => {
                navigate(`/agents/${sessionData?.agent_id}`);
            }, 2000);
        } catch (error) {
            alert("Failed to confirm agent.");
        }
    };

    const handleManualCreate = async () => {
        if (!agentName.trim()) {
            alert("Please give your agent a name.");
            return;
        }

        try {
            const newAgent = await createAgent.mutateAsync({
                name: agentName,
                description: "Custom assistant",
                engine_type: engineType,
                user_input: input || "Analysis report"
            });
            navigate(`/agents/${newAgent.id}`);
        } catch (error) {
            alert("Failed to create agent.");
        }
    };

    if (templateId && cloneTemplate.isPending) {
        return (
            <div className="flex h-full items-center justify-center">
                <div className="text-center space-y-4">
                    <Loader2 className="w-12 h-12 animate-spin text-primary mx-auto" />
                    <h2 className="text-xl font-semibold">Initializing Agent Workspace...</h2>
                    <p className="text-muted-foreground">Cloning template and preparing AI context.</p>
                </div>
            </div>
        );
    }

    return (
        <div className="flex h-full flex-col lg:flex-row bg-background overflow-hidden">
            {/* Left Column: Chat & Logic */}
            <div className="flex-1 min-w-0 flex flex-col h-full border-b lg:border-b-0 lg:border-r border-border">
                <div className="h-auto min-h-16 border-b border-border flex items-center justify-between gap-2 flex-wrap px-3 sm:px-4 lg:px-6 py-2 bg-card/50 backdrop-blur-md">
                    <div className="flex items-center gap-3">
                        <div className="p-2 bg-primary/10 rounded-lg">
                            <Bot className="w-5 h-5 text-primary" />
                        </div>
                        <div>
                            <div className="font-bold text-sm tracking-tight">Agent Refinement Creator</div>
                            <div className="text-[10px] text-muted-foreground font-medium uppercase tracking-widest flex items-center gap-1">
                                {sessionId ? <span className="text-green-500">Connected to session</span> : <span>Manual Mode</span>}
                            </div>
                        </div>
                    </div>
                    {sessionId && (
                        <Button
                            onClick={handleConfirm}
                            disabled={confirmAgent.isPending || isConfirmed}
                            className={cn(
                                "text-xs font-bold h-11 px-4 rounded-xl transition-all inline-flex items-center gap-2 whitespace-nowrap",
                                isConfirmed
                                    ? "bg-green-500 text-white"
                                    : "bg-primary text-primary-foreground hover:opacity-90"
                            )}
                        >
                            {confirmAgent.isPending ? <Loader2 className="w-4 h-4 animate-spin" /> :
                                isConfirmed ? <CheckCircle2 className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                            {isConfirmed ? "Agent Activated!" : "Finalize & Activate"}
                        </Button>
                    )}
                </div>

                {/* Messages Area */}
                <div ref={scrollRef} className="custom-scroll flex-1 overflow-y-auto p-3 sm:p-4 lg:p-6 space-y-6">
                    {!sessionId ? (
                        <div className="bg-primary/5 border border-primary/10 rounded-2xl p-4 sm:p-6 mb-4">
                            <Sparkles className="w-8 h-8 text-primary mb-4" />
                            <h3 className="text-lg font-bold mb-2">Create from scratch</h3>
                            <p className="text-sm text-muted-foreground mb-6">Describe what you want this AI to do. For better results, start with a template from the gallery.</p>
                            <Input
                                className="mb-4"
                                placeholder="Agent Name (e.g. Q4 Sales Auditor)"
                                value={agentName}
                                onChange={(e: React.ChangeEvent<HTMLInputElement>) => setAgentName(e.target.value)}
                            />
                            <Select
                                value={engineType}
                                onChange={(value: string) => setEngineType(value)}
                                options={templateId ? [
                                    { value: 'domain', label: 'Domain Expert Engine (Template-Based Creation)' }
                                ] : [
                                    { value: 'analysis', label: 'Analysis Engine (Insights & Anomaly Detection)' },
                                    { value: 'report', label: 'Report Engine (SQL & Data Tables)' },
                                    { value: 'domain', label: 'Domain Expert Engine (Industry Templates)' }
                                ]}
                                className="mb-4"
                            />
                        </div>
                    ) : (
                        <>
                            {sessionData?.messages.map((msg, i) => (
                                <div key={i} className={cn("flex gap-4", msg.role === 'user' ? "flex-row-reverse" : "")}>
                                    <div className={cn(
                                        "w-9 h-9 rounded-xl flex items-center justify-center flex-shrink-0 shadow-sm transition-all",
                                        msg.role === 'assistant' ? "bg-primary text-white" : "bg-card border border-border text-foreground"
                                    )}>
                                        {msg.role === 'assistant' ? <Bot className="w-5 h-5" /> : <User className="w-5 h-5" />}
                                    </div>
                                    <div className={cn(
                                        "min-w-0 max-w-[90%] sm:max-w-[85%] rounded-2xl p-4 text-sm leading-relaxed",
                                        msg.role === 'assistant'
                                            ? "bg-card border border-border shadow-sm text-foreground"
                                            : "bg-primary text-primary-foreground font-medium"
                                    )}>
                                        <ReactMarkdown>
                                            {msg.content}
                                        </ReactMarkdown>
                                    </div>
                                </div>
                            ))}
                            {sendMessage.isPending && (
                                <div className="flex gap-4 animate-pulse">
                                    <div className="w-9 h-9 rounded-xl bg-secondary flex items-center justify-center">
                                        <Loader2 className="w-5 h-5 animate-spin text-muted-foreground" />
                                    </div>
                                    <div className="bg-secondary/50 rounded-2xl h-12 w-48" />
                                </div>
                            )}
                        </>
                    )}
                </div>

                {/* Input Area */}
                <div className="p-3 sm:p-4 lg:p-6 border-t border-border bg-card/30 backdrop-blur-sm">
                    <div className="relative group">
                        <Input
                            className="pl-4 pr-14 py-4"
                            placeholder={sessionId ? "Suggest changes (e.g. 'Add a column for profit margin')..." : "Enter requirements to begin..."}
                            value={input}
                            onChange={(e: React.ChangeEvent<HTMLInputElement>) => setInput(e.target.value)}
                            onKeyDown={(e: React.KeyboardEvent<HTMLInputElement>) => e.key === 'Enter' && (sessionId ? handleSend() : handleManualCreate())}
                        />
                        <Button
                            onClick={sessionId ? handleSend : handleManualCreate}
                            disabled={sendMessage.isPending || (sessionId ? !input : !agentName)}
                            className="absolute right-2 top-2 bottom-2 aspect-square bg-primary text-primary-foreground rounded-xl flex items-center justify-center hover:opacity-90 disabled:opacity-50 transition-all active:scale-95"
                        >
                            <Send className="w-5 h-5" />
                        </Button>
                    </div>
                </div>
            </div>

            {/* Right Column: Preview / Visualization */}
            <div className="w-full lg:w-[450px] bg-secondary/5 flex flex-col h-[45vh] min-h-[280px] lg:h-full border-t lg:border-t-0 lg:border-l border-border relative overflow-hidden">
                <div className="p-4 sm:p-6 border-b border-border bg-background/50 backdrop-blur-sm">
                    <h3 className="font-bold flex items-center gap-2">
                        <Layers className="w-4 h-4 text-primary" />
                        Live Blueprint
                    </h3>
                </div>

                <div className="custom-scroll flex-1 overflow-auto p-4 sm:p-6 space-y-6">
                    {/* Logic for preview when workflow updates */}
                    <div className="bg-card border border-border rounded-2xl p-4 sm:p-6 shadow-sm overflow-hidden">
                        <div className="flex items-center gap-2 mb-4 text-xs font-bold text-muted-foreground uppercase tracking-widest">
                            <ChevronRight className="w-3 h-3" /> Step-by-Step Execution
                        </div>
                        <div className="space-y-4">
                            {[
                                { label: 'Input Extraction', status: 'done', icon: CheckCircle2 },
                                { label: 'SQL Generation', status: sessionId ? 'processing' : 'pending', icon: Loader2 },
                                { label: 'Validation Loop', status: 'pending', icon: Activity },
                                { label: 'Reporting', status: 'pending', icon: Layers },
                            ].map((step, i) => (
                                <div key={i} className="flex items-center gap-3">
                                    <div className={cn(
                                        "p-1.5 rounded-lg",
                                        step.status === 'done' ? "bg-green-500/10 text-green-500" :
                                            step.status === 'processing' ? "bg-primary/10 text-primary" : "bg-secondary text-muted-foreground opacity-30"
                                    )}>
                                        <step.icon className={cn("w-4 h-4", step.status === 'processing' && "animate-spin")} />
                                    </div>
                                    <span className={cn("text-sm font-medium", step.status === 'pending' && "text-muted-foreground opacity-50")}>
                                        {step.label}
                                    </span>
                                </div>
                            ))}
                        </div>
                    </div>

                    <div className="bg-card border border-border rounded-2xl p-4 sm:p-6 shadow-sm text-center">
                        <h4 className="text-sm font-bold mb-2">Schema Affinity</h4>
                        <div className="h-2 w-full bg-secondary rounded-full overflow-hidden mb-2">
                            <div className="h-full bg-primary w-2/3 transition-all duration-1000" />
                        </div>
                        <p className="text-[10px] text-muted-foreground">67% match with your uploaded CSV schema</p>
                    </div>
                </div>

                <div className="p-4 sm:p-8 text-center text-muted-foreground/40 mt-auto">
                    <Bot className="w-24 h-24 mx-auto mb-4 opacity-10" />
                    <p className="text-xs uppercase tracking-[0.2em] font-black">AI Labor Platform</p>
                </div>
            </div>
        </div>
    );
}
