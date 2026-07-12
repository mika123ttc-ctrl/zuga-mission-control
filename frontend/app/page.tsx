"use client";

import React, { useState } from "react";
import { useAppState } from "./context/AppContext";
import {
  TrendingUp,
  Award,
  Users,
  Target,
  Sparkles,
  ArrowUpRight,
  ChevronRight,
  TrendingDown,
  Play,
  Calendar,
  Layers,
  Search,
  CheckCircle,
  HelpCircle,
  ExternalLink
} from "lucide-react";
import Link from "next/link";

export default function OverviewPage() {
  const {
    keywords,
    recommendations,
    competitors,
    isCrawling,
    startCrawl,
    completeRecommendation
  } = useAppState();

  const [activeCopilotTab, setActiveCopilotTab] = useState<"insights" | "wins">("insights");

  // Calculations for overview stats
  const activePriorities = recommendations.filter((r) => r.status === "PENDING");
  const completedPriorities = recommendations.filter((r) => r.status === "COMPLETED");

  // Sum total ROI potential
  const totalRoiUnresolved = activePriorities.reduce((acc, curr) => acc + curr.roiScore, 0);

  // Top 3 highest ROI priorities
  const topPriorities = [...activePriorities]
    .sort((a, b) => b.roiScore - a.roiScore)
    .slice(0, 3);

  // Recent SEO Wins log
  const recentWins = [
    {
      id: "win-1",
      topic: "NRI Yoga classes clusters",
      change: "Ranked #42 → #12",
      impact: "+35% Organic CTR",
      date: "Today",
      details: "Following NRI yoga weekend schedules semantic optimization."
    },
    {
      id: "win-2",
      topic: "Core Web Vitals Cumulative Shift",
      change: "CLS 0.12 → 0.04 (Passed)",
      impact: "Better search eligibility status",
      date: "3 days ago",
      details: "Image dimension placeholders successfully updated in React layout headers."
    },
    {
      id: "win-3",
      topic: "Broken link acquisition (health-digest)",
      change: "DR 62 backlink secured",
      impact: "+1.2 Domain Rating boost",
      date: "1 week ago",
      details: "Corporate yoga outreach replace template pitch accepted."
    }
  ];

  return (
    <div className="h-full overflow-y-auto p-6 space-y-6">
      {/* Title block */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-neutral-900 pb-5">
        <div>
          <div className="text-[10px] font-mono text-emerald-400 font-bold uppercase tracking-widest flex items-center gap-1.5 mb-1">
            <Sparkles className="h-3.5 w-3.5" />
            Organic growth command feed
          </div>
          <h1 className="text-xl md:text-2xl font-extrabold text-neutral-100 tracking-tight">
            Zuga SEO Mission Control
          </h1>
          <p className="text-xs text-neutral-400 max-w-xl mt-0.5">
            Answering the critical daily growth question: <span className="text-neutral-200 font-medium">"What high-ROI content and technical actions should I execute next?"</span>
          </p>
        </div>

        <div className="flex items-center gap-2">
          {isCrawling ? (
            <button
              disabled
              className="px-3 py-1.5 rounded-lg bg-emerald-950/20 border border-emerald-900 text-emerald-400 text-xs font-semibold flex items-center gap-2"
            >
              <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
              Crawling Node Nodes...
            </button>
          ) : (
            <button
              onClick={startCrawl}
              className="px-3.5 py-1.5 rounded-lg bg-[#111115] hover:bg-neutral-900 border border-neutral-800 text-neutral-200 hover:text-neutral-50 text-xs font-semibold flex items-center gap-2 transition"
            >
              <Play className="h-3.5 w-3.5 text-neutral-500" />
              Run SEO Crawl
            </button>
          )}
        </div>
      </div>

      {/* KPI Performance Section (No Vanity Metrics, Only Actionable Health) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Core Health Score */}
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-2 relative overflow-hidden group">
          <div className="absolute top-0 left-0 w-1 h-full bg-emerald-500" />
          <div className="flex items-center justify-between">
            <span className="text-[10px] text-neutral-500 uppercase tracking-widest font-mono font-semibold">
              SEO Health Index
            </span>
            <Award className="h-4 w-4 text-emerald-500" />
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-extrabold text-neutral-100 font-mono">92%</span>
            <span className="text-emerald-500 text-[10px] font-mono flex items-center gap-0.5 font-bold">
              +2.1% <TrendingUp className="h-3 w-3" />
            </span>
          </div>
          <p className="text-[11px] text-neutral-400">
            Weighted on sitemap health, CWV pass rate, & index status.
          </p>
        </div>

        {/* Actionable Traffic Index */}
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-2 relative overflow-hidden group">
          <div className="absolute top-0 left-0 w-1 h-full bg-blue-500" />
          <div className="flex items-center justify-between">
            <span className="text-[10px] text-neutral-500 uppercase tracking-widest font-mono font-semibold">
              Organic Footprint
            </span>
            <Users className="h-4 w-4 text-blue-500" />
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-extrabold text-neutral-100 font-mono">14,240</span>
            <span className="text-emerald-500 text-[10px] font-mono flex items-center gap-0.5 font-bold">
              +14% <TrendingUp className="h-3 w-3" />
            </span>
          </div>
          <p className="text-[11px] text-neutral-400">
            Monthly visitors. Average organic position is <span className="text-neutral-200">18.4</span>.
          </p>
        </div>

        {/* Pending Growth Potential */}
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-2 relative overflow-hidden group">
          <div className="absolute top-0 left-0 w-1 h-full bg-amber-500" />
          <div className="flex items-center justify-between">
            <span className="text-[10px] text-neutral-500 uppercase tracking-widest font-mono font-semibold">
              Pending Growth ROI
            </span>
            <Layers className="h-4 w-4 text-amber-500" />
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-extrabold text-neutral-100 font-mono">{totalRoiUnresolved} pts</span>
            <span className="text-neutral-400 text-[11px] font-mono">
              {activePriorities.length} issues open
            </span>
          </div>
          <p className="text-[11px] text-neutral-400">
            Complete high-ROI cues below to capture target value.
          </p>
        </div>

        {/* Estimated Search Leads */}
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-2 relative overflow-hidden group">
          <div className="absolute top-0 left-0 w-1 h-full bg-indigo-500" />
          <div className="flex items-center justify-between">
            <span className="text-[10px] text-neutral-500 uppercase tracking-widest font-mono font-semibold">
              Search Lead Yield
            </span>
            <Target className="h-4 w-4 text-indigo-500" />
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-extrabold text-neutral-100 font-mono">4.2%</span>
            <span className="text-emerald-500 text-[10px] font-mono flex items-center gap-0.5 font-bold">
              +0.8% <TrendingUp className="h-3 w-3" />
            </span>
          </div>
          <p className="text-[11px] text-neutral-400">
            Conversion of syllabus & training form submissions.
          </p>
        </div>
      </div>

      {/* Main Grid: Priorities Feed + Conversational Intelligence Column */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Core Priorities feed (Linear Vercel inspired) */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between border-b border-neutral-900 pb-2">
            <h2 className="text-sm font-bold text-neutral-200 tracking-tight flex items-center gap-2">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
              Primary Action Feed
            </h2>
            <Link
              href="/recommendations"
              className="text-xs text-emerald-400 hover:text-emerald-300 font-semibold flex items-center gap-1 transition"
            >
              Configure all recommendations <ChevronRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          <div className="space-y-3">
            {topPriorities.length === 0 ? (
              <div className="text-center py-10 border border-neutral-900 rounded-xl bg-[#09090C]">
                <p className="text-xs text-neutral-400">All recommended actions are completed! Amazing job.</p>
              </div>
            ) : (
              topPriorities.map((rec) => (
                <div
                  key={rec.id}
                  className="group relative border border-neutral-900 hover:border-neutral-800 bg-[#0A0A0C] rounded-xl p-4 transition duration-200"
                >
                  <div className="flex items-start gap-3">
                    <button
                      onClick={() => completeRecommendation(rec.id)}
                      className="mt-1 h-4.5 w-4.5 rounded-full border border-neutral-700 hover:border-emerald-500 flex items-center justify-center text-xs shrink-0 transition group-hover:bg-neutral-900"
                      title="Quick Complete Action"
                    >
                      <span className="h-2 w-2 rounded-full bg-transparent hover:bg-emerald-500" />
                    </button>

                    <div className="flex-1 space-y-1.5">
                      <div className="flex flex-wrap items-center gap-2 text-[10px]">
                        <span
                          className={`font-mono font-bold px-2 py-0.5 rounded ${
                            rec.priority === "CRITICAL"
                              ? "bg-red-950/40 text-red-400 border border-red-900/40"
                              : rec.priority === "HIGH"
                                ? "bg-orange-950/40 text-orange-400 border border-orange-900/40"
                                : "bg-blue-950/40 text-blue-400 border border-blue-900/40"
                          }`}
                        >
                          {rec.priority}
                        </span>
                        <span className="text-neutral-500 font-medium">{rec.category}</span>
                        <span className="text-neutral-500">• Est: {rec.timeToExecute}</span>
                      </div>

                      <h3 className="text-sm font-bold text-neutral-200 tracking-tight group-hover:text-neutral-100">
                        {rec.title}
                      </h3>
                      <p className="text-xs text-neutral-400 leading-relaxed">
                        {rec.description}
                      </p>

                      <div className="pt-1.5 flex items-center gap-3">
                        <Link
                          href="/recommendations"
                          className="text-[11px] font-semibold text-emerald-400 hover:text-emerald-300 flex items-center gap-1 transition"
                        >
                          Review Steps
                          <ArrowUpRight className="h-3 w-3" />
                        </Link>
                      </div>
                    </div>

                    <div className="text-right hidden sm:block shrink-0 pl-4">
                      <div className="text-[9px] text-neutral-500 font-mono font-bold uppercase tracking-wider">
                        ROI VALUE
                      </div>
                      <div className="text-md font-extrabold text-neutral-200 font-mono">
                        {rec.roiScore}
                      </div>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Conversational & Drift Analytics column */}
        <div className="space-y-4">
          <div className="border-b border-neutral-900 pb-2">
            <h2 className="text-sm font-bold text-neutral-200 tracking-tight">
              Intelligence Stream
            </h2>
          </div>

          <div className="bg-[#0A0A0C] border border-neutral-900 rounded-xl overflow-hidden flex flex-col h-[320px]">
            {/* Tabs */}
            <div className="flex items-center border-b border-neutral-900 bg-neutral-950/40 p-1">
              <button
                onClick={() => setActiveCopilotTab("insights")}
                className={`flex-1 py-1.5 text-center text-xs font-semibold rounded-md transition ${
                  activeCopilotTab === "insights"
                    ? "bg-[#111115] text-emerald-400 border border-neutral-800"
                    : "text-neutral-400 hover:text-neutral-200"
                }`}
              >
                Gaps & Gaps
              </button>
              <button
                onClick={() => setActiveCopilotTab("wins")}
                className={`flex-1 py-1.5 text-center text-xs font-semibold rounded-md transition ${
                  activeCopilotTab === "wins"
                    ? "bg-[#111115] text-emerald-400 border border-neutral-800"
                    : "text-neutral-400 hover:text-neutral-200"
                }`}
              >
                Recent Wins
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {activeCopilotTab === "insights" ? (
                <div className="space-y-3.5">
                  <div className="p-3 bg-[#0F0F13] border border-neutral-900 rounded-lg space-y-1.5 text-xs">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-amber-500 font-mono text-[10px] uppercase tracking-wider">
                        Competitor Overlap
                      </span>
                      <span className="text-[10px] text-neutral-500">Urgent</span>
                    </div>
                    <p className="text-neutral-300 leading-relaxed">
                      Competitor <span className="text-neutral-100 font-medium">yogaworks-academy.com</span> just launched a detailed syllabus guide. They are drifting into our core traffic for 'online yoga teacher training' variations.
                    </p>
                    <Link href="/competitors" className="inline-flex items-center gap-1 text-[11px] text-emerald-400 hover:underline font-semibold">
                      Inspect drift page <ArrowUpRight className="h-3 w-3" />
                    </Link>
                  </div>

                  <div className="p-3 bg-[#0F0F13] border border-neutral-900 rounded-lg space-y-1.5 text-xs">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-emerald-400 font-mono text-[10px] uppercase tracking-wider">
                        High Search Volume Opportunity
                      </span>
                      <span className="text-[10px] text-neutral-500">High Volume</span>
                    </div>
                    <p className="text-neutral-300 leading-relaxed">
                      'NRI online yoga classes' monthly query density rose <span className="text-neutral-100 font-semibold">+140%</span>. Zugar's current authority ranks at <span className="text-neutral-100">#42</span>, but KD difficulty is only <span className="text-neutral-100 font-semibold">12</span>.
                    </p>
                    <Link href="/keywords" className="inline-flex items-center gap-1 text-[11px] text-emerald-400 hover:underline font-semibold">
                      Add to primary content track <ArrowUpRight className="h-3 w-3" />
                    </Link>
                  </div>
                </div>
              ) : (
                <div className="space-y-3">
                  {recentWins.map((win) => (
                    <div
                      key={win.id}
                      className="border-b border-neutral-900 pb-3 last:border-b-0 last:pb-0 space-y-1 text-xs"
                    >
                      <div className="flex items-center justify-between text-[11px]">
                        <span className="font-bold text-neutral-200">{win.topic}</span>
                        <span className="text-emerald-500 font-mono font-medium">{win.change}</span>
                      </div>
                      <p className="text-neutral-400 text-[11px]">
                        {win.details}
                      </p>
                      <div className="text-[10px] text-neutral-500 font-mono flex items-center gap-1">
                        <span className="text-emerald-400 font-semibold">{win.impact}</span> • {win.date}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
