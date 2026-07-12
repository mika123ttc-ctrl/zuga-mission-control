"use client";

import React, { useState } from "react";
import { useAppState, Keyword } from "../context/AppContext";
import {
  Search,
  Plus,
  TrendingUp,
  Trash2,
  Pin,
  PinOff,
  SlidersHorizontal,
  ChevronDown,
  Sparkles,
  ArrowUpDown,
  Filter,
  Check,
  AlertCircle
} from "lucide-react";

export default function KeywordsPage() {
  const {
    keywords,
    addKeyword,
    togglePinKeyword,
    deleteKeyword
  } = useAppState();

  // Dialog State
  const [addDialogOpen, setAddDialogOpen] = useState(false);
  const [newPhrase, setNewPhrase] = useState("");
  const [newIntent, setNewIntent] = useState<Keyword["intent"]>("Commercial");
  const [newDifficulty, setNewDifficulty] = useState(25);
  const [newVolume, setNewVolume] = useState(1200);

  // Filter/Sort State
  const [searchQuery, setSearchQuery] = useState("");
  const [intentFilter, setIntentFilter] = useState<string>("ALL");
  const [sortBy, setSortBy] = useState<"phrase" | "volume" | "difficulty" | "ranking" | "opportunity">("opportunity");
  const [sortDirection, setSortDirection] = useState<"asc" | "desc">("desc");

  // Multi-selection
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());

  const handleToggleSelectAll = () => {
    if (selectedIds.size === filteredKeywords.length) {
      setSelectedIds(new Set());
    } else {
      setSelectedIds(new Set(filteredKeywords.map((k) => k.id)));
    }
  };

  const handleToggleSelect = (id: string) => {
    setSelectedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else {
        next.add(id);
      }
      return next;
    });
  };

  const handleAddKeywordSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newPhrase.trim()) return;
    addKeyword(newPhrase, newIntent, Number(newDifficulty), Number(newVolume));
    setNewPhrase("");
    setAddDialogOpen(false);
  };

  // Sort & Filter logic
  const filteredKeywords = keywords
    .filter((kw) => {
      const matchesSearch = kw.phrase.toLowerCase().includes(searchQuery.toLowerCase());
      const matchesIntent = intentFilter === "ALL" || kw.intent.toUpperCase() === intentFilter.toUpperCase();
      return matchesSearch && matchesIntent;
    })
    .sort((a, b) => {
      let comparison = 0;
      if (sortBy === "phrase") comparison = a.phrase.localeCompare(b.phrase);
      else if (sortBy === "volume") comparison = a.volume - b.volume;
      else if (sortBy === "difficulty") comparison = a.difficulty - b.difficulty;
      else if (sortBy === "ranking") comparison = a.ranking - b.ranking;
      else if (sortBy === "opportunity") comparison = a.opportunityScore - b.opportunityScore;

      return sortDirection === "desc" ? -comparison : comparison;
    });

  const toggleSort = (field: typeof sortBy) => {
    if (sortBy === field) {
      setSortDirection((prev) => (prev === "asc" ? "desc" : "asc"));
    } else {
      setSortBy(field);
      setSortDirection("desc");
    }
  };

  return (
    <div className="h-full overflow-y-auto p-6 space-y-6">
      {/* Title & Actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-neutral-900 pb-5">
        <div>
          <div className="text-[10px] font-mono text-emerald-400 font-bold uppercase tracking-widest flex items-center gap-1.5 mb-1">
            <Sparkles className="h-3.5 w-3.5" />
            Semantic keyword clusters
          </div>
          <h1 className="text-xl md:text-2xl font-extrabold text-neutral-100 tracking-tight">
            Keyword Intelligence
          </h1>
          <p className="text-xs text-neutral-400 max-w-xl mt-0.5">
            Track search intent, difficulty rankings, and discover high-opportunity organic clusters to expand your footprint.
          </p>
        </div>

        <div>
          <button
            onClick={() => setAddDialogOpen(true)}
            className="px-3.5 py-1.5 rounded-lg bg-emerald-500 hover:bg-emerald-400 text-black text-xs font-bold flex items-center gap-1.5 shadow transition"
          >
            <Plus className="h-4 w-4" />
            Track New Keyword
          </button>
        </div>
      </div>

      {/* Stats Quickbar */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1">
          <span className="text-[10px] text-neutral-500 uppercase font-mono tracking-wider">Tracked Terms</span>
          <div className="text-lg font-bold font-mono text-neutral-100">{keywords.length}</div>
        </div>
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1">
          <span className="text-[10px] text-neutral-500 uppercase font-mono tracking-wider">Top 10 Rankings</span>
          <div className="text-lg font-bold font-mono text-neutral-100">
            {keywords.filter((k) => k.ranking <= 10).length}
          </div>
        </div>
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1">
          <span className="text-[10px] text-neutral-500 uppercase font-mono tracking-wider">High Opportunity</span>
          <div className="text-lg font-bold font-mono text-emerald-400">
            {keywords.filter((k) => k.opportunityScore >= 80).length}
          </div>
        </div>
        <div className="bg-[#0A0A0C] border border-neutral-900 p-4 rounded-xl space-y-1">
          <span className="text-[10px] text-neutral-500 uppercase font-mono tracking-wider">Average KD Difficulty</span>
          <div className="text-lg font-bold font-mono text-neutral-100">
            {Math.round(keywords.reduce((acc, k) => acc + k.difficulty, 0) / keywords.length || 0)}%
          </div>
        </div>
      </div>

      {/* Search & Filter Bar */}
      <div className="flex flex-col sm:flex-row gap-3 items-center justify-between border-b border-neutral-900 pb-3">
        <div className="relative w-full sm:max-w-xs">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-neutral-500" />
          <input
            type="text"
            placeholder="Search query term..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-[#111115] border border-neutral-800 rounded-lg py-1.5 pl-9 pr-4 text-xs text-neutral-300 placeholder-neutral-500 focus:outline-none focus:border-neutral-700"
          />
        </div>

        <div className="flex items-center gap-2 overflow-x-auto w-full sm:w-auto justify-end text-xs">
          <span className="text-neutral-500 hidden md:inline-flex items-center gap-1">
            <Filter className="h-3 w-3" /> Intent:
          </span>
          {["ALL", "COMMERCIAL", "INFORMATIONAL", "TRANSACTIONAL"].map((intent) => (
            <button
              key={intent}
              onClick={() => setIntentFilter(intent)}
              className={`px-3 py-1 rounded-full border transition font-medium ${
                intentFilter === intent
                  ? "bg-emerald-950/40 border-emerald-500/50 text-emerald-400"
                  : "bg-transparent border-neutral-800 text-neutral-400 hover:border-neutral-700 hover:text-neutral-200"
              }`}
            >
              {intent}
            </button>
          ))}
        </div>
      </div>

      {/* Main Table Panel */}
      <div className="bg-[#0A0A0C] border border-neutral-900 rounded-xl overflow-hidden shadow-xl">
        {/* Bulk Action Panel (Active when items are selected) */}
        {selectedIds.size > 0 && (
          <div className="bg-[#111115] px-4 py-2 border-b border-neutral-800 flex items-center justify-between text-xs">
            <div className="text-neutral-300 font-semibold flex items-center gap-2">
              <Check className="h-4 w-4 text-emerald-500" />
              Selected {selectedIds.size} keywords
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={() => {
                  selectedIds.forEach((id) => deleteKeyword(id));
                  setSelectedIds(new Set());
                }}
                className="px-2.5 py-1 text-[11px] bg-red-950/30 text-red-400 border border-red-900/40 rounded hover:bg-red-900/40 transition flex items-center gap-1 font-semibold"
              >
                <Trash2 className="h-3 w-3" /> Bulk Delete
              </button>
            </div>
          </div>
        )}

        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-left text-xs">
            <thead>
              <tr className="border-b border-neutral-900 text-neutral-500 bg-neutral-950/20 font-mono font-bold uppercase tracking-wider">
                <th className="py-3 px-4 w-10">
                  <input
                    type="checkbox"
                    checked={selectedIds.size === filteredKeywords.length && filteredKeywords.length > 0}
                    onChange={handleToggleSelectAll}
                    className="rounded border-neutral-800 text-emerald-500 focus:ring-emerald-500"
                  />
                </th>
                <th className="py-3 px-4 w-10">Pin</th>
                <th onClick={() => toggleSort("phrase")} className="py-3 px-4 cursor-pointer hover:text-neutral-200 transition">
                  <div className="flex items-center gap-1">Keyword Phrase <ArrowUpDown className="h-3 w-3" /></div>
                </th>
                <th className="py-3 px-4">Intent</th>
                <th onClick={() => toggleSort("difficulty")} className="py-3 px-4 cursor-pointer hover:text-neutral-200 transition">
                  <div className="flex items-center gap-1">Difficulty (KD) <ArrowUpDown className="h-3 w-3" /></div>
                </th>
                <th onClick={() => toggleSort("volume")} className="py-3 px-4 cursor-pointer hover:text-neutral-200 transition">
                  <div className="flex items-center gap-1">Search Volume <ArrowUpDown className="h-3 w-3" /></div>
                </th>
                <th onClick={() => toggleSort("ranking")} className="py-3 px-4 cursor-pointer hover:text-neutral-200 transition">
                  <div className="flex items-center gap-1">Zuga Rank <ArrowUpDown className="h-3 w-3" /></div>
                </th>
                <th onClick={() => toggleSort("opportunity")} className="py-3 px-4 cursor-pointer hover:text-neutral-200 transition">
                  <div className="flex items-center gap-1 text-emerald-400">Opportunity Score <ArrowUpDown className="h-3 w-3" /></div>
                </th>
                <th className="py-3 px-4 w-12 text-center">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-900">
              {filteredKeywords.length === 0 ? (
                <tr>
                  <td colSpan={9} className="py-12 text-center text-neutral-500">
                    <AlertCircle className="h-8 w-8 mx-auto mb-2 text-neutral-700" />
                    No tracked keywords match the search or filter query criteria.
                  </td>
                </tr>
              ) : (
                filteredKeywords.map((kw) => {
                  const isChecked = selectedIds.has(kw.id);
                  return (
                    <tr
                      key={kw.id}
                      className={`hover:bg-[#111115]/30 transition group ${
                        isChecked ? "bg-emerald-950/5 hover:bg-emerald-950/10" : ""
                      }`}
                    >
                      <td className="py-3 px-4">
                        <input
                          type="checkbox"
                          checked={isChecked}
                          onChange={() => handleToggleSelect(kw.id)}
                          className="rounded border-neutral-800 text-emerald-500 focus:ring-emerald-500"
                        />
                      </td>
                      <td className="py-3 px-4">
                        <button
                          onClick={() => togglePinKeyword(kw.id)}
                          className={`hover:text-amber-400 transition ${
                            kw.isPinned ? "text-amber-500" : "text-neutral-600 group-hover:text-neutral-500"
                          }`}
                        >
                          {kw.isPinned ? <Pin className="h-3.5 w-3.5 fill-current" /> : <PinOff className="h-3.5 w-3.5" />}
                        </button>
                      </td>
                      <td className="py-3 px-4 font-bold text-neutral-200 group-hover:text-neutral-50 tracking-tight">
                        {kw.phrase}
                      </td>
                      <td className="py-3 px-4">
                        <span
                          className={`text-[10px] font-semibold px-2 py-0.5 rounded font-mono ${
                            kw.intent === "Transactional"
                              ? "bg-red-950/40 text-red-400 border border-red-900/30"
                              : kw.intent === "Commercial"
                                ? "bg-amber-950/40 text-amber-400 border border-amber-900/30"
                                : "bg-blue-950/40 text-blue-400 border border-blue-900/30"
                          }`}
                        >
                          {kw.intent}
                        </span>
                      </td>
                      <td className="py-3 px-4 font-mono font-semibold">
                        <div className="flex items-center gap-2">
                          <span>{kw.difficulty}%</span>
                          <div className="w-12 h-1 bg-neutral-900 rounded-full overflow-hidden hidden md:block">
                            <div
                              className={`h-full rounded-full ${
                                kw.difficulty > 50
                                  ? "bg-red-500"
                                  : kw.difficulty > 25
                                    ? "bg-amber-500"
                                    : "bg-emerald-500"
                              }`}
                              style={{ width: `${kw.difficulty}%` }}
                            />
                          </div>
                        </div>
                      </td>
                      <td className="py-3 px-4 font-mono text-neutral-300">
                        {kw.volume.toLocaleString()}
                      </td>
                      <td className="py-3 px-4 font-mono">
                        <div className="flex items-center gap-1.5 font-bold text-neutral-200">
                          <span>#{kw.ranking}</span>
                          {kw.previousRanking && kw.previousRanking > kw.ranking && (
                            <span className="text-[10px] text-emerald-500 flex items-center font-normal">
                              +{kw.previousRanking - kw.ranking}
                            </span>
                          )}
                        </div>
                      </td>
                      <td className="py-3 px-4 font-mono font-extrabold text-neutral-200">
                        <span className={kw.opportunityScore >= 80 ? "text-emerald-400" : ""}>
                          {kw.opportunityScore} pts
                        </span>
                      </td>
                      <td className="py-3 px-4 text-center">
                        <button
                          onClick={() => deleteKeyword(kw.id)}
                          className="opacity-0 group-hover:opacity-100 text-neutral-500 hover:text-red-400 transition"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Interactive Modal Dialog Setup */}
      {addDialogOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm px-4">
          <div className="w-full max-w-md bg-[#0E0E12] border border-neutral-800 rounded-xl overflow-hidden p-6 text-neutral-200 space-y-4">
            <div className="border-b border-neutral-900 pb-3">
              <h3 className="text-sm font-bold text-neutral-100 flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-emerald-400" />
                Track SEO keyword group
              </h3>
              <p className="text-neutral-400 text-xs mt-0.5">
                Input phrase targets to parse search difficulty and density indices.
              </p>
            </div>

            <form onSubmit={handleAddKeywordSubmit} className="space-y-4 text-xs">
              <div className="space-y-1.5">
                <label className="font-mono text-neutral-500 font-bold uppercase tracking-wider block">Keyword Phrase</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. NRI weekend online yoga training"
                  value={newPhrase}
                  onChange={(e) => setNewPhrase(e.target.value)}
                  className="w-full bg-[#111115] border border-neutral-800 rounded-lg p-2.5 text-neutral-200 focus:outline-none focus:border-neutral-700"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-1.5">
                  <label className="font-mono text-neutral-500 font-bold uppercase tracking-wider block">Intent Type</label>
                  <select
                    value={newIntent}
                    onChange={(e) => setNewIntent(e.target.value as any)}
                    className="w-full bg-[#111115] border border-neutral-800 rounded-lg p-2 text-neutral-300 focus:outline-none focus:border-neutral-700"
                  >
                    <option value="Commercial">Commercial</option>
                    <option value="Informational">Informational</option>
                    <option value="Transactional">Transactional</option>
                    <option value="Navigational">Navigational</option>
                  </select>
                </div>

                <div className="space-y-1.5">
                  <label className="font-mono text-neutral-500 font-bold uppercase tracking-wider block">Search Volume</label>
                  <input
                    type="number"
                    min={10}
                    value={newVolume}
                    onChange={(e) => setNewVolume(Number(e.target.value))}
                    className="w-full bg-[#111115] border border-neutral-800 rounded-lg p-2 text-neutral-200 focus:outline-none focus:border-neutral-700"
                  />
                </div>
              </div>

              <div className="space-y-1.5">
                <div className="flex justify-between">
                  <label className="font-mono text-neutral-500 font-bold uppercase tracking-wider block">Est. Difficulty Index ({newDifficulty}%)</label>
                </div>
                <input
                  type="range"
                  min={0}
                  max={100}
                  value={newDifficulty}
                  onChange={(e) => setNewDifficulty(Number(e.target.value))}
                  className="w-full accent-emerald-500"
                />
              </div>

              <div className="flex justify-end gap-2 pt-4 border-t border-neutral-900">
                <button
                  type="button"
                  onClick={() => setAddDialogOpen(false)}
                  className="px-3.5 py-1.5 text-neutral-400 hover:text-neutral-200 hover:bg-[#111115] rounded-lg transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 bg-emerald-500 hover:bg-emerald-400 text-black font-bold rounded-lg transition"
                >
                  Track Keyword
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
