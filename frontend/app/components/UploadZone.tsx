"use client";

import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { UploadCloud, File, Loader2 } from "lucide-react";

interface UploadZoneProps {
  onUploadSuccess: (documentId: string) => void;
}

export default function UploadZone({ onUploadSuccess }: UploadZoneProps) {
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [currentFile, setCurrentFile] = useState<string | null>(null);

  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      const file = acceptedFiles[0];
      if (!file) return;

      if (file.type !== "application/pdf") {
        setError("Only PDF files are supported");
        return;
      }

      setIsUploading(true);
      setError(null);
      setCurrentFile(file.name);
      // Simulate progress for UI
      setUploadProgress(10);
      const interval = setInterval(() => {
        setUploadProgress((prev) => (prev < 90 ? prev + 10 : prev));
      }, 500);

      try {
        const formData = new FormData();
        formData.append("file", file);

        const response = await fetch("/api/upload", {
          method: "POST",
          body: formData,
        });

        const data = await response.json();
        
        clearInterval(interval);
        setUploadProgress(100);

        if (!response.ok) {
          throw new Error(data.detail || "Failed to upload document");
        }

        setTimeout(() => {
          onUploadSuccess(data.document_id);
          setIsUploading(false);
          setUploadProgress(0);
          setCurrentFile(null);
        }, 500);
      } catch (err: any) {
        clearInterval(interval);
        setError(err.message || "An error occurred during upload");
        setIsUploading(false);
        setUploadProgress(0);
        setCurrentFile(null);
      }
    },
    [onUploadSuccess]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "application/pdf": [".pdf"] },
    multiple: false,
    disabled: isUploading,
  });

  return (
    <div className="w-full max-w-xl mx-auto">
      <div
        {...getRootProps()}
        className={`relative border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200 ${
          isDragActive
            ? "border-blue-500 bg-blue-50"
            : "border-slate-300 hover:border-blue-400 hover:bg-slate-50"
        } ${isUploading ? "opacity-50 cursor-not-allowed pointer-events-none" : ""}`}
      >
        <input {...getInputProps()} />
        <div className="flex flex-col items-center justify-center space-y-4">
          <div className="p-4 bg-blue-100 rounded-full text-blue-600">
            <UploadCloud className="w-8 h-8" />
          </div>
          <div>
            <p className="text-lg font-medium text-slate-700">
              Drag & drop your clinical document here
            </p>
            <p className="text-sm text-slate-500 mt-1">
              Supports PDF up to 50MB
            </p>
          </div>
        </div>
      </div>

      {error && (
        <div className="mt-4 p-3 bg-red-50 text-red-600 rounded-lg text-sm">
          {error}
        </div>
      )}

      {isUploading && (
        <div className="mt-6 space-y-3">
          <div className="flex items-center gap-3 text-slate-700 font-medium">
            <File className="w-5 h-5 text-blue-500" />
            <span className="truncate">{currentFile}</span>
            <Loader2 className="w-4 h-4 ml-auto animate-spin text-slate-400" />
          </div>
          <div className="h-2 w-full bg-slate-100 rounded-full overflow-hidden">
            <div
              className="h-full bg-blue-600 rounded-full transition-all duration-300"
              style={{ width: `${uploadProgress}%` }}
            />
          </div>
          <p className="text-xs text-slate-500 text-right">
            {uploadProgress < 100 ? "Processing and embedding..." : "Finalizing..."}
          </p>
        </div>
      )}
    </div>
  );
}
