import { Loader2 } from "lucide-react";

export const PlaceholderPage = ({ title }: { title: string }) => (
  <div className="p-4 sm:p-6 lg:p-8">
    <h1 className="text-2xl font-bold mb-4 text-foreground">{title}</h1>
    <div className="p-12 border-2 border-dashed border-muted rounded-lg flex flex-col items-center justify-center text-muted-foreground bg-muted/20">
      <div className="w-16 h-16 bg-muted rounded-full mb-4 flex items-center justify-center">
        <Loader2 className="w-8 h-8" />
      </div>
      <p className="text-lg font-medium">Coming Soon</p>
      <p className="text-sm">This module is currently under development.</p>
    </div>
  </div>
);