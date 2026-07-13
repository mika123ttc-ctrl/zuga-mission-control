"use client";

import React, { useState } from "react";
import { useAppState, Recommendation } from "../context/AppContext";
import {
  Sparkles,
  Layers,
  ChevronDown,
  ChevronUp,
  CheckCircle,
  Clock,
  Zap,
  TrendingUp,
  Sliders,
  Play,
  Check,
  Award,
  AlertTriangle,
  HelpCircle,
  FileText
} from "lucide-react";

export default function RecommendationsPage() {
  const {
    recommendations,
    toggleStep,
    completeRecommendation,
    isCrawling,
    startCrawl
  } = useAppState();

  const [activeCategory, setActiveCategory] = useState<string>("ALL");
  const [expandedId, setExpandedId] = useState<string | null>(recommendations[0]?.id || null);

  const pendingRecs = recommendations.filter((r) => r.status === "PENDING");
  const completedRecs = recommendations.filter((r) => r.status === "COMPLETED");

  const filteredRecs = pendingRecs.filter((rec) => {
    if (activeCategory === "ALL") return true;
    return rec.category.toUpperCase() === activeCategory.toUpperCase();
  });

  return (
    <div className="h-full overflow-y-auto p-6 space-y-6">
      {/* Title & Actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-neutral-900 pb-5">
        <div>
          <div className="text-[10px] font-mono text-emerald-400 font-bold uppercase tracking-widest flex items-center gap-1.5 mb-1">
            <Sparkles className="h-3.5 w-3.5 animate-pulse" />
            AI-first growth prioritized cues
          </div>
          <h1 className="text-xl md:text-2xl font-extrabold text-neutral-100 tracking-tight">
            Today's Actionable Recommendations
          </h1>
          <p className="text-xs text-neutral-400 max-w-xl mt-0.5">
            ZMC bypasses vanity graphs. Execute these targeted, high-ROI actions to expand organic footprint and crawl authority.
          </p>
        </div>

        <div>
          {isCrawling ? (
            <div className="px-3 py-1.5 rounded-lg bg-emerald-950/20 border border-emerald-900 text-emerald-400 text-xs font-semibold flex items-center gap-2">
              <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
              Crawling Node Gaps...
            </div>
          ) : (
            <button
              onClick={startCrawl}
              className="px-3.5 py-1.5 rounded-lg bg-neutral-900 hover:bg-neutral-850 border border-neutral-800 text-neutral-200 text-xs font-bold flex items-center gap-1.5 transition"
            >
              <Zap className="h-4 w-4 text-emerald-400" />
              Recalculate Priorities
            </button>
          )}
        </div>
      </div>

      {/* Grid: Unresolved & Completed Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1">
          <span className="text-[10px] text-neutral-500 font-mono uppercase tracking-wider">Unresolved Recommendations</span>
          <div className="text-xl font-bold font-mono text-neutral-100">{pendingRecs.length}</div>
        </div>
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1">
          <span className="text-[10px] text-neutral-500 font-mono uppercase tracking-wider">Completed Growth Tasks</span>
          <div className="text-xl font-bold font-mono text-emerald-400">{completedRecs.length}</div>
        </div>
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1">
          <span className="text-[10px] text-neutral-500 font-mono uppercase tracking-wider">Total ROI Potential Outstanding</span>
          <div className="text-xl font-bold font-mono text-amber-500">
            {pendingRecs.reduce((acc, r) => acc + r.roiScore, 0)} pts
          </div>
        </div>
      </div>

      {/* Category Navigation Filter */}
      <div className="flex items-center gap-2 border-b border-neutral-900 pb-3 overflow-x-auto text-xs">
        {["ALL", "CONTENT", "BACKLINKS", "TECHNICAL", "COMPETITORS"].map((cat) => (
          <button
            key={cat}
            onClick={() => setActiveCategory(cat)}
            className={`px-3.5 py-1 rounded-full border font-medium transition ${
              activeCategory === cat
                ? "bg-emerald-950/30 border-emerald-500/50 text-emerald-400"
                : "bg-transparent border-neutral-800 text-neutral-400 hover:border-neutral-700 hover:text-neutral-200"
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Recommendations Feed List */}
      <div className="space-y-4">
        {filteredRecs.length === 0 ? (
          <div className="text-center py-14 border border-neutral-900 rounded-xl bg-[#0A0A0C]">
            <CheckCircle className="h-10 w-10 text-emerald-500 mx-auto mb-2" />
            <h3 className="text-sm font-bold text-neutral-300">All caught up!</h3>
            <p className="text-xs text-neutral-500 mt-1">No recommendations found in this category segment.</p>
          </div>
        ) : (
          filteredRecs.map((rec) => {
            const isExpanded = expandedId === rec.id;
            const stepsCompleted = rec.steps.filter((s) => s.done).length;
            const progressPercent = Math.round((stepsCompleted / rec.steps.length) * 100);

            return (
              <div
                key={rec.id}
                className={`border rounded-xl overflow-hidden transition-all duration-200 bg-[#0A0A0C] ${
                  isExpanded ? "border-emerald-500/30 ring-1 ring-emerald-500/10 shadow-lg" : "border-neutral-900 hover:border-neutral-850"
                }`}
              >
                {/* Header block click triggers toggle */}
                <div
                  onClick={() => setExpandedId(isExpanded ? null : rec.id)}
                  className="p-4 flex items-start gap-4 cursor-pointer select-none"
                >
                  <div
                    className={`mt-1 h-5 w-5 rounded-full border flex items-center justify-center shrink-0 transition ${
                      progressPercent === 100
                        ? "bg-emerald-500/20 border-emerald-500 text-emerald-400"
                        : "border-neutral-700 hover:border-emerald-500"
                    }`}
                    onClick={(e) => {
                      e.stopPropagation();
                      completeRecommendation(rec.id);
                    }}
                    title="Mark Entire Recommendation Completed"
                  >
                    {progressPercent === 100 ? (
                      <Check className="h-3 w-3" />
                    ) : (
                      <div className="h-2.5 w-2.5 rounded-full bg-transparent group-hover:bg-neutral-800" />
                    )}
                  </div>

                  <div className="flex-1 min-w-0 space-y-1">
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
                      <span className="text-neutral-500 font-mono">• Impact: {rec.roiScore} ROI</span>
                    </div>

                    <h3 className="text-sm font-bold text-neutral-200 tracking-tight group-hover:text-neutral-50 pr-4">
                      {rec.title}
                    </h3>
                    <p className="text-xs text-neutral-400 line-clamp-1">
                      {rec.description}
                    </p>
                  </div>

                  <div className="flex items-center gap-3 shrink-0">
                    <div className="text-right hidden sm:block">
                      <div className="text-[9px] text-neutral-500 font-mono font-bold">PROGRESS</div>
                      <div className="text-xs font-bold font-mono text-neutral-300">
                        {stepsCompleted}/{rec.steps.length} steps
                      </div>
                    </div>
                    {isExpanded ? (
                      <ChevronUp className="h-4 w-4 text-neutral-500" />
                    ) : (
                      <ChevronDown className="h-4 w-4 text-neutral-500" />
                    )}
                  </div>
                </div>

                {/* Expanded Details Panel */}
                {isExpanded && (
                  <div className="border-t border-neutral-900 bg-neutral-950/20 p-5 space-y-5 text-xs">
                    {/* Metics Metadata Cards */}
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                      <div className="p-3 bg-[#0A0A0C] border border-neutral-900 rounded-lg">
                        <span className="block text-[10px] text-neutral-500 font-mono font-bold uppercase tracking-wider mb-1">Expected Impact</span>
                        <span className="text-xs font-bold text-neutral-200 font-mono flex items-center gap-1">
                          <TrendingUp className="h-3.5 w-3.5 text-emerald-400" /> High Index Boost
                        </span>
                      </div>
                      <div className="p-3 bg-[#0A0A0C] border border-neutral-900 rounded-lg">
                        <span className="block text-[10px] text-neutral-500 font-mono font-bold uppercase tracking-wider mb-1">Estimated Difficulty</span>
                        <span className="text-xs font-bold text-neutral-200 font-mono">
                          {rec.difficulty}
                        </span>
                      </div>
                      <div className="p-3 bg-[#0A0A0C] border border-neutral-900 rounded-lg">
                        <span className="block text-[10px] text-neutral-500 font-mono font-bold uppercase tracking-wider mb-1">Confidence Score</span>
                        <span className="text-xs font-bold text-neutral-200 font-mono text-emerald-400">
                          {rec.confidence} Probability
                        </span>
                      </div>
                      <div className="p-3 bg-[#0A0A0C] border border-neutral-900 rounded-lg">
                        <span className="block text-[10px] text-neutral-500 font-mono font-bold uppercase tracking-wider mb-1">Estimated Time</span>
                        <span className="text-xs font-bold text-neutral-200 font-mono">
                          {rec.timeToExecute}
                        </span>
                      </div>
                    </div>

                    {/* Explainer: Why it Matters */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div className="p-4 bg-[#0F0F13] border border-neutral-900 rounded-lg space-y-1.5">
                        <div className="font-bold text-neutral-200 flex items-center gap-1.5 font-mono text-[10px] uppercase tracking-wider">
                          <HelpCircle className="h-3.5 w-3.5 text-blue-400" /> Why This Matters
                        </div>
                        <p className="text-neutral-400 leading-relaxed text-[11px]">
                          {rec.whyItMatters}
                        </p>
                      </div>

                      <div className="p-4 bg-[#0F0F13] border border-neutral-900 rounded-lg space-y-1.5">
                        <div className="font-bold text-neutral-200 flex items-center gap-1.5 font-mono text-[10px] uppercase tracking-wider">
                          <Award className="h-3.5 w-3.5 text-emerald-400" /> Expected SEO Outcome
                        </div>
                        <p className="text-neutral-400 leading-relaxed text-[11px]">
                          {rec.expectedOutcome}
                        </p>
                      </div>
                    </div>

                    {/* Step-by-Step interactive checklist */}
                    <div className="space-y-3">
                      <div className="text-[10px] font-mono font-bold text-neutral-500 uppercase tracking-widest border-b border-neutral-900 pb-1.5">
                        Step-by-Step Implementation Guide
                      </div>
                      <div className="space-y-2">
                        {rec.steps.map((st) => (
                          <div
                            key={st.id}
                            onClick={() => toggleStep(rec.id, st.id)}
                            className="flex items-center gap-3 p-3 bg-[#0A0A0C] border border-neutral-900 rounded-lg cursor-pointer hover:border-neutral-850 select-none group/step transition"
                          >
                            <div
                              className={`h-4 w-4 rounded-md border flex items-center justify-center transition ${
                                st.done
                                  ? "bg-emerald-500/20 border-emerald-500 text-emerald-400"
                                  : "border-neutral-700 group-hover/step:border-emerald-500"
                              }`}
                            >
                              {st.done && <Check className="h-3 w-3" />}
                            </div>
                            <span
                              className={`text-[11px] font-medium transition ${
                                st.done ? "line-through text-neutral-600" : "text-neutral-300 group-hover/step:text-neutral-100"
                              }`}
                            >
                              {st.text}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>

      {/* Completed items recap logs list */}
      {completedRecs.length > 0 && (
        <div className="space-y-3 pt-4 border-t border-neutral-900">
          <div className="text-[10px] font-mono font-bold text-neutral-500 uppercase tracking-widest">
            Completed Growth Actions history
          </div>
          <div className="space-y-2 opacity-50">
            {completedRecs.map((rec) => (
              <div
                key={rec.id}
                className="p-3 bg-neutral-950 border border-neutral-900 rounded-lg flex items-center justify-between text-xs"
              >
                <div className="flex items-center gap-2">
                  <CheckCircle className="h-4 w-4 text-emerald-500" />
                  <span className="font-semibold text-neutral-400 line-through truncate max-w-md">
                    {rec.title}
                  </span>
                </div>
                <div className="font-mono text-[10px] text-emerald-400">
                  +{rec.roiScore} ROI Points Resolved
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
