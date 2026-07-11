"use client";

import React, { useState } from "react";
import {
  TrendingUp,
  Search,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  ArrowUpRight,
  Filter,
  Layers,
  FileText,
  Link2,
  Settings,
  Activity,
  Send,
  Zap,
} from "lucide-react";

interface ActionItem {
  id: string;
  title: string;
  description: string;
  category: "Content" | "Backlinks" | "Keywords" | "Technical" | "Competitors";
  impact: "CRITICAL" | "HIGH" | "MEDIUM";
  roiScore: number;
  timeToExecute: string;
}

const INITIAL_ACTIONS: ActionItem[] = [
  {
    id: "act-1",
    title: "Optimize Online Yoga Teacher Program landing page for intent 'Yoga Teacher Training'",
    description: "Our current page ranks #8 but has 42% lower keyword density for 'certification requirements' than the top 3 competitors. Increase authority signals and add a certificate syllabus FAQ accordion.",
    category: "Content",
    impact: "CRITICAL",
    roiScore: 94,
    timeToExecute: "25 min",
  },
  {
    id: "act-2",
    title: "Acquire backlink from domain 'yogajournal-authority.com' (DR 78)",
    description: "Identified a broken link opportunity on their 'Top Corporate Wellness Solutions 2024' article. We have a matching resource: 'The Ultimate Guide to Corporate Yoga Productivity Benefits'.",
    category: "Backlinks",
    impact: "HIGH",
    roiScore: 89,
    timeToExecute: "15 min",
  },
  {
    id: "act-3",
    title: "Target emerging high-intent keyword 'NRI Online Yoga classes'",
    description: "Search volume is up 140% month-over-month. Competitor difficulty is low (KD 12). Create an optimized landing page showcasing flexible time-zone scheduling.",
    category: "Keywords",
    impact: "HIGH",
    roiScore: 85,
    timeToExecute: "40 min",
  },
  {
    id: "act-4",
    title: "Fix canonical tag duplication on '/classes/yoga-for-beginners'",
    description: "Search engines are crawling both query parameter variations and canonicalized root, diluting organic authority of the primary page.",
    category: "Technical",
    impact: "MEDIUM",
    roiScore: 72,
    timeToExecute: "10 min",
  },
  {
    id: "act-5",
    title: "Intercept 'Mindfulness fitness workshops' from key competitor",
    description: "A major competitor just dropped rankings on this keyword. Update our existing mindfulness post with three video modules to secure the #1 featured snippet.",
    category: "Competitors",
    impact: "MEDIUM",
    roiScore: 68,
    timeToExecute: "30 min",
  },
];

export default function DashboardShell() {
  const [filter, setFilter] = useState<string>("ALL");
  const [activeActions] = useState<ActionItem[]>(INITIAL_ACTIONS);
  const [completedIds, setCompletedIds] = useState<Set<string>>(new Set());
  const [copilotInput, setCopilotInput] = useState("");
  const [copilotMessages, setCopilotMessages] = useState([
    {
      role: "assistant",
      content: "Good morning! I have analyzed Zuga's SEO performance, recent competitor movements, and search console changes. Your top opportunities today are in high-intent Yoga Teacher Training and NRI program keywords. What would you like to build or optimize next?",
    },
  ]);

  const toggleComplete = (id: string) => {
    setCompletedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else {
        next.add(id);
      }
      return next;
    });
  };

  const handleCopilotSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!copilotInput.trim()) return;

    const userMsg = copilotInput;
    setCopilotMessages((prev) => [...prev, { role: "user", content: userMsg }]);
    setCopilotInput("");

    setTimeout(() => {
      let reply = "I am processing that request. Since Zuga Mission Control is currently in foundational stage, I am fully configured to intercept future crawls and process recommendations once database pipelines are active.";
      if (userMsg.toLowerCase().includes("yoga") || userMsg.toLowerCase().includes("keyword")) {
        reply = "Analyzing yoga keyword difficulty... Found 4 new low-KD long-tail keywords for Corporate Yoga Programs. I will append these recommendations to your main action queue once the Crawler module starts.";
      }
      setCopilotMessages((prev) => [...prev, { role: "assistant", content: reply }]);
    }, 800);
  };

  const filteredActions = activeActions.filter((action) => {
    if (filter === "ALL") return true;
    return action.category.toUpperCase() === filter.toUpperCase();
  });

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#0A0A0C]">
      {/* Sidebar Navigation */}
      <aside className="hidden md:flex flex-col w-64 border-r border-neutral-900 bg-[#0C0C0E] text-neutral-400 p-4 shrink-0">
        <div className="flex items-center gap-2 px-2 py-4 border-b border-neutral-900 mb-6">
          <div className="h-7 w-7 rounded bg-emerald-500 flex items-center justify-center text-black font-extrabold text-sm tracking-tighter">
            Z
          </div>
          <span className="font-semibold text-neutral-100 tracking-tight text-md">
            ZUGA MISSION CONTROL
          </span>
        </div>

        <nav className="flex-1 space-y-1">
          <button className="flex items-center gap-3 w-full px-3 py-2 text-sm font-medium rounded-lg bg-neutral-900 text-emerald-400">
            <Zap className="h-4 w-4" />
            Priority Feed
          </button>
          <button className="flex items-center gap-3 w-full px-3 py-2 text-sm font-medium rounded-lg hover:bg-neutral-900 hover:text-neutral-200 transition">
            <Layers className="h-4 w-4" />
            Recommendations
          </button>
          <button className="flex items-center gap-3 w-full px-3 py-2 text-sm font-medium rounded-lg hover:bg-neutral-900 hover:text-neutral-200 transition">
            <Search className="h-4 w-4" />
            Keyword Intelligence
          </button>
          <button className="flex items-center gap-3 w-full px-3 py-2 text-sm font-medium rounded-lg hover:bg-neutral-900 hover:text-neutral-200 transition">
            <Link2 className="h-4 w-4" />
            Backlink Engine
          </button>
          <button className="flex items-center gap-3 w-full px-3 py-2 text-sm font-medium rounded-lg hover:bg-neutral-900 hover:text-neutral-200 transition">
            <FileText className="h-4 w-4" />
            Competitor Tracker
          </button>
          <button className="flex items-center gap-3 w-full px-3 py-2 text-sm font-medium rounded-lg hover:bg-neutral-900 hover:text-neutral-200 transition">
            <Settings className="h-4 w-4" />
            System Setup
          </button>
        </nav>

        <div className="mt-auto border-t border-neutral-900 pt-4 space-y-3">
          <div className="flex items-center justify-between text-xs px-2">
            <span className="flex items-center gap-1.5">
              <Activity className="h-3.5 w-3.5 text-emerald-500 animate-pulse" />
              API Server
            </span>
            <span className="text-emerald-500 font-mono text-[10px] bg-emerald-950/40 px-1.5 py-0.5 rounded border border-emerald-900/30">
              HEALTHY
            </span>
          </div>
          <div className="flex items-center justify-between text-xs px-2">
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="h-3.5 w-3.5 text-neutral-500" />
              DB Migrations
            </span>
            <span className="text-neutral-400 font-mono text-[10px] bg-neutral-900 px-1.5 py-0.5 rounded border border-neutral-800">
              V1.0.0
            </span>
          </div>
        </div>
      </aside>

      {/* Main Container */}
      <main className="flex-1 flex flex-col h-full overflow-hidden">
        {/* Top Header */}
        <header className="h-14 border-b border-neutral-900 bg-[#0C0C0E]/50 backdrop-blur px-6 flex items-center justify-between shrink-0">
          <div className="flex items-center gap-4 w-1/2">
            <div className="relative w-full max-w-md">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-neutral-500" />
              <input
                type="text"
                placeholder="Search priority queue or ask Zuga AI... (⌘K)"
                className="w-full bg-[#141416] border border-neutral-800 rounded-lg py-1.5 pl-9 pr-4 text-xs text-neutral-300 placeholder-neutral-500 focus:outline-none focus:border-neutral-700"
              />
            </div>
          </div>

          <div className="flex items-center gap-3">
            <span className="hidden sm:inline-flex items-center gap-1 bg-[#152319] border border-emerald-900/30 text-emerald-400 text-[11px] px-2.5 py-1 rounded-full font-medium">
              <Sparkles className="h-3 w-3" />
              AI Intelligence Active
            </span>
            <div className="h-8 w-8 rounded-full bg-neutral-800 border border-neutral-700 flex items-center justify-center text-xs font-semibold text-neutral-300">
              ZG
            </div>
          </div>
        </header>

        <div className="flex-1 flex overflow-hidden">
          {/* Workspace: Action priority feed */}
          <section className="flex-1 overflow-y-auto p-6 space-y-6">
            <div className="flex flex-col gap-1.5">
              <h1 className="text-xl font-bold text-neutral-100 tracking-tight flex items-center gap-2">
                Today's Action Feed
                <span className="text-xs font-normal text-neutral-500 font-mono">
                  ({filteredActions.length} prioritized tasks)
                </span>
              </h1>
              <p className="text-xs text-neutral-400 max-w-2xl">
                No dashboards or empty charts. Execute these high-ROI actions to expand organic footprint, content relevance, and domain standing.
              </p>
            </div>

            {/* Quick Metrics */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-[#0C0C0E] border border-neutral-900 p-4 rounded-xl space-y-1">
                <span className="text-[10px] text-neutral-500 uppercase tracking-wider font-semibold">
                  Domain Authority
                </span>
                <div className="flex items-baseline gap-2">
                  <span className="text-lg font-bold text-neutral-200">48</span>
                  <span className="text-emerald-500 text-xs flex items-center">
                    +3 <TrendingUp className="h-3 w-3 inline ml-0.5" />
                  </span>
                </div>
              </div>
              <div className="bg-[#0C0C0E] border border-neutral-900 p-4 rounded-xl space-y-1">
                <span className="text-[10px] text-neutral-500 uppercase tracking-wider font-semibold">
                  Organic Footprint
                </span>
                <div className="flex items-baseline gap-2">
                  <span className="text-lg font-bold text-neutral-200">12.4K</span>
                  <span className="text-emerald-500 text-xs flex items-center">
                    +18% <TrendingUp className="h-3 w-3 inline ml-0.5" />
                  </span>
                </div>
              </div>
              <div className="bg-[#0C0C0E] border border-neutral-900 p-4 rounded-xl space-y-1">
                <span className="text-[10px] text-neutral-500 uppercase tracking-wider font-semibold">
                  Backlinks Target
                </span>
                <div className="flex items-baseline gap-2">
                  <span className="text-lg font-bold text-neutral-200">88 / 150</span>
                  <span className="text-neutral-500 text-xs">This month</span>
                </div>
              </div>
              <div className="bg-[#0C0C0E] border border-neutral-900 p-4 rounded-xl space-y-1">
                <span className="text-[10px] text-neutral-500 uppercase tracking-wider font-semibold">
                  Pending Growth ROI
                </span>
                <div className="flex items-baseline gap-2">
                  <span className="text-lg font-bold text-emerald-400">940 pts</span>
                  <span className="text-neutral-500 text-xs">Unresolved</span>
                </div>
              </div>
            </div>

            {/* Filters */}
            <div className="flex items-center justify-between border-b border-neutral-900 pb-3">
              <div className="flex items-center gap-1.5 overflow-x-auto text-xs">
                <span className="text-neutral-500 flex items-center gap-1 mr-2">
                  <Filter className="h-3.5 w-3.5" /> Filter:
                </span>
                {["ALL", "CONTENT", "BACKLINKS", "KEYWORDS", "TECHNICAL", "COMPETITORS"].map((cat) => (
                  <button
                    key={cat}
                    onClick={() => setFilter(cat)}
                    className={`px-3 py-1 rounded-full border transition ${
                      filter === cat
                        ? "bg-emerald-950/30 border-emerald-500/50 text-emerald-400"
                        : "bg-transparent border-neutral-800 text-neutral-400 hover:border-neutral-700 hover:text-neutral-200"
                    }`}
                  >
                    {cat}
                  </button>
                ))}
              </div>
            </div>

            {/* Recommendations List */}
            <div className="space-y-3">
              {filteredActions.length === 0 ? (
                <div className="text-center py-12 border border-dashed border-neutral-900 rounded-xl">
                  <AlertCircle className="h-8 w-8 text-neutral-600 mx-auto mb-2" />
                  <p className="text-sm text-neutral-400">No active priorities in this segment.</p>
                </div>
              ) : (
                filteredActions.map((action) => {
                  const isCompleted = completedIds.has(action.id);
                  return (
                    <div
                      key={action.id}
                      className={`group border rounded-xl p-4 transition duration-200 bg-[#0C0C0E] ${
                        isCompleted
                          ? "border-neutral-950 opacity-40"
                          : "border-neutral-900 hover:border-neutral-800"
                      }`}
                    >
                      <div className="flex items-start gap-3">
                        <button
                          onClick={() => toggleComplete(action.id)}
                          className={`mt-1 h-4 w-4 rounded-full border flex items-center justify-center shrink-0 transition ${
                            isCompleted
                              ? "bg-emerald-500/20 border-emerald-500 text-emerald-400"
                              : "border-neutral-700 hover:border-emerald-500"
                          }`}
                        >
                          {isCompleted && <span className="h-2 w-2 rounded-full bg-emerald-400" />}
                        </button>

                        <div className="flex-1 space-y-1.5">
                          <div className="flex flex-wrap items-center gap-2">
                            <span
                              className={`text-[9px] font-mono font-semibold px-2 py-0.5 rounded ${
                                action.impact === "CRITICAL"
                                  ? "bg-red-950/50 text-red-400 border border-red-900/40"
                                  : action.impact === "HIGH"
                                    ? "bg-orange-950/50 text-orange-400 border border-orange-900/40"
                                    : "bg-blue-950/50 text-blue-400 border border-blue-900/40"
                              }`}
                            >
                              {action.impact}
                            </span>
                            <span className="text-[10px] text-neutral-500 font-medium">
                              {action.category}
                            </span>
                            <span className="text-[10px] text-neutral-500">• Est: {action.timeToExecute}</span>
                          </div>

                          <h3
                            className={`text-sm font-semibold text-neutral-200 tracking-tight group-hover:text-neutral-50 transition ${
                              isCompleted ? "line-through text-neutral-500" : ""
                            }`}
                          >
                            {action.title}
                          </h3>

                          <p className="text-xs text-neutral-400 leading-relaxed max-w-3xl">
                            {action.description}
                          </p>

                          {!isCompleted && (
                            <div className="pt-2 flex items-center gap-3">
                              <button className="flex items-center gap-1 text-xs font-semibold text-emerald-400 hover:text-emerald-300 transition">
                                Launch Action Interface
                                <ArrowUpRight className="h-3.5 w-3.5" />
                              </button>
                            </div>
                          )}
                        </div>

                        {/* ROI Score Badge */}
                        <div className="text-right hidden sm:block">
                          <div className="text-[10px] text-neutral-500 font-mono">ROI SCORE</div>
                          <div className="text-md font-extrabold text-neutral-200 font-mono">
                            {action.roiScore}
                          </div>
                        </div>
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </section>

          {/* Copilot conversational intelligence pane */}
          <section className="hidden lg:flex flex-col w-96 border-l border-neutral-900 bg-[#0C0C0E]/30 shrink-0 overflow-hidden">
            <div className="p-4 border-b border-neutral-900 flex items-center justify-between">
              <span className="text-xs font-bold text-neutral-300 flex items-center gap-1.5 uppercase tracking-wider">
                <Sparkles className="h-4 w-4 text-emerald-400 animate-pulse" />
                Zuga AI Copilot
              </span>
              <span className="text-[9px] font-mono bg-emerald-950/40 text-emerald-400 border border-emerald-900/50 px-2 py-0.5 rounded">
                INTELLIGENT
              </span>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {copilotMessages.map((msg, index) => (
                <div
                  key={index}
                  className={`p-3.5 rounded-xl text-xs leading-relaxed border ${
                    msg.role === "assistant"
                      ? "bg-[#0E0E11] border-neutral-900 text-neutral-300"
                      : "bg-[#16161B] border-neutral-800 text-neutral-200 self-end ml-6"
                  }`}
                >
                  <p className="font-semibold text-neutral-400 mb-1">
                    {msg.role === "assistant" ? "Zuga Copilot" : "You"}
                  </p>
                  <p>{msg.content}</p>
                </div>
              ))}
            </div>

            {/* Chat Input */}
            <form onSubmit={handleCopilotSubmit} className="p-4 border-t border-neutral-900 bg-[#0A0A0C]">
              <div className="relative">
                <input
                  type="text"
                  value={copilotInput}
                  onChange={(e) => setCopilotInput(e.target.value)}
                  placeholder="Ask for gaps, analysis, keywords..."
                  className="w-full bg-[#141416] border border-neutral-800 rounded-lg py-2 pl-3 pr-10 text-xs text-neutral-300 placeholder-neutral-500 focus:outline-none focus:border-neutral-700"
                />
                <button
                  type="submit"
                  className="absolute right-2 top-1/2 -translate-y-1/2 h-6 w-6 rounded bg-emerald-500 hover:bg-emerald-400 flex items-center justify-center text-black transition"
                >
                  <Send className="h-3 w-3" />
                </button>
              </div>
              <div className="mt-2 text-[10px] text-neutral-500 text-center">
                Press Enter to consult Zuga's SEO knowledge graph.
              </div>
            </form>
          </section>
        </div>
      </main>
    </div>
  );
}
