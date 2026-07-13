"use client";

import React, { useState } from "react";
import { useAppState } from "../context/AppContext";
import {
  Sparkles,
  FileText,
  Download,
  Calendar,
  Check,
  TrendingUp,
  Cpu,
  RefreshCw,
  Clock,
  Printer
} from "lucide-react";

export default function ReportsPage() {
  const { triggerNotification } = useAppState();

  const [reportType, setReportType] = useState<"weekly" | "monthly" | "quarterly">("weekly");
  const [isExporting, setIsExporting] = useState(false);

  // Customize configuration state
  const [includeKeywords, setIncludeKeywords] = useState(true);
  const [includeGaps, setIncludeGaps] = useState(true);
  const [includeTechnical, setIncludeTechnical] = useState(true);
  const [includeBacklinks, setIncludeBacklinks] = useState(true);

  const handleExport = () => {
    if (isExporting) return;
    setIsExporting(true);
    triggerNotification(`Generating comprehensive ${reportType} PDF report...`, "info");

    setTimeout(() => {
      setIsExporting(false);
      triggerNotification(`Report download completed successfully!`, "success");
    }, 2000);
  };

  return (
    <div className="h-full overflow-y-auto p-6 space-y-6">
      {/* Title & Actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-neutral-900 pb-5">
        <div>
          <div className="text-[10px] font-mono text-emerald-400 font-bold uppercase tracking-widest flex items-center gap-1.5 mb-1">
            <Sparkles className="h-3.5 w-3.5" />
            Executive status updates
          </div>
          <h1 className="text-xl md:text-2xl font-extrabold text-neutral-100 tracking-tight">
            Reports Studio
          </h1>
          <p className="text-xs text-neutral-400 max-w-xl mt-0.5">
            Build and export clean, comprehensive SEO audits. Share actionable outcomes directly with marketing leads and editors.
          </p>
        </div>
      </div>

      {/* Main Studio split Workspace */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Left column: Configuration Panel */}
        <div className="lg:col-span-2 space-y-4">
          <div className="border-b border-neutral-900 pb-2">
            <h2 className="text-sm font-bold text-neutral-200 tracking-tight flex items-center gap-1.5">
              <Calendar className="h-4 w-4 text-emerald-400" />
              Report Configuration
            </h2>
          </div>

          <div className="bg-[#0A0A0C] border border-neutral-900 rounded-xl p-5 space-y-5 text-xs">
            {/* Interval switch */}
            <div className="space-y-2">
              <label className="font-mono text-neutral-500 font-bold uppercase tracking-wider block">Auditing Interval</label>
              <div className="grid grid-cols-3 gap-2 p-1 bg-neutral-950 border border-neutral-900 rounded-lg">
                {(["weekly", "monthly", "quarterly"] as const).map((t) => (
                  <button
                    key={t}
                    onClick={() => setReportType(t)}
                    className={`py-1.5 rounded-md text-center font-semibold capitalize transition ${
                      reportType === t
                        ? "bg-[#111115] text-emerald-400 border border-neutral-800"
                        : "text-neutral-400 hover:text-neutral-200"
                    }`}
                  >
                    {t}
                  </button>
                ))}
              </div>
            </div>

            {/* Inclusions Checkbox list */}
            <div className="space-y-3">
              <label className="font-mono text-neutral-500 font-bold uppercase tracking-wider block">Metric Modules Inclusion</label>
              <div className="space-y-2.5">
                <button
                  onClick={() => setIncludeKeywords(!includeKeywords)}
                  className="flex items-center gap-3 w-full text-left"
                >
                  <div className={`h-4 w-4 rounded border flex items-center justify-center transition ${includeKeywords ? "bg-emerald-500/10 border-emerald-500 text-emerald-400" : "border-neutral-700"}`}>
                    {includeKeywords && <Check className="h-3 w-3" />}
                  </div>
                  <span className="text-[11px] font-medium text-neutral-300">Tracked Keywords & Intent (7 keywords)</span>
                </button>

                <button
                  onClick={() => setIncludeGaps(!includeGaps)}
                  className="flex items-center gap-3 w-full text-left"
                >
                  <div className={`h-4 w-4 rounded border flex items-center justify-center transition ${includeGaps ? "bg-emerald-500/10 border-emerald-500 text-emerald-400" : "border-neutral-700"}`}>
                    {includeGaps && <Check className="h-3 w-3" />}
                  </div>
                  <span className="text-[11px] font-medium text-neutral-300">Competitor Keyword Gap Analysis</span>
                </button>

                <button
                  onClick={() => setIncludeTechnical(!includeTechnical)}
                  className="flex items-center gap-3 w-full text-left"
                >
                  <div className={`h-4 w-4 rounded border flex items-center justify-center transition ${includeTechnical ? "bg-emerald-500/10 border-emerald-500 text-emerald-400" : "border-neutral-700"}`}>
                    {includeTechnical && <Check className="h-3 w-3" />}
                  </div>
                  <span className="text-[11px] font-medium text-neutral-300">Technical Diagnostics & Core Web Vitals</span>
                </button>

                <button
                  onClick={() => setIncludeBacklinks(!includeBacklinks)}
                  className="flex items-center gap-3 w-full text-left"
                >
                  <div className={`h-4 w-4 rounded border flex items-center justify-center transition ${includeBacklinks ? "bg-emerald-500/10 border-emerald-500 text-emerald-400" : "border-neutral-700"}`}>
                    {includeBacklinks && <Check className="h-3 w-3" />}
                  </div>
                  <span className="text-[11px] font-medium text-neutral-300">Backlinks Outreach replacement metrics</span>
                </button>
              </div>
            </div>

            {/* Export trigger */}
            <button
              onClick={handleExport}
              disabled={isExporting}
              className="w-full py-2 bg-emerald-500 hover:bg-emerald-400 disabled:bg-neutral-900 disabled:text-neutral-500 text-black font-extrabold rounded-lg flex items-center justify-center gap-2 transition text-xs shadow-md"
            >
              {isExporting ? (
                <>
                  <RefreshCw className="h-4 w-4 animate-spin" /> Compiling PDF...
                </>
              ) : (
                <>
                  <Download className="h-4 w-4" /> Export Audit PDF
                </>
              )}
            </button>
          </div>
        </div>

        {/* Right column: Document layout Preview (Notion / Vercel style) */}
        <div className="lg:col-span-3 space-y-4">
          <div className="border-b border-neutral-900 pb-2 flex items-center justify-between">
            <h2 className="text-sm font-bold text-neutral-200 tracking-tight flex items-center gap-1.5">
              <FileText className="h-4 w-4 text-emerald-400" />
              Document Preview
            </h2>
            <span className="text-[10px] font-mono text-neutral-500">Live preview (8.5" x 11" layout)</span>
          </div>

          <div className="bg-[#0A0A0C] border border-neutral-900 rounded-xl p-8 space-y-6 relative overflow-hidden min-h-[500px]">
            {/* Page Header */}
            <div className="flex items-start justify-between border-b border-neutral-900 pb-5">
              <div>
                <div className="h-7 w-7 rounded bg-emerald-500 flex items-center justify-center text-black font-extrabold text-xs mb-2">
                  Z
                </div>
                <h3 className="text-md font-bold text-neutral-200">
                  Zuga Fitness SEO Audit Report
                </h3>
                <span className="text-[10px] font-mono text-neutral-500 capitalize">{reportType} Overview</span>
              </div>

              <div className="text-right text-[10px] font-mono text-neutral-500 space-y-0.5">
                <div>DATE: {new Date().toLocaleDateString()}</div>
                <div>DOC ID: ZMC-REP-{reportType.toUpperCase()}-02</div>
              </div>
            </div>

            {/* Content Preview modules depending on local state configuration */}
            <div className="space-y-5 text-xs text-neutral-400 leading-relaxed">
              <div className="space-y-1">
                <h4 className="font-bold text-neutral-300 font-mono text-[10px] uppercase tracking-wider">Executive Statement</h4>
                <p>
                  This report documents performance indices regarding corporate yoga pipelines, NRI fitness search difficulty, and canonical crawl diagnostics. The main focus remains prioritizing critical content syllabus accordion optimizations and Broken links replacement outreach.
                </p>
              </div>

              {includeKeywords && (
                <div className="p-4 bg-neutral-950/60 border border-neutral-900 rounded-lg space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-neutral-300">Tracked Keywords Overview</span>
                    <span className="text-[10px] font-mono text-emerald-400 font-bold">7 active terms</span>
                  </div>
                  <p className="text-[11px]">
                    Average difficulty ranks at <span className="font-semibold text-neutral-300">31% KD</span>. Top opportunity focuses on 'online yoga teacher training' variations, which holds a massive opportunity ranking of 94 points.
                  </p>
                </div>
              )}

              {includeGaps && (
                <div className="p-4 bg-neutral-950/60 border border-neutral-900 rounded-lg space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-neutral-300">Competitor Keyword Gap Analysis</span>
                    <span className="text-[10px] font-mono text-amber-500 font-bold">Drift alert: yogaworks</span>
                  </div>
                  <p className="text-[11px]">
                    Critical search overlaps discovered inside 'online yoga certification cost' and 'yoga sequence for desk workers'. Competitor currently ranks #1-2, while Zuga tracks further down. Recommend immediate content interception campaigns.
                  </p>
                </div>
              )}

              {includeTechnical && (
                <div className="p-4 bg-neutral-950/60 border border-neutral-900 rounded-lg space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-neutral-300">Technical Diagnostics & Crawls</span>
                    <span className="text-[10px] font-mono text-emerald-400 font-bold">Health Score: 92%</span>
                  </div>
                  <p className="text-[11px]">
                    Duplicate H1 blocks and canonical page tags successfully tracked. Core Web Vitals (CLS 0.04, FID 12ms) all comply fully with mobile search standards.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
