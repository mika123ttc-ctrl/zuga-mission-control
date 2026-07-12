"use client";

import React, { useState, useEffect } from "react";
import { useAppState } from "../app/context/AppContext";
import { usePathname, useRouter } from "next/navigation";
import {
  Zap,
  Layers,
  Search,
  Link2,
  FileText,
  Settings,
  Activity,
  CheckCircle2,
  Sparkles,
  ChevronDown,
  Bell,
  Cpu,
  CornerDownRight,
  TrendingUp,
  BarChart4,
  Edit3,
  Sliders,
  Check,
  AlertTriangle,
  Info
} from "lucide-react";

export const SidebarLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const pathname = usePathname();
  const router = useRouter();
  const {
    isCrawling,
    crawlProgress,
    startCrawl,
    recommendations,
    setCommandPaletteOpen,
    toast
  } = useAppState();

  const [workspaceOpen, setWorkspaceOpen] = useState(false);

  // List of active pending recommendations count
  const pendingCount = recommendations.filter((r) => r.status === "PENDING").length;

  const mainNav = [
    { name: "Overview", icon: Zap, path: "/" },
    { name: "Keywords", icon: Search, path: "/keywords" },
    { name: "Competitors", icon: FileText, path: "/competitors" },
    { name: "Recommendations", icon: Layers, path: "/recommendations", badge: pendingCount > 0 ? pendingCount : undefined },
    { name: "Backlinks", icon: Link2, path: "/backlinks" },
    { name: "Reports Studio", icon: BarChart4, path: "/reports" },
    { name: "SEO Content Editor", icon: Edit3, path: "/content" },
    { name: "Technical SEO", icon: Sliders, path: "/technical" }
  ];

  // Global hotkeys helper for page navigation
  useEffect(() => {
    let keysPressed: Record<string, boolean> = {};

    const handleKeyDown = (e: KeyboardEvent) => {
      keysPressed[e.key.toLowerCase()] = true;

      // Handle custom sequence patterns like G then O etc.
      if (keysPressed["g"]) {
        if (e.key.toLowerCase() === "o") { router.push("/"); keysPressed = {}; }
        else if (e.key.toLowerCase() === "k") { router.push("/keywords"); keysPressed = {}; }
        else if (e.key.toLowerCase() === "c") { router.push("/competitors"); keysPressed = {}; }
        else if (e.key.toLowerCase() === "r") { router.push("/recommendations"); keysPressed = {}; }
        else if (e.key.toLowerCase() === "b") { router.push("/backlinks"); keysPressed = {}; }
        else if (e.key.toLowerCase() === "p") { router.push("/reports"); keysPressed = {}; }
        else if (e.key.toLowerCase() === "e") { router.push("/content"); keysPressed = {}; }
        else if (e.key.toLowerCase() === "t") { router.push("/technical"); keysPressed = {}; }
      }

      // Action shortcut: R + C to run crawl
      if (keysPressed["r"] && e.key.toLowerCase() === "c") {
        startCrawl();
        keysPressed = {};
      }
    };

    const handleKeyUp = (e: KeyboardEvent) => {
      delete keysPressed[e.key.toLowerCase()];
    };

    window.addEventListener("keydown", handleKeyDown);
    window.addEventListener("keyup", handleKeyUp);
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("keyup", handleKeyUp);
    };
  }, [router, startCrawl]);

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#070709] text-neutral-200">
      {/* Sidebar Layout */}
      <aside className="hidden md:flex flex-col w-64 border-r border-neutral-900 bg-[#0A0A0C] shrink-0 text-neutral-400 p-4 justify-between">
        <div className="space-y-6">
          {/* Brand Workspace switcher */}
          <div className="relative">
            <button
              onClick={() => setWorkspaceOpen(!workspaceOpen)}
              className="flex items-center justify-between w-full px-2.5 py-2 rounded-lg bg-neutral-900/40 border border-neutral-800/60 hover:bg-neutral-900/80 transition text-left"
            >
              <div className="flex items-center gap-2">
                <div className="h-6 w-6 rounded bg-emerald-500 flex items-center justify-center text-black font-extrabold text-xs">
                  Z
                </div>
                <div>
                  <span className="block text-xs font-bold text-neutral-200 tracking-tight">
                    Zuga Fitness
                  </span>
                  <span className="block text-[10px] text-neutral-500 font-mono">
                    zuga.fitness/classes
                  </span>
                </div>
              </div>
              <ChevronDown className="h-3.5 w-3.5 text-neutral-500" />
            </button>

            {workspaceOpen && (
              <div className="absolute top-12 left-0 right-0 z-20 bg-[#0E0E12] border border-neutral-800 rounded-lg p-1.5 shadow-xl space-y-1">
                <div className="px-2 py-1 text-[9px] font-mono text-neutral-500 uppercase tracking-widest border-b border-neutral-900 mb-1">
                  Workspaces
                </div>
                <button
                  onClick={() => setWorkspaceOpen(false)}
                  className="w-full flex items-center gap-2 px-2.5 py-1.5 rounded text-xs text-neutral-300 hover:bg-neutral-900"
                >
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
                  Zuga Fitness (Default)
                </button>
                <div className="px-2.5 py-1.5 text-neutral-600 text-[10px] italic">
                  + Add Workspace (Licensed)
                </div>
              </div>
            )}
          </div>

          {/* Navigation links */}
          <nav className="space-y-1">
            <div className="px-2.5 py-1 text-[10px] font-mono font-bold text-neutral-500 uppercase tracking-widest">
              SEO Engine
            </div>
            {mainNav.map((item) => {
              const isActive = pathname === item.path;
              const Icon = item.icon;
              return (
                <button
                  key={item.name}
                  onClick={() => router.push(item.path)}
                  className={`flex items-center justify-between w-full px-2.5 py-2 text-xs font-medium rounded-lg transition ${
                    isActive
                      ? "bg-neutral-900 text-emerald-400 border border-neutral-800/40"
                      : "hover:bg-neutral-950 hover:text-neutral-200"
                  }`}
                >
                  <span className="flex items-center gap-2.5">
                    <Icon className={`h-4 w-4 ${isActive ? "text-emerald-400" : "text-neutral-500"}`} />
                    {item.name}
                  </span>
                  {item.badge && (
                    <span className="text-[9px] font-mono font-semibold px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-900/50">
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* Quick Stats sidebar widget */}
          <div className="space-y-2.5 p-3 rounded-lg bg-neutral-950/40 border border-neutral-900">
            <div className="flex items-center justify-between text-[10px] font-mono">
              <span className="text-neutral-500">Live Crawl Agent</span>
              <span className={`h-2 w-2 rounded-full ${isCrawling ? "bg-emerald-500 animate-pulse" : "bg-neutral-700"}`} />
            </div>
            {isCrawling ? (
              <div className="space-y-1.5">
                <div className="w-full h-1 bg-neutral-900 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-emerald-500 transition-all duration-300"
                    style={{ width: `${crawlProgress}%` }}
                  />
                </div>
                <div className="text-[9px] text-emerald-400 font-mono text-center flex items-center justify-center gap-1">
                  <Cpu className="h-3 w-3 animate-spin" /> Crawling Nodes ({crawlProgress}%)
                </div>
              </div>
            ) : (
              <button
                onClick={startCrawl}
                className="w-full py-1 text-center bg-neutral-900 hover:bg-neutral-850 text-neutral-300 rounded border border-neutral-800 text-[10px] font-semibold transition"
              >
                Scan Sites (R C)
              </button>
            )}
          </div>
        </div>

        {/* Footer info logs */}
        <div className="border-t border-neutral-900 pt-4 space-y-2 text-[11px]">
          <div className="flex items-center justify-between px-1">
            <span className="flex items-center gap-1.5 text-neutral-500">
              <Activity className="h-3.5 w-3.5 text-emerald-500" />
              SEO Engine Core
            </span>
            <span className="text-emerald-500 font-mono text-[9px] bg-emerald-950/40 px-1 rounded border border-emerald-900/40">
              OK
            </span>
          </div>
          <div className="flex items-center justify-between px-1">
            <span className="flex items-center gap-1.5 text-neutral-500">
              <CheckCircle2 className="h-3.5 w-3.5 text-neutral-600" />
              Sitemap Sync
            </span>
            <span className="text-neutral-400 font-mono text-[9px]">
              DAILY
            </span>
          </div>
        </div>
      </aside>

      {/* Main Panel */}
      <main className="flex-1 flex flex-col h-full overflow-hidden">
        {/* Persistent Top Header */}
        <header className="h-14 border-b border-neutral-900 bg-[#0A0A0C]/90 backdrop-blur-md px-6 flex items-center justify-between shrink-0">
          <div className="flex items-center gap-4 w-1/2">
            <button
              onClick={() => setCommandPaletteOpen(true)}
              className="flex items-center justify-between w-full max-w-sm bg-[#111115] border border-neutral-800/80 rounded-lg px-3 py-1.5 text-left text-xs text-neutral-400 hover:border-neutral-700 hover:text-neutral-200 transition"
            >
              <span className="flex items-center gap-2">
                <Search className="h-3.5 w-3.5 text-neutral-500" />
                Ask Copilot or search anything...
              </span>
              <span className="hidden sm:inline-flex items-center gap-0.5 text-[10px] font-mono text-neutral-500 bg-neutral-900 px-1.5 py-0.5 rounded border border-neutral-800">
                ⌘K
              </span>
            </button>
          </div>

          <div className="flex items-center gap-4">
            <span className="hidden md:inline-flex items-center gap-1 bg-emerald-950/30 border border-emerald-900/50 text-emerald-400 text-[10px] px-2.5 py-1 rounded-full font-mono">
              <Sparkles className="h-3 w-3 text-emerald-400" />
              AI STRATEGY SYSTEM ACTIVE
            </span>
            <div className="h-7 w-7 rounded bg-neutral-800 border border-neutral-700 flex items-center justify-center text-xs font-semibold text-neutral-200">
              ZG
            </div>
          </div>
        </header>

        {/* Page Content area with scroll wrapper */}
        <div className="flex-1 overflow-hidden relative">
          {children}
        </div>
      </main>

      {/* Dynamic Floating Toast System */}
      {toast && (
        <div className="fixed bottom-6 right-6 z-50 flex items-center gap-3 bg-[#0E0E12] border border-neutral-800 text-neutral-200 text-xs py-3 px-4 rounded-xl shadow-2xl animate-slide-up max-w-md">
          {toast.type === "success" && <Check className="h-4 w-4 text-emerald-500 shrink-0" />}
          {toast.type === "warning" && <AlertTriangle className="h-4 w-4 text-amber-500 shrink-0" />}
          {toast.type === "info" && <Info className="h-4 w-4 text-blue-500 shrink-0" />}
          <p className="font-medium">{toast.message}</p>
        </div>
      )}
    </div>
  );
};
