import { ChevronDown, ChevronUp, FileText } from "lucide-react";
import { useState } from "react";

export interface Source {
  chunk_id: string;
  text: string;
  page_number: number;
}

interface SourceCardProps {
  sources: Source[];
}

export default function SourceCard({ sources }: SourceCardProps) {
  const [isOpen, setIsOpen] = useState(false);

  if (!sources || sources.length === 0) return null;

  return (
    <div className="mt-4 border border-slate-200 rounded-lg overflow-hidden bg-white">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex items-center justify-between p-3 bg-slate-50 hover:bg-slate-100 transition-colors text-sm font-medium text-slate-700"
      >
        <div className="flex items-center gap-2">
          <FileText className="w-4 h-4 text-blue-500" />
          <span>View {sources.length} Sources</span>
        </div>
        {isOpen ? <ChevronUp className="w-4 h-4 text-slate-400" /> : <ChevronDown className="w-4 h-4 text-slate-400" />}
      </button>

      {isOpen && (
        <div className="p-4 space-y-4 max-h-[300px] overflow-y-auto">
          {sources.map((source, idx) => (
            <div key={source.chunk_id || idx} className="text-sm bg-slate-50 p-3 rounded-md border border-slate-100">
              <div className="flex items-center justify-between mb-2 pb-2 border-b border-slate-200">
                <span className="font-medium text-slate-600">Source {idx + 1}</span>
                <span className="text-xs font-semibold px-2 py-1 bg-blue-100 text-blue-700 rounded-full">
                  Page {source.page_number}
                </span>
              </div>
              <p className="text-slate-600 leading-relaxed">
                {source.text}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
