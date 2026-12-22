import React from "react";
import { Brain, Search, Eye } from "lucide-react";
import { AIAgentCard } from "./AIAgentCard";

// Models the backend actually calls. Shown as static labels: the panel does not
// track live call counts.
export const ModelBadges: React.FC = () => (
  <div className="p-4 border-b border-[#1a2332] box-border">
    <div className="flex items-center gap-2 mb-4 box-border">
      <div className="w-1.5 h-1.5 rounded-full bg-[#4285F4]" />
      <h2 className="text-xs font-semibold text-white/60 tracking-wider uppercase leading-tight text-left m-0 p-0">
        Gemini Models
      </h2>
    </div>

    <div className="space-y-3 box-border">
      <AIAgentCard
        icon={Brain}
        name="Gemini 3.8 Flash"
        role="Compliance and document agents (CrewAI)"
        status="idle"
        lastAction="Checks vessel documents against route requirements"
      />

      <AIAgentCard
        icon={Search}
        name="Gemini Embeddings + ChromaDB"
        role="Regulation retrieval"
        status="idle"
        lastAction="Finds the port and convention rules for the selected route"
      />

      <AIAgentCard
        icon={Eye}
        name="Gemini 3.8 Flash vision"
        role="Satellite tile check"
        status="idle"
        lastAction="Looks for port congestion or a canal blockage in a map tile"
      />
    </div>
  </div>
);
