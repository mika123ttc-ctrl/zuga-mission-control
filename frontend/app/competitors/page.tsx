"use client";

import React, { useState } from "react";
import { useAppState } from "../context/AppContext";
import {
  Sparkles,
  ExternalLink,
  ArrowUpRight,
  TrendingUp,
  TrendingDown,
  AlertTriangle,
  FileText,
  Clock,
  Layers,
  Percent
} from "lucide-react";

export default function CompetitorsPage() {
  const { competitors } = useAppState();
  const [selectedCompId, setSelectedCompId] = useState<string>(competitors[0]?.id || "");

  const activeCompetitor = competitors.find((c) => c.id === selectedCompId) || competitors[0];

  return (
    <div className="h-full overflow-y-auto p-6 space-y-6">
      {/* Title block */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-neutral-900 pb-5">
        <div>
          <div className="text-[10px] font-mono text-emerald-400 font-bold uppercase tracking-widest flex items-center gap-1.5 mb-1">
            <Sparkles className="h-3.5 w-3.5" />
            Competitive search drift
          </div>
          <h1 className="text-xl md:text-2xl font-extrabold text-neutral-100 tracking-tight">
            Competitor Intelligence
          </h1>
          <p className="text-xs text-neutral-400 max-w-xl mt-0.5">
            Intercept organic traffic flows, audit competitor gap models, and address search visibility drift immediately.
          </p>
        </div>
      </div>

      {/* Competitor list Grid Selector */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {competitors.map((comp) => {
          const isSelected = comp.id === selectedCompId;
          return (
            <button
              key={comp.id}
              onClick={() => setSelectedCompId(comp.id)}
              className={`p-4 rounded-xl border text-left transition relative overflow-hidden group flex flex-col justify-between h-[120px] ${
                isSelected
                  ? "bg-[#0A0A0C] border-emerald-500/50 shadow-emerald-950/20 shadow-md"
                  : "bg-[#0A0A0C]/50 border-neutral-900 hover:border-neutral-800"
              }`}
            >
              {isSelected && (
                <div className="absolute top-0 right-0 h-1 w-full bg-emerald-500" />
              )}
              <div className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-extrabold text-neutral-200 group-hover:text-neutral-50 truncate pr-2">
                    {comp.domain}
                  </span>
                  <span
                    className={`font-mono text-[9px] font-bold px-1.5 py-0.5 rounded ${
                      comp.driftStatus === "GAINING"
                        ? "bg-red-950/40 text-red-400 border border-red-900/30"
                        : comp.driftStatus === "LOSING"
                          ? "bg-emerald-950/40 text-emerald-400 border border-emerald-900/30"
                          : "bg-neutral-900 text-neutral-400 border border-neutral-800"
                    }`}
                  >
                    {comp.driftStatus === "GAINING" ? "DRIFT GAIN" : comp.driftStatus === "LOSING" ? "DRIFT LOSS" : "STABLE"}
                  </span>
                </div>
                <div className="text-[10px] text-neutral-500">
                  DA Authority: <span className="text-neutral-300 font-bold font-mono">{comp.domainAuthority}</span>
                </div>
              </div>

              <div className="flex items-center justify-between text-[11px] border-t border-neutral-900/60 pt-2 w-full mt-auto">
                <span className="text-neutral-500">Share of Voice:</span>
                <span className="font-mono text-neutral-300 font-semibold">{comp.visibility}%</span>
              </div>
            </button>
          );
        })}
      </div>

      {/* Selected competitor core audits */}
      {activeCompetitor && (
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
          {/* Keyword Gaps list */}
          <div className="lg:col-span-3 space-y-4">
            <div className="flex items-center justify-between border-b border-neutral-900 pb-2">
              <h2 className="text-sm font-bold text-neutral-200 tracking-tight flex items-center gap-1.5">
                <Layers className="h-4 w-4 text-emerald-400" />
                Keyword Gaps: <span className="text-neutral-400 font-normal">{activeCompetitor.domain}</span>
              </h2>
              <span className="text-[10px] font-mono font-bold text-neutral-500">
                {activeCompetitor.keywordGaps.length} critical gaps detected
              </span>
            </div>

            <div className="bg-[#0A0A0C] border border-neutral-900 rounded-xl overflow-hidden shadow-xl">
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-neutral-900 text-neutral-500 bg-neutral-950/10 font-mono font-bold uppercase">
                      <th className="py-3 px-4">Gap Keyword</th>
                      <th className="py-3 px-4">Comp. Rank</th>
                      <th className="py-3 px-4">Zuga Rank</th>
                      <th className="py-3 px-4">Search Volume</th>
                      <th className="py-3 px-4 w-12 text-center">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-neutral-900">
                    {activeCompetitor.keywordGaps.map((gap, idx) => (
                      <tr key={idx} className="hover:bg-neutral-950/40 transition group">
                        <td className="py-3 px-4 font-bold text-neutral-200 tracking-tight">
                          {gap.keyword}
                        </td>
                        <td className="py-3 px-4 font-mono font-bold text-red-400">
                          #{gap.compRank}
                        </td>
                        <td className="py-3 px-4 font-mono font-semibold text-neutral-400">
                          {gap.zugaRank ? `#${gap.zugaRank}` : "Not Indexed"}
                        </td>
                        <td className="py-3 px-4 font-mono text-neutral-400">
                          {gap.volume.toLocaleString()}
                        </td>
                        <td className="py-3 px-4 text-center">
                          <button
                            onClick={() => alert(`Creating target content briefing for: "${gap.keyword}"`)}
                            className="text-[10px] bg-neutral-900 hover:bg-neutral-850 border border-neutral-800 text-neutral-300 font-semibold rounded py-0.5 px-2 transition flex items-center gap-1 mx-auto"
                          >
                            Intercept
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* Competitor recently published pages (monitoring drift) */}
          <div className="lg:col-span-2 space-y-4">
            <div className="border-b border-neutral-900 pb-2">
              <h2 className="text-sm font-bold text-neutral-200 tracking-tight flex items-center gap-1.5">
                <Clock className="h-4 w-4 text-emerald-400" />
                Recent Content Publishes
              </h2>
            </div>

            <div className="space-y-3">
              {activeCompetitor.recentPages.length === 0 ? (
                <div className="p-4 text-center border border-dashed border-neutral-900 rounded-xl">
                  <p className="text-xs text-neutral-500">No recent publications scraped.</p>
                </div>
              ) : (
                activeCompetitor.recentPages.map((page, idx) => (
                  <div
                    key={idx}
                    className="p-4 border border-neutral-900 bg-[#0A0A0C] rounded-xl space-y-2 relative hover:border-neutral-850 transition"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <h3 className="text-xs font-bold text-neutral-200 leading-tight">
                        {page.title}
                      </h3>
                      <span className="text-[10px] font-mono text-neutral-500 whitespace-nowrap">
                        {page.date}
                      </span>
                    </div>

                    <p className="text-[10px] text-neutral-500 font-mono truncate">
                      {page.url}
                    </p>

                    <div className="flex items-center justify-between text-[11px] pt-1.5 border-t border-neutral-950">
                      <span className="text-neutral-500">Est. Traffic/mo:</span>
                      <span className="font-mono text-neutral-300 font-bold">
                        +{page.trafficEst.toLocaleString()} views
                      </span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
