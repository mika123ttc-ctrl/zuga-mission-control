import "../styles/globals.css";
import type { Metadata } from "next";
import { AppProvider } from "./context/AppContext";
import { SidebarLayout } from "../components/SidebarLayout";
import { CommandPalette } from "../components/CommandPalette";

export const metadata: Metadata = {
  title: "Zuga Mission Control",
  description: "AI-first SEO Intelligence Operating System",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-background text-foreground antialiased font-sans">
        <AppProvider>
          <SidebarLayout>
            {children}
            <CommandPalette />
          </SidebarLayout>
        </AppProvider>
      </body>
    </html>
  );
}
