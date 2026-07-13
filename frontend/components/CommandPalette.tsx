"use client";

import React, { useEffect, useState } from "react";
import { useAppState } from "../app/context/AppContext";
import { Search, Compass, CheckSquare, Sparkles, X, ArrowRight, CornerDownLeft, Terminal } from "lucide-react";
import { useRouter } from "next/navigation";

export const CommandPalette: React.FC = () => {
  const { commandPaletteOpen, setCommandPaletteOpen, keywords, recommendations, startCrawl } = useAppState();
  const [query, setQuery] = useState("");
  const router = useRouter();

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        setCommandPaletteOpen(!commandPaletteOpen);
      }
      if (e.key === "Escape") {
        setCommandPaletteOpen(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [commandPaletteOpen, setCommandPaletteOpen]);

  if (!commandPaletteOpen) return null;

  const navigationItems = [
    { name: "Go to Overview", shortcut: "G O", path: "/" },
    { name: "Go to Keywords Intelligence", shortcut: "G K", path: "/keywords" },
    { name: "Go to Competitor Tracker", shortcut: "G C", path: "/competitors" },
    { name: "Go to Action Recommendations", shortcut: "G R", path: "/recommendations" },
    { name: "Go to Backlinks Engine", shortcut: "G B", path: "/backlinks" },
    { name: "Go to PDF Reports Studio", shortcut: "G P", path: "/reports" },
    { name: "Go to Interactive SEO Content Editor", shortcut: "G E", path: "/content" },
    { name: "Go to Engineering Technical SEO Monitor", shortcut: "G T", path: "/technical" },
  ];

  const actionItems = [
    {
      name: "Run Automated Site & Competitor Crawl",
      shortcut: "R C",
      action: () => {
        startCrawl();
        setCommandPaletteOpen(false);
      },
    },
  ];

  const filteredNavigation = navigationItems.filter((item) =>
    item.name.toLowerCase().includes(query.toLowerCase())
  );

  const filteredKeywords = keywords
    .filter((kw) => kw.phrase.toLowerCase().includes(query.toLowerCase()))
    .slice(0, 3);

  const filteredRecs = recommendations
    .filter((rec) => rec.title.toLowerCase().includes(query.toLowerCase()))
    .slice(0, 3);

  const handleNavigate = (path: string) => {
    router.push(path);
    setCommandPaletteOpen(false);
    setQuery("");
  };

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center pt-[15vh] px-4 bg-black/70 backdrop-blur-sm animate-fade-in">
      <div className="w-full max-w-xl bg-[#0E0E11] border border-neutral-800 rounded-xl shadow-2xl overflow-hidden text-neutral-200">
        {/* Search Input bar */}
        <div className="flex items-center gap-3 px-4 py-3.5 border-b border-neutral-900">
          <Search className="h-4 w-4 text-neutral-500 shrink-0" />
          <input
            type="text"
            placeholder="Type a page, keyword, recommendation, or command..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="flex-1 bg-transparent border-none text-sm text-neutral-100 placeholder-neutral-500 outline-none focus:ring-0"
            autoFocus
          />
          <button
            onClick={() => setCommandPaletteOpen(false)}
            className="p-1 rounded hover:bg-neutral-900 text-neutral-500 hover:text-neutral-300 transition"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        </div>

        {/* Results Panel */}
        <div className="max-h-[360px] overflow-y-auto p-2 space-y-3">
          {/* Pages */}
          {filteredNavigation.length > 0 && (
            <div>
              <div className="px-2 py-1 text-[10px] font-mono font-bold text-neutral-500 uppercase tracking-wider">
                Pages & Navigation
              </div>
              <div className="space-y-0.5 mt-1">
                {filteredNavigation.map((item) => (
                  <button
                    key={item.name}
                    onClick={() => handleNavigate(item.path)}
                    className="w-full flex items-center justify-between px-2 py-2 rounded-lg text-xs hover:bg-[#16161B] text-neutral-300 hover:text-neutral-100 transition group text-left"
                  >
                    <span className="flex items-center gap-2">
                      <Compass className="h-3.5 w-3.5 text-neutral-500 group-hover:text-emerald-400 transition" />
                      {item.name}
                    </span>
                    <span className="flex items-center gap-1.5">
                      <span className="text-[10px] font-mono text-neutral-500 bg-[#1D1D22] border border-neutral-800 px-1.5 py-0.5 rounded">
                        {item.shortcut}
                      </span>
                      <CornerDownLeft className="h-3 w-3 text-neutral-600 opacity-0 group-hover:opacity-100 transition" />
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Quick Actions */}
          {query.length === 0 && (
            <div>
              <div className="px-2 py-1 text-[10px] font-mono font-bold text-neutral-500 uppercase tracking-wider">
                Quick Actions
              </div>
              <div className="space-y-0.5 mt-1">
                {actionItems.map((item) => (
                  <button
                    key={item.name}
                    onClick={item.action}
                    className="w-full flex items-center justify-between px-2 py-2 rounded-lg text-xs hover:bg-[#16161B] text-neutral-300 hover:text-neutral-100 transition group text-left"
                  >
                    <span className="flex items-center gap-2">
                      <Terminal className="h-3.5 w-3.5 text-emerald-500" />
                      {item.name}
                    </span>
                    <span className="text-[10px] font-mono text-neutral-500 bg-[#1D1D22] border border-neutral-800 px-1.5 py-0.5 rounded">
                      {item.shortcut}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Matches in Recommendations */}
          {filteredRecs.length > 0 && query.length > 0 && (
            <div>
              <div className="px-2 py-1 text-[10px] font-mono font-bold text-neutral-500 uppercase tracking-wider">
                Matching Recommendations
              </div>
              <div className="space-y-0.5 mt-1">
                {filteredRecs.map((rec) => (
                  <button
                    key={rec.id}
                    onClick={() => handleNavigate("/recommendations")}
                    className="w-full flex items-center justify-between px-2 py-2 rounded-lg text-xs hover:bg-[#16161B] text-neutral-300 hover:text-neutral-100 transition group text-left"
                  >
                    <span className="flex items-center gap-2 truncate pr-4">
                      <CheckSquare className="h-3.5 w-3.5 text-emerald-500 shrink-0" />
                      <span className="truncate">{rec.title}</span>
                    </span>
                    <ArrowRight className="h-3 w-3 text-neutral-600 group-hover:text-emerald-400 shrink-0" />
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Matches in Keywords */}
          {filteredKeywords.length > 0 && query.length > 0 && (
            <div>
              <div className="px-2 py-1 text-[10px] font-mono font-bold text-neutral-500 uppercase tracking-wider">
                Matching Tracked Keywords
              </div>
              <div className="space-y-0.5 mt-1">
                {filteredKeywords.map((kw) => (
                  <button
                    key={kw.id}
                    onClick={() => handleNavigate("/keywords")}
                    className="w-full flex items-center justify-between px-2 py-2 rounded-lg text-xs hover:bg-[#16161B] text-neutral-300 hover:text-neutral-100 transition group text-left"
                  >
                    <span className="flex items-center gap-2">
                      <Sparkles className="h-3.5 w-3.5 text-amber-500" />
                      <span>{kw.phrase}</span>
                      <span className="text-[10px] font-mono text-neutral-500 bg-[#141416] px-1 rounded border border-neutral-800">
                        Rank #{kw.ranking}
                      </span>
                    </span>
                    <ArrowRight className="h-3 w-3 text-neutral-600 group-hover:text-emerald-400" />
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Footer shortcuts helper */}
        <div className="flex items-center justify-between px-4 py-2 border-t border-neutral-900 bg-[#0A0A0C] text-[10px] text-neutral-500">
          <div className="flex items-center gap-1">
            <span>Use</span>
            <kbd className="px-1.5 py-0.5 rounded bg-neutral-900 border border-neutral-800">↑↓</kbd>
            <span>to navigate,</span>
            <kbd className="px-1.5 py-0.5 rounded bg-neutral-900 border border-neutral-800">Enter</kbd>
            <span>to select.</span>
          </div>
          <div>
            <span>Esc to close</span>
          </div>
        </div>
      </div>
    </div>
  );
};
