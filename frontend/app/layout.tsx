import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import ServerWakeup from "./components/ServerWakeup";
import { ThemeProvider } from "./components/ThemeProvider";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Clinical Document RAG",
  description: "Secure, clinical document question answering system powered by AI.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${inter.className} bg-slate-50 dark:bg-slate-900 text-slate-900 dark:text-slate-100 antialiased`}>
        <ThemeProvider attribute="class" defaultTheme="system" enableSystem>
          {children}
          <ServerWakeup />
        </ThemeProvider>
      </body>
    </html>
  );
}
