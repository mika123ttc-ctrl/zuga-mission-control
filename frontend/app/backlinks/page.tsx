"use client";

import React, { useState } from "react";
import { useAppState, BacklinkOpportunity } from "../context/AppContext";
import {
  Sparkles,
  Link2,
  Trash2,
  CheckCircle,
  Clock,
  Zap,
  TrendingUp,
  Sliders,
  Play,
  Mail,
  Copy,
  Check,
  AlertTriangle,
  HelpCircle,
  CornerDownRight,
  Send,
  FileText
} from "lucide-react";

export default function BacklinksPage() {
  const {
    backlinkOpportunities,
    updateBacklinkStatus,
    triggerNotification
  } = useAppState();

  const [selectedOpportunityId, setSelectedOpportunityId] = useState<string>(
    backlinkOpportunities[0]?.id || ""
  );

  const activeOpp = backlinkOpportunities.find((b) => b.id === selectedOpportunityId) || backlinkOpportunities[0];

  const [editorTemplate, setEditorTemplate] = useState(activeOpp?.outreachTemplate || "");

  const handleCopyTemplate = () => {
    navigator.clipboard.writeText(editorTemplate);
    triggerNotification("Copied outreach email template to clipboard!", "success");
  };

  const handleSelectOpp = (opp: BacklinkOpportunity) => {
    setSelectedOpportunityId(opp.id);
    setEditorTemplate(opp.outreachTemplate);
  };

  const handleStatusChange = (status: BacklinkOpportunity["status"]) => {
    if (activeOpp) {
      updateBacklinkStatus(activeOpp.id, status);
    }
  };

  return (
    <div className="h-full overflow-y-auto p-6 space-y-6">
      {/* Title & Actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-neutral-900 pb-5">
        <div>
          <div className="text-[10px] font-mono text-emerald-400 font-bold uppercase tracking-widest flex items-center gap-1.5 mb-1">
            <Sparkles className="h-3.5 w-3.5" />
            Authority Link building engine
          </div>
          <h1 className="text-xl md:text-2xl font-extrabold text-neutral-100 tracking-tight">
            Backlink Engine
          </h1>
          <p className="text-xs text-neutral-400 max-w-xl mt-0.5">
            Audit broken link replacements, secure high-DR guest posts, and track toxicity ratios to protect domain search integrity.
          </p>
        </div>
      </div>

      {/* KPI Stats cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1">
          <span className="text-[10px] text-neutral-500 font-mono uppercase tracking-wider">Referring Domains</span>
          <div className="text-lg font-bold font-mono text-neutral-100">284</div>
        </div>
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1">
          <span className="text-[10px] text-neutral-500 font-mono uppercase tracking-wider">Toxicity Index</span>
          <div className="text-lg font-bold font-mono text-emerald-500">1.8% (Excellent)</div>
        </div>
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1">
          <span className="text-[10px] text-neutral-500 font-mono uppercase tracking-wider">Broken Backlinks</span>
          <div className="text-lg font-bold font-mono text-neutral-100">2 detected</div>
        </div>
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1">
          <span className="text-[10px] text-neutral-500 font-mono uppercase tracking-wider">Target Link Opportunities</span>
          <div className="text-lg font-bold font-mono text-emerald-400">
            {backlinkOpportunities.filter((o) => o.status === "NEW").length} available
          </div>
        </div>
      </div>

      {/* Main Grid: Opportunities List + Pitch Editor Workspace */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Left column: Link opportunities list */}
        <div className="lg:col-span-2 space-y-4">
          <div className="border-b border-neutral-900 pb-2">
            <h2 className="text-sm font-bold text-neutral-200 tracking-tight flex items-center gap-1.5">
              <Link2 className="h-4 w-4 text-emerald-400" />
              Acquisition Targets
            </h2>
          </div>

          <div className="space-y-3">
            {backlinkOpportunities.map((opp) => {
              const isSelected = opp.id === selectedOpportunityId;
              return (
                <div
                  key={opp.id}
                  onClick={() => handleSelectOpp(opp)}
                  className={`p-4 border rounded-xl cursor-pointer text-xs space-y-2 select-none hover:border-neutral-800 transition ${
                    isSelected
                      ? "bg-[#0E0E12] border-emerald-500/40"
                      : "bg-[#0A0A0C] border-neutral-900"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-extrabold text-neutral-200 truncate pr-2">
                      {opp.sourceDomain}
                    </span>
                    <span className="font-mono text-[9px] text-neutral-500 bg-neutral-900 px-1.5 py-0.5 rounded border border-neutral-800">
                      DR {opp.domainRating}
                    </span>
                  </div>

                  <div className="flex items-center justify-between text-neutral-400">
                    <span>Target: <span className="font-mono text-neutral-300">{opp.targetPage}</span></span>
                  </div>

                  <div className="flex items-center justify-between border-t border-neutral-900 pt-2 text-[10px]">
                    <span
                      className={`font-semibold px-2 py-0.5 rounded font-mono ${
                        opp.opportunityType === "Broken Link"
                          ? "bg-red-950/40 text-red-400 border border-red-900/30"
                          : "bg-blue-950/40 text-blue-400 border border-blue-900/30"
                      }`}
                    >
                      {opp.opportunityType}
                    </span>

                    <span
                      className={`font-mono font-bold ${
                        opp.status === "NEW"
                          ? "text-amber-500"
                          : opp.status === "OUTREACHED"
                            ? "text-blue-400"
                            : "text-emerald-500"
                      }`}
                    >
                      {opp.status}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right column: Pitch Generator Workspace */}
        {activeOpp && (
          <div className="lg:col-span-3 space-y-4">
            <div className="flex items-center justify-between border-b border-neutral-900 pb-2">
              <h2 className="text-sm font-bold text-neutral-200 tracking-tight flex items-center gap-1.5">
                <Mail className="h-4 w-4 text-emerald-400" />
                Dynamic Outreach Studio
              </h2>

              <div className="flex items-center gap-2">
                <button
                  onClick={() => handleStatusChange("OUTREACHED")}
                  className="px-2.5 py-1 text-[11px] bg-blue-950/40 hover:bg-blue-900/40 text-blue-400 border border-blue-900/40 rounded transition font-semibold"
                >
                  Mark Outreached
                </button>
                <button
                  onClick={() => handleStatusChange("ACQUIRED")}
                  className="px-2.5 py-1 text-[11px] bg-emerald-950/40 hover:bg-emerald-900/40 text-emerald-400 border border-emerald-900/40 rounded transition font-semibold"
                >
                  Mark Link Acquired
                </button>
              </div>
            </div>

            <div className="bg-[#0A0A0C] border border-neutral-900 rounded-xl overflow-hidden flex flex-col h-[400px]">
              {/* Toolbar */}
              <div className="flex items-center justify-between px-4 py-2.5 border-b border-neutral-900 bg-neutral-950/40 text-xs">
                <div className="text-neutral-400">
                  Compose replacement pitch for <span className="font-bold text-neutral-200">{activeOpp.sourceDomain}</span>
                </div>

                <button
                  onClick={handleCopyTemplate}
                  className="px-2 py-1 text-[10px] bg-[#111115] hover:bg-neutral-900 border border-neutral-800 text-neutral-300 rounded flex items-center gap-1 transition font-bold"
                >
                  <Copy className="h-3.5 w-3.5" /> Copy Pitch
                </button>
              </div>

              {/* Editor Workspace */}
              <textarea
                value={editorTemplate}
                onChange={(e) => setEditorTemplate(e.target.value)}
                className="flex-1 w-full bg-[#0A0A0C] p-4 text-xs font-mono text-neutral-300 placeholder-neutral-500 focus:outline-none resize-none leading-relaxed"
                placeholder="Pitch editor workspace..."
              />

              {/* Action helper footer */}
              <div className="px-4 py-3 border-t border-neutral-900 bg-neutral-950/50 flex items-center justify-between text-[11px] text-neutral-500">
                <div className="flex items-center gap-1">
                  <span>Replace dead competitor with anchor:</span>
                  <span className="font-bold text-neutral-200 font-mono">"{activeOpp.anchorText}"</span>
                </div>
                <div className="font-mono text-neutral-400 font-bold">
                  Target Rating: DR {activeOpp.domainRating}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
