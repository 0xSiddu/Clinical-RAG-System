"use client";

import { useEffect, useState } from "react";

export default function ServerWakeup() {
  const [status, setStatus] = useState<"connecting" | "waiting" | "connected">("connecting");
  const [visible, setVisible] = useState(true);

  useEffect(() => {
    const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL || "";
    if (!backendUrl) return;

    let isMounted = true;
    
    // Switch to waiting if it takes more than 35 seconds
    const timeoutId = setTimeout(() => {
      if (isMounted && status === "connecting") {
        setStatus("waiting");
      }
    }, 35000);

    const wakeUpServer = async () => {
      try {
        const response = await fetch("/api/health");
        if (response.ok && isMounted) {
          setStatus("connected");
          setTimeout(() => {
            if (isMounted) setVisible(false);
          }, 1000);
        }
      } catch (error) {
        console.error("Server wakeup failed", error);
        // Retry logic could be added here
      }
    };

    wakeUpServer();

    return () => {
      isMounted = false;
      clearTimeout(timeoutId);
    };
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  if (!visible) return null;

  return (
    <div className="fixed bottom-4 right-4 z-50 animate-fade-in-up">
      <div className={`rounded-md px-4 py-3 shadow-lg flex items-center gap-3 text-sm font-medium transition-colors duration-300
        ${status === "connecting" ? "bg-blue-600 text-white" : ""}
        ${status === "waiting" ? "bg-amber-500 text-white" : ""}
        ${status === "connected" ? "bg-green-500 text-white" : ""}
      `}>
        {status === "connecting" && (
          <>
            <div className="w-4 h-4 rounded-full border-2 border-white/30 border-t-white animate-spin" />
            Connecting to server...
          </>
        )}
        {status === "waiting" && (
          <>
            <div className="w-4 h-4 rounded-full border-2 border-white/30 border-t-white animate-spin" />
            Server is starting up, please wait...
          </>
        )}
        {status === "connected" && (
          <>
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
            Connected
          </>
        )}
      </div>
    </div>
  );
}
