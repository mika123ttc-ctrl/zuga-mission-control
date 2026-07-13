"use client";

import React, { useState } from "react";
import { useAppState } from "../context/AppContext";
import {
  Sparkles,
  Sliders,
  CheckCircle,
  AlertTriangle,
  RefreshCw,
  Cpu,
  Monitor,
  Activity,
  Play,
  Zap,
  Clock,
  Gauge,
  CornerDownRight,
  ShieldCheck
} from "lucide-react";

export default function TechnicalSeoPage() {
  const {
    technicalIssues,
    resolveTechnicalIssue,
    performanceMetrics,
    isCrawling,
    startCrawl
  } = useAppState();

  const openIssues = technicalIssues.filter((t) => t.status === "OPEN");
  const resolvedIssues = technicalIssues.filter((t) => t.status === "RESOLVED");

  return (
    <div className="h-full overflow-y-auto p-6 space-y-6">
      {/* Title & Actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-neutral-900 pb-5">
        <div>
          <div className="text-[10px] font-mono text-emerald-400 font-bold uppercase tracking-widest flex items-center gap-1.5 mb-1">
            <Sparkles className="h-3.5 w-3.5" />
            Engineering crawl diagnostics
          </div>
          <h1 className="text-xl md:text-2xl font-extrabold text-neutral-100 tracking-tight">
            Technical SEO Monitor
          </h1>
          <p className="text-xs text-neutral-400 max-w-xl mt-0.5">
            Real-time web vitals monitoring, canonical duplication checks, indexing schema status, and automated XML sitemap verification.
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
              className="px-3.5 py-1.5 rounded-lg bg-[#111115] hover:bg-neutral-900 border border-neutral-800 text-neutral-200 text-xs font-semibold flex items-center gap-1.5 transition"
            >
              <RefreshCw className="h-3.5 w-3.5 text-neutral-500" />
              Run Technical Audit
            </button>
          )}
        </div>
      </div>

      {/* Core Web Vitals diagnostics (Engineering monitoring style) */}
      <div className="space-y-3">
        <div className="text-[10px] font-mono font-bold text-neutral-500 uppercase tracking-widest border-b border-neutral-900 pb-1.5 flex items-center justify-between">
          <span>Real-time Core Web Vitals Status</span>
          <span className="text-emerald-500 font-mono text-[9px] bg-emerald-950/40 px-1 rounded border border-emerald-900/40 font-bold flex items-center gap-1">
            <ShieldCheck className="h-3 w-3" /> PASSING ALL METRICS
          </span>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-[10px] text-neutral-500 font-mono font-bold uppercase tracking-wider">LCP (Load Speed)</span>
              <span className="h-2 w-2 rounded-full bg-emerald-500" />
            </div>
            <div className="text-xl font-bold font-mono text-neutral-100">{performanceMetrics.lcp}s</div>
            <p className="text-[10px] text-neutral-500">Target: &lt; 2.5s (Excellent)</p>
          </div>

          <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-[10px] text-neutral-500 font-mono font-bold uppercase tracking-wider">FID (Latency)</span>
              <span className="h-2 w-2 rounded-full bg-emerald-500" />
            </div>
            <div className="text-xl font-bold font-mono text-neutral-100">{performanceMetrics.fid}ms</div>
            <p className="text-[10px] text-neutral-500">Target: &lt; 100ms (Excellent)</p>
          </div>

          <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-[10px] text-neutral-500 font-mono font-bold uppercase tracking-wider">CLS (Layout Shift)</span>
              <span className="h-2 w-2 rounded-full bg-emerald-500" />
            </div>
            <div className="text-xl font-bold font-mono text-neutral-100">{performanceMetrics.cls}</div>
            <p className="text-[10px] text-neutral-500">Target: &lt; 0.10 (Excellent)</p>
          </div>

          <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-[10px] text-neutral-500 font-mono font-bold uppercase tracking-wider">Speed Index</span>
              <span className="h-2 w-2 rounded-full bg-emerald-500" />
            </div>
            <div className="text-xl font-bold font-mono text-neutral-100">{performanceMetrics.speedIndex}s</div>
            <p className="text-[10px] text-neutral-500">Target: &lt; 3.0s (Excellent)</p>
          </div>
        </div>
      </div>

      {/* Grid: Open Diagnostics Checklist + Index Status */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Left: Open Crawl Issues checklists */}
        <div className="lg:col-span-3 space-y-4">
          <div className="border-b border-neutral-900 pb-2">
            <h2 className="text-sm font-bold text-neutral-200 tracking-tight flex items-center gap-1.5">
              <Activity className="h-4 w-4 text-emerald-400" />
              Outstanding Diagnostic Alerts ({openIssues.length})
            </h2>
          </div>

          <div className="space-y-3">
            {openIssues.length === 0 ? (
              <div className="p-10 border border-dashed border-neutral-900 text-center rounded-xl bg-[#0A0A0C]">
                <CheckCircle className="h-8 w-8 text-emerald-500 mx-auto mb-2" />
                <p className="text-xs text-neutral-400">Zero open technical issues tracked! Your code structure is solid.</p>
              </div>
            ) : (
              openIssues.map((ti) => (
                <div
                  key={ti.id}
                  className="p-4 border border-neutral-900 bg-[#0A0A0C] rounded-xl flex items-start justify-between gap-4 hover:border-neutral-850 transition"
                >
                  <div className="space-y-1.5 min-w-0">
                    <div className="flex items-center gap-2">
                      <span
                        className={`text-[9px] font-mono font-bold px-1.5 py-0.5 rounded ${
                          ti.severity === "CRITICAL"
                            ? "bg-red-950/40 text-red-400 border border-red-900/30"
                            : ti.severity === "WARNING"
                              ? "bg-amber-950/40 text-amber-400 border border-amber-900/30"
                              : "bg-blue-950/40 text-blue-400 border border-blue-900/30"
                        }`}
                      >
                        {ti.severity}
                      </span>
                      <span className="text-[10px] text-neutral-500 font-mono">{ti.type}</span>
                    </div>

                    <h3 className="text-xs font-bold text-neutral-200 truncate pr-4">
                      {ti.title}
                    </h3>
                    <p className="text-[11px] text-neutral-400 leading-relaxed">
                      {ti.description}
                    </p>

                    <div className="text-[10px] text-neutral-500 font-mono truncate">
                      Affected URL: <span className="text-neutral-300 font-semibold">{ti.affectedUrl}</span>
                    </div>
                  </div>

                  <button
                    onClick={() => resolveTechnicalIssue(ti.id)}
                    className="px-2.5 py-1 text-[10px] bg-[#111115] hover:bg-neutral-900 border border-neutral-800 text-neutral-300 rounded font-semibold transition shrink-0"
                  >
                    Resolve
                  </button>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Right: Crawler & Schema metadata checklist status */}
        <div className="lg:col-span-2 space-y-4">
          <div className="border-b border-neutral-900 pb-2">
            <h2 className="text-sm font-bold text-neutral-200 tracking-tight flex items-center gap-1.5">
              <Cpu className="h-4 w-4 text-emerald-400" />
              Sitemap & Indexing Diagnostics
            </h2>
          </div>

          <div className="bg-[#0A0A0C] border border-neutral-900 rounded-xl p-5 space-y-4 text-xs shadow-xl">
            {/* Sitemap index checklist */}
            <div className="space-y-2.5">
              <div className="flex items-center justify-between border-b border-neutral-900 pb-2 text-[10px] font-mono text-neutral-500 uppercase tracking-widest font-bold">
                <span>Infrastructure Parameter</span>
                <span>Audit</span>
              </div>

              <div className="flex items-center justify-between text-[11px]">
                <span className="text-neutral-400">Robots.txt Location</span>
                <span className="font-mono text-emerald-400 font-bold">https://zuga.fitness/robots.txt (Valid)</span>
              </div>

              <div className="flex items-center justify-between text-[11px]">
                <span className="text-neutral-400">Sitemap.xml Sync</span>
                <span className="font-mono text-emerald-400 font-bold">Autogenerated (Valid)</span>
              </div>

              <div className="flex items-center justify-between text-[11px]">
                <span className="text-neutral-400">JSON-LD Schema Markup</span>
                <span className="font-mono text-emerald-400 font-bold">Verified on Course Syllabus</span>
              </div>

              <div className="flex items-center justify-between text-[11px]">
                <span className="text-neutral-400">SSL Certificate Status</span>
                <span className="font-mono text-emerald-400 font-bold">Valid & TLS 1.3 Certified</span>
              </div>
            </div>

            {/* Resolved issues log recap */}
            {resolvedIssues.length > 0 && (
              <div className="space-y-2 pt-4 border-t border-neutral-900">
                <div className="text-[10px] font-mono font-bold text-neutral-500 uppercase tracking-widest">
                  Resolved issues history
                </div>
                <div className="space-y-1.5 opacity-50">
                  {resolvedIssues.map((ti) => (
                    <div key={ti.id} className="flex items-center gap-2 text-[10px] text-neutral-400">
                      <CheckCircle className="h-3.5 w-3.5 text-emerald-500 shrink-0" />
                      <span className="truncate line-through font-semibold">{ti.title}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
