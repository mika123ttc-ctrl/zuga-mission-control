"use client";

import React, { useState } from "react";
import { useAppState } from "../context/AppContext";
import {
  Sparkles,
  Edit3,
  Award,
  BookOpen,
  CheckCircle,
  AlertCircle,
  Layers,
  ArrowUpRight,
  TrendingUp,
  FileText,
  Bookmark,
  Share2,
  Copy
} from "lucide-react";

export default function ContentEditorPage() {
  const {
    currentDraft,
    updateDraft,
    seoScore,
    readabilityScore,
    seoChecks,
    triggerNotification
  } = useAppState();

  const [insertedSnippet, setInsertedSnippet] = useState(false);

  const handleInsertSnippet = () => {
    if (insertedSnippet) return;
    const syllabusSnippet = `\n\n### Certified Course Syllabus & Curriculum Details:
- 200-Hour syllabus breakdown covering standard vinyasa flows
- Register credentials and teacher certifications list
- Practical teaching labs for remote alignment mentoring`;

    updateDraft(currentDraft + syllabusSnippet);
    setInsertedSnippet(true);
    triggerNotification("Inserted syllabus details & internal credentials link framework!", "success");
  };

  return (
    <div className="h-full overflow-y-auto p-6 space-y-6">
      {/* Title & Actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-neutral-900 pb-5">
        <div>
          <div className="text-[10px] font-mono text-emerald-400 font-bold uppercase tracking-widest flex items-center gap-1.5 mb-1">
            <Sparkles className="h-3.5 w-3.5" />
            Interactive semantic editor
          </div>
          <h1 className="text-xl md:text-2xl font-extrabold text-neutral-100 tracking-tight">
            SEO Content Editor
          </h1>
          <p className="text-xs text-neutral-400 max-w-xl mt-0.5">
            Optimize editorial drafts live. Ensure syllabus details, EEAT instructor credentials, and keyword densities match top organic competitors.
          </p>
        </div>
      </div>

      {/* Main split: Editor Workspace + Live Diagnostic Panel */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Left column: Rich Text/Markdown Editor Area */}
        <div className="lg:col-span-3 space-y-4">
          <div className="border-b border-neutral-900 pb-2 flex items-center justify-between">
            <h2 className="text-sm font-bold text-neutral-200 tracking-tight flex items-center gap-1.5">
              <Edit3 className="h-4 w-4 text-emerald-400" />
              Syllabus Landing Page Draft
            </h2>

            {!insertedSnippet && (
              <button
                onClick={handleInsertSnippet}
                className="px-2 py-1 text-[10px] bg-emerald-950/40 hover:bg-emerald-900/40 text-emerald-400 border border-emerald-900/40 rounded transition font-bold"
              >
                + Insert Syllabus Hub Snippet
              </button>
            )}
          </div>

          <div className="bg-[#0A0A0C] border border-neutral-900 rounded-xl overflow-hidden flex flex-col h-[460px] shadow-xl">
            {/* Editor Toolbar */}
            <div className="flex items-center gap-4 px-4 py-2 border-b border-neutral-900 bg-neutral-950/40 text-[10px] font-mono text-neutral-500">
              <span>H1</span>
              <span>H2</span>
              <span>B</span>
              <span>I</span>
              <span>Link</span>
              <span className="ml-auto">
                {currentDraft.split(/\s+/).filter(Boolean).length} words
              </span>
              <span>•</span>
              <span>
                {currentDraft.length} characters
              </span>
            </div>

            <textarea
              value={currentDraft}
              onChange={(e) => updateDraft(e.target.value)}
              className="flex-1 w-full bg-[#0A0A0C] p-6 text-xs font-mono text-neutral-300 placeholder-neutral-500 focus:outline-none resize-none leading-relaxed"
              placeholder="Start drafting or copy/paste your markdown article..."
            />
          </div>
        </div>

        {/* Right column: Live SEO Gaps Grading Panel */}
        <div className="lg:col-span-2 space-y-4">
          <div className="border-b border-neutral-900 pb-2">
            <h2 className="text-sm font-bold text-neutral-200 tracking-tight flex items-center gap-1.5">
              <Award className="h-4 w-4 text-emerald-400" />
              Live Gaps Analysis
            </h2>
          </div>

          <div className="space-y-4">
            {/* Score cards dial */}
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 bg-[#0A0A0C] border border-neutral-900 rounded-xl space-y-1.5">
                <span className="block text-[10px] text-neutral-500 font-mono font-bold uppercase tracking-wider">SEO Score</span>
                <div className="flex items-baseline gap-2">
                  <span className={`text-2xl font-extrabold font-mono ${seoScore >= 80 ? "text-emerald-400" : "text-amber-500"}`}>
                    {seoScore}/100
                  </span>
                  <span className="text-[10px] text-neutral-500">Target: 85+</span>
                </div>
              </div>

              <div className="p-4 bg-[#0A0A0C] border border-neutral-900 rounded-xl space-y-1.5">
                <span className="block text-[10px] text-neutral-500 font-mono font-bold uppercase tracking-wider">Readability</span>
                <div className="flex items-baseline gap-2">
                  <span className="text-2xl font-extrabold font-mono text-neutral-200">
                    Grade {readabilityScore}
                  </span>
                  <span className="text-[10px] text-emerald-400">Clear</span>
                </div>
              </div>
            </div>

            {/* Checklist items */}
            <div className="bg-[#0A0A0C] border border-neutral-900 rounded-xl p-4 space-y-3 shadow-xl">
              <div className="text-[10px] font-mono font-bold text-neutral-500 uppercase tracking-widest border-b border-neutral-900 pb-1.5">
                Content Checklist & Semantic Tasks
              </div>

              <div className="space-y-2.5 max-h-[280px] overflow-y-auto pr-1">
                {seoChecks.map((chk) => (
                  <div key={chk.id} className="flex items-start gap-2.5 text-xs">
                    {chk.passed ? (
                      <CheckCircle className="h-4 w-4 text-emerald-500 shrink-0 mt-0.5" />
                    ) : (
                      <AlertCircle className="h-4 w-4 text-neutral-600 shrink-0 mt-0.5" />
                    )}
                    <div className="space-y-0.5">
                      <p className={`font-semibold tracking-tight ${chk.passed ? "text-neutral-400" : "text-neutral-200"}`}>
                        {chk.text}
                      </p>
                      {!chk.passed && (
                        <p className="text-[10px] text-neutral-500 leading-relaxed">
                          Tip: {chk.tip}
                        </p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
