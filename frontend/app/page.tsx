"use client";

import { useState, useEffect } from "react";
import DocSidebar, { Document } from "./components/DocSidebar";
import UploadZone from "./components/UploadZone";
import ChatWindow from "./components/ChatWindow";
import { ThemeToggle } from "./components/ThemeToggle";
import { Plus } from "lucide-react";

export default function Home() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [activeDocId, setActiveDocId] = useState<string | null>(null);
  const [isLoadingDocs, setIsLoadingDocs] = useState(true);
  const [showUpload, setShowUpload] = useState(false);

  const fetchDocuments = async () => {
    setIsLoadingDocs(true);
    try {
      const res = await fetch("/api/documents");
      if (res.ok) {
        const data = await res.json();
        setDocuments(data);
        if (data.length > 0 && !activeDocId) {
          setActiveDocId(data[0].id);
        } else if (data.length === 0) {
          setShowUpload(true);
        }
      }
    } catch (error) {
      console.error("Failed to fetch documents", error);
    } finally {
      setIsLoadingDocs(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const handleDeleteDoc = async (id: string) => {
    try {
      const res = await fetch(`/api/documents/${id}`, { method: "DELETE" });
      if (res.ok) {
        setDocuments((prev) => prev.filter((d) => d.id !== id));
        if (activeDocId === id) {
          setActiveDocId(null);
          setShowUpload(true);
        }
      }
    } catch (error) {
      console.error("Failed to delete document", error);
    }
  };

  const handleUploadSuccess = (id: string) => {
    setShowUpload(false);
    setActiveDocId(id);
    fetchDocuments();
  };

  return (
    <div className="flex h-screen overflow-hidden bg-white dark:bg-slate-900 transition-colors duration-200">
      {/* Sidebar - collapsible on mobile eventually, but fixed for now */}
      <div className="w-72 hidden md:block shrink-0 bg-slate-50 dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800">
        <DocSidebar
          documents={documents}
          activeDocId={activeDocId}
          onSelectDoc={(id) => {
            setActiveDocId(id);
            setShowUpload(false);
          }}
          onDeleteDoc={handleDeleteDoc}
          isLoading={isLoadingDocs}
        />
      </div>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col h-full relative">
        {/* Header */}
        <header className="h-16 flex items-center justify-between px-6 border-b border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 transition-colors">
          <h1 className="text-xl font-semibold text-slate-800 dark:text-slate-100">
            {showUpload 
              ? "Upload New Document" 
              : activeDocId 
                ? documents.find((d) => d.id === activeDocId)?.filename 
                : "Clinical Intelligence"}
          </h1>
          <div className="flex items-center gap-4">
            <ThemeToggle />
            <button
              onClick={() => {
                setActiveDocId(null);
                setShowUpload(true);
              }}
              className="flex items-center gap-2 px-4 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 rounded-lg text-sm font-medium transition-colors"
            >
              <Plus className="w-4 h-4" />
              New Document
            </button>
          </div>
        </header>

        {/* Main Body */}
        <main className="flex-1 overflow-hidden bg-slate-50 dark:bg-slate-950">
          {showUpload || (!activeDocId && !isLoadingDocs) ? (
            <div className="h-full flex items-center justify-center p-6">
              <UploadZone onUploadSuccess={handleUploadSuccess} />
            </div>
          ) : activeDocId ? (
            <ChatWindow documentId={activeDocId} />
          ) : (
            <div className="h-full flex items-center justify-center">
              {/* Empty state or loading */}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
