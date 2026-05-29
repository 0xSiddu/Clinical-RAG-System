"use client";

import { FileText, Trash2, Loader2, Calendar } from "lucide-react";

export interface Document {
  id: string;
  filename: string;
  upload_date: string;
  page_count: number;
  status: string;
}

interface DocSidebarProps {
  documents: Document[];
  activeDocId: string | null;
  onSelectDoc: (id: string) => void;
  onDeleteDoc: (id: string) => void;
  isLoading: boolean;
}

export default function DocSidebar({
  documents,
  activeDocId,
  onSelectDoc,
  onDeleteDoc,
  isLoading,
}: DocSidebarProps) {
  return (
    <div className="h-full w-full bg-slate-50 border-r border-slate-200 flex flex-col overflow-hidden">
      <div className="p-4 border-b border-slate-200 bg-white">
        <h2 className="text-lg font-semibold text-slate-800 flex items-center gap-2">
          <FileText className="w-5 h-5 text-blue-600" />
          Clinical Records
        </h2>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        {isLoading ? (
          <div className="flex items-center justify-center p-8 text-slate-400">
            <Loader2 className="w-6 h-6 animate-spin" />
          </div>
        ) : documents.length === 0 ? (
          <div className="text-center p-6 text-sm text-slate-500">
            No documents uploaded yet.
          </div>
        ) : (
          documents.map((doc) => (
            <div
              key={doc.id}
              onClick={() => onSelectDoc(doc.id)}
              className={`group flex flex-col gap-1 p-3 rounded-lg cursor-pointer transition-colors border ${
                activeDocId === doc.id
                  ? "bg-blue-50 border-blue-200"
                  : "bg-white border-slate-100 hover:border-slate-300 hover:bg-slate-50"
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <span className="font-medium text-slate-700 text-sm truncate" title={doc.filename}>
                  {doc.filename}
                </span>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    onDeleteDoc(doc.id);
                  }}
                  className="text-slate-400 hover:text-red-500 transition-colors shrink-0 p-1 rounded-md opacity-0 group-hover:opacity-100"
                  title="Delete document"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
              <div className="flex items-center gap-3 text-xs text-slate-500">
                <span className="flex items-center gap-1">
                  <Calendar className="w-3 h-3" />
                  {new Date(doc.upload_date).toLocaleDateString()}
                </span>
                <span>{doc.page_count} pages</span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
