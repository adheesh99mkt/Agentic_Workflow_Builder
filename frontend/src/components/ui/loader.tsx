import { Loader2 } from "lucide-react";

const Loader = ({ message, submessage }: { message: string; submessage: string }) => (
   <div className="min-h-screen h-[100dvh] bg-slate-50 flex items-center justify-center px-4">
            <div className="text-center space-y-4">
                <Loader2 className="w-10 h-10 animate-spin text-primary mx-auto" />
                <h2 className="text-xl font-semibold text-slate-800">{message}</h2>
                <p className="text-slate-500">{submessage}</p>
            </div>
        </div>
)
export default Loader;
