"use client";

import React, { createContext, useContext, useState, useEffect } from "react";

// Types
export interface Keyword {
  id: string;
  phrase: string;
  intent: "Commercial" | "Informational" | "Transactional" | "Navigational";
  difficulty: number; // 0 - 100
  volume: number;
  ranking: number; // Current rank
  previousRanking: number;
  opportunityScore: number; // 0 - 100
  isPinned: boolean;
}

export interface Recommendation {
  id: string;
  title: string;
  description: string;
  priority: "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";
  category: "Content" | "Backlinks" | "Technical" | "Competitors" | "Keywords";
  roiScore: number;
  difficulty: "Easy" | "Medium" | "Hard";
  confidence: "High" | "Medium" | "Low";
  timeToExecute: string;
  whyItMatters: string;
  expectedOutcome: string;
  steps: { id: string; text: string; done: boolean }[];
  status: "PENDING" | "COMPLETED";
}

export interface Competitor {
  id: string;
  domain: string;
  domainAuthority: number;
  overlappingKeywords: number;
  visibility: number; // % share
  driftStatus: "GAINING" | "LOSING" | "STABLE";
  recentPages: { title: string; url: string; date: string; trafficEst: number }[];
  keywordGaps: { keyword: string; compRank: number; zugaRank: number | null; volume: number }[];
}

export interface BacklinkOpportunity {
  id: string;
  sourceDomain: string;
  domainRating: number;
  targetPage: string;
  anchorText: string;
  opportunityType: "Broken Link" | "Guest Post" | "Resource Page" | "Unlinked Mention";
  status: "NEW" | "OUTREACHED" | "ACQUIRED" | "IGNORED";
  outreachTemplate: string;
}

export interface TechnicalIssue {
  id: string;
  title: string;
  description: string;
  type: "Crawl" | "Canonical" | "Duplication" | "Sitemap" | "Index";
  severity: "CRITICAL" | "WARNING" | "NOTICE";
  status: "OPEN" | "RESOLVED";
  affectedUrl: string;
}

export interface AppState {
  keywords: Keyword[];
  recommendations: Recommendation[];
  competitors: Competitor[];
  backlinkOpportunities: BacklinkOpportunity[];
  technicalIssues: TechnicalIssue[];
  isCrawling: boolean;
  crawlProgress: number;
  commandPaletteOpen: boolean;
  activeSearchQuery: string;
  currentDraft: string;
  seoScore: number;
  readabilityScore: number;
  seoChecks: { id: string; text: string; passed: boolean; tip: string; impact: "High" | "Medium" | "Low" }[];
  performanceMetrics: {
    lcp: number; // Largest Contentful Paint
    fid: number; // First Input Delay
    cls: number; // Cumulative Layout Shift
    speedIndex: number;
  };
}

interface AppContextType extends AppState {
  setCommandPaletteOpen: (open: boolean) => void;
  setActiveSearchQuery: (query: string) => void;
  addKeyword: (phrase: string, intent: Keyword["intent"], difficulty: number, volume: number) => void;
  togglePinKeyword: (id: string) => void;
  deleteKeyword: (id: string) => void;
  toggleStep: (recId: string, stepId: string) => void;
  completeRecommendation: (recId: string) => void;
  addRecommendation: (rec: Omit<Recommendation, "id" | "status">) => void;
  startCrawl: () => void;
  updateDraft: (text: string) => void;
  updateBacklinkStatus: (id: string, status: BacklinkOpportunity["status"]) => void;
  resolveTechnicalIssue: (id: string) => void;
  triggerNotification: (message: string, type?: "success" | "info" | "warning") => void;
  toast: { message: string; type: "success" | "info" | "warning" } | null;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

// Initial Dummy Data
const INITIAL_KEYWORDS: Keyword[] = [
  { id: "kw-1", phrase: "online yoga teacher training", intent: "Transactional", difficulty: 48, volume: 4200, ranking: 8, previousRanking: 12, opportunityScore: 94, isPinned: true },
  { id: "kw-2", phrase: "yoga certification requirements", intent: "Informational", difficulty: 32, volume: 2900, ranking: 14, previousRanking: 15, opportunityScore: 89, isPinned: true },
  { id: "kw-3", phrase: "NRI online yoga classes", intent: "Commercial", difficulty: 12, volume: 850, ranking: 42, previousRanking: 78, opportunityScore: 85, isPinned: false },
  { id: "kw-4", phrase: "corporate yoga program pricing", intent: "Commercial", difficulty: 25, volume: 1300, ranking: 3, previousRanking: 2, opportunityScore: 80, isPinned: false },
  { id: "kw-5", phrase: "mindfulness meditation at home", intent: "Informational", difficulty: 55, volume: 8100, ranking: 22, previousRanking: 18, opportunityScore: 71, isPinned: false },
  { id: "kw-6", phrase: "prenatal yoga instructor certification", intent: "Transactional", difficulty: 28, volume: 1100, ranking: 11, previousRanking: 11, opportunityScore: 78, isPinned: false },
  { id: "kw-7", phrase: "yoga for desk workers ergonomics", intent: "Informational", difficulty: 15, volume: 600, ranking: 104, previousRanking: null as any, opportunityScore: 83, isPinned: false },
];

const INITIAL_RECOMMENDATIONS: Recommendation[] = [
  {
    id: "rec-1",
    title: "Optimize Online Yoga Teacher Program landing page for certification requirements",
    description: "Our core page ranks #8 but is missing semantic hubs around certification criteria, duration, and curriculum faq modules.",
    priority: "CRITICAL",
    category: "Content",
    roiScore: 94,
    difficulty: "Medium",
    confidence: "High",
    timeToExecute: "25 min",
    whyItMatters: "The top 3 competitors ranking for 'online yoga teacher training' all contain dedicated FAQ blocks addressing certified syllabus details, which accounts for 65% of search intent variations.",
    expectedOutcome: "Expected boost of +5 ranking spots, potentially unlocking an estimated 850 additional organic visitors per month.",
    steps: [
      { id: "step-1", text: "Integrate a modern accordion section showcasing the 200-Hour syllabus breakdown.", done: false },
      { id: "step-2", text: "Add structured Schema.json FAQ markup for the syllabus questions.", done: false },
      { id: "step-3", text: "Include internal links from high-authority blog posts about yoga teaching paths.", done: false }
    ],
    status: "PENDING"
  },
  {
    id: "rec-2",
    title: "Acquire backlink from domain 'yogajournal-authority.com' (DR 78)",
    description: "Secure a link via broken links. They have a broken link in their 'Top Corporate Wellness Solutions 2024' article pointing to a dead competitor page.",
    priority: "HIGH",
    category: "Backlinks",
    roiScore: 89,
    difficulty: "Easy",
    confidence: "Medium",
    timeToExecute: "15 min",
    whyItMatters: "High Domain Rating context links boost authority signals directly to Zuga's corporate wellness program page, raising authority rankings globally.",
    expectedOutcome: "Immediate rise in ranking for 'corporate yoga programs' and 20+ direct referral leads.",
    steps: [
      { id: "step-1", text: "Review the target broken link paragraph inside 'yogajournal-authority.com'.", done: false },
      { id: "step-2", text: "Use the built-in Outreach template to compose an replacement pitch.", done: false },
      { id: "step-3", text: "Send the broken link pitch to the editor email list.", done: false }
    ],
    status: "PENDING"
  },
  {
    id: "rec-3",
    title: "Fix canonical tag duplication on '/classes/yoga-for-beginners'",
    description: "Search engines are crawling both query parameter variations and the canonicalized root, diluting the organic indexing signals.",
    priority: "MEDIUM",
    category: "Technical",
    roiScore: 72,
    difficulty: "Easy",
    confidence: "High",
    timeToExecute: "10 min",
    whyItMatters: "Search engine crawlers allocate finite crawl budgets. Duplicated pages reduce site quality scores and delay new page indexation.",
    expectedOutcome: "Consolidated crawl path, faster search engine indexing cycles on beginner categories.",
    steps: [
      { id: "step-1", text: "Locate Next.js head configuration for '/classes/yoga-for-beginners'.", done: false },
      { id: "step-2", text: "Remove the secondary dynamically injected canonical tag.", done: false },
      { id: "step-3", text: "Request index recrawl in Google Search Console.", done: false }
    ],
    status: "PENDING"
  },
  {
    id: "rec-4",
    title: "Intercept 'Mindfulness fitness workshops' from key competitor",
    description: "A major competitor just dropped rankings on this keyword. Update our existing mindfulness post with video modules to secure the featured snippet.",
    priority: "MEDIUM",
    category: "Competitors",
    roiScore: 68,
    difficulty: "Hard",
    confidence: "Medium",
    timeToExecute: "45 min",
    whyItMatters: "Competitor is suffering from indexing decay on their key article. A structured video list can quickly secure the top rich snippet.",
    expectedOutcome: "Rank #1 for high-volume mindfulness variations, generating high CTR.",
    steps: [
      { id: "step-1", text: "Draft three video transcripts summarizing our corporate mindfulness modules.", done: false },
      { id: "step-2", text: "Embed corresponding video blocks inside the mindfulness blog article.", done: false },
      { id: "step-3", text: "Apply VideoObject structured data code on the page head.", done: false }
    ],
    status: "PENDING"
  }
];

const INITIAL_COMPETITORS: Competitor[] = [
  {
    id: "comp-1",
    domain: "yogaworks-academy.com",
    domainAuthority: 62,
    overlappingKeywords: 2450,
    visibility: 22.4,
    driftStatus: "GAINING",
    recentPages: [
      { title: "Syllabus Breakdown: 200hr Teacher Training Course", url: "https://yogaworks-academy.com/blog/200hr-syllabus", date: "2 days ago", trafficEst: 1450 },
      { title: "Yoga Benefits for Remote Teams - Complete Guide", url: "https://yogaworks-academy.com/corporate/remote-benefits", date: "1 week ago", trafficEst: 890 }
    ],
    keywordGaps: [
      { keyword: "online yoga certification cost", compRank: 2, zugaRank: 12, volume: 1800 },
      { keyword: "yoga training syllabus pdf", compRank: 4, zugaRank: null, volume: 950 },
      { keyword: "yoga sequence for Desk Workers", compRank: 1, zugaRank: 8, volume: 1200 }
    ]
  },
  {
    id: "comp-2",
    domain: "fitnesspathway-yoga.org",
    domainAuthority: 54,
    overlappingKeywords: 1100,
    visibility: 12.8,
    driftStatus: "STABLE",
    recentPages: [
      { title: "How to Choose a Yoga Teacher Certification Program", url: "https://fitnesspathway-yoga.org/guide", date: "5 days ago", trafficEst: 420 }
    ],
    keywordGaps: [
      { keyword: "nri weight loss plans", compRank: 3, zugaRank: 22, volume: 750 },
      { keyword: "breathe exercise mindfulness", compRank: 5, zugaRank: null, volume: 3200 }
    ]
  },
  {
    id: "comp-3",
    domain: "vinyasa-flow-hq.net",
    domainAuthority: 41,
    overlappingKeywords: 890,
    visibility: 6.2,
    driftStatus: "LOSING",
    recentPages: [
      { title: "Top Yoga Poses for Daily Practice", url: "https://vinyasa-flow-hq.net/poses", date: "2 weeks ago", trafficEst: 110 }
    ],
    keywordGaps: [
      { keyword: "vinyasa teacher salary", compRank: 8, zugaRank: 4, volume: 500 }
    ]
  }
];

const INITIAL_BACKLINKS: BacklinkOpportunity[] = [
  {
    id: "bl-1",
    sourceDomain: "yogajournal-authority.com",
    domainRating: 78,
    targetPage: "/corporate-yoga",
    anchorText: "Corporate Wellness Solutions 2024",
    opportunityType: "Broken Link",
    status: "NEW",
    outreachTemplate: `Subject: Broken link inside top corporate wellness solutions

Hi Editor Team,

I was reading your comprehensive article on "Top Corporate Wellness Solutions 2024" and noticed that your link to "ActiveYogaAtWork" is currently broken (pointing to a dead domain).

We recently compiled a highly detailed, updated resource: "The Ultimate Guide to Corporate Yoga & Productivity Benefits" specifically tailored for remote-first teams. It features desk-stretching frameworks and ROI calculators.

If you are updating the article, it might make a wonderful, functional replacement link for your readers:
https://zuga.fitness/corporate-yoga

Thanks so much for putting together such high-quality resources, and keep up the great work!

Warmly,
Zuga SEO Specialist`
  },
  {
    id: "bl-2",
    sourceDomain: "healthy-living-hub.org",
    domainRating: 65,
    targetPage: "/blog/online-yoga-certification-requirements",
    anchorText: "how to teach yoga professionally",
    opportunityType: "Unlinked Mention",
    status: "NEW",
    outreachTemplate: `Subject: Mention of Yoga Training Criteria in your article

Hello,

I noticed you mentioned Zuga Fitness's teacher modules in your recent post about "how to teach yoga professionally". Thank you so much for the shoutout!

Would you be open to hyperlinking our name to our certified syllabus page so your readers can easily download our complete curriculum curriculum?

Syllabus page: https://zuga.fitness/blog/online-yoga-certification-requirements

Best regards,
The Zuga Team`
  },
  {
    id: "bl-3",
    sourceDomain: "corporate-hr-digest.com",
    domainRating: 52,
    targetPage: "/corporate-yoga",
    anchorText: "HR yoga partner benefits",
    opportunityType: "Guest Post",
    status: "OUTREACHED",
    outreachTemplate: `Subject: Guest Pitch: Yoga Ergonomics for Remote Desk Workers

Hi HR Digest Team,

I'd love to write a high-value guest post for your readers about "Yoga Ergonomics for Remote Desk Workers".

We have some exclusive data regarding HR stress reduction metrics that your audience would find incredibly valuable.

Let me know if this topic fits your content schedule!

Cheers,
Head of Growth, Zuga Fitness`
  }
];

const INITIAL_TECHNICAL_ISSUES: TechnicalIssue[] = [
  { id: "tech-1", title: "Duplicate Canonical Tags", description: "The page has two conflicting <link rel='canonical'> tags, which confuses indexing crawlers.", type: "Canonical", severity: "CRITICAL", status: "OPEN", affectedUrl: "/classes/yoga-for-beginners" },
  { id: "tech-2", title: "Sitemap Excludes High-Intent NRI Landing Page", description: "Sitemap XML has not been updated. '/classes/nri-online-yoga' is currently missing.", type: "Sitemap", severity: "CRITICAL", status: "OPEN", affectedUrl: "/sitemap.xml" },
  { id: "tech-3", title: "Missing Alt Text on Course Syllabus Diagrams", description: "Syllabus infographics are missing descriptive Alt Text, preventing visual image indexation.", type: "Crawl", severity: "WARNING", status: "OPEN", affectedUrl: "/courses/200hr-syllabus" },
  { id: "tech-4", title: "Non-200 Status inside Internal Link Feed", description: "Two internal links on the blog layout redirect through old paths, causing latency.", type: "Crawl", severity: "NOTICE", status: "OPEN", affectedUrl: "/blog/how-to-start-meditation" }
];

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [keywords, setKeywords] = useState<Keyword[]>(INITIAL_KEYWORDS);
  const [recommendations, setRecommendations] = useState<Recommendation[]>(INITIAL_RECOMMENDATIONS);
  const [competitors, setCompetitors] = useState<Competitor[]>(INITIAL_COMPETITORS);
  const [backlinkOpportunities, setBacklinkOpportunities] = useState<BacklinkOpportunity[]>(INITIAL_BACKLINKS);
  const [technicalIssues, setTechnicalIssues] = useState<TechnicalIssue[]>(INITIAL_TECHNICAL_ISSUES);

  // Crawling States
  const [isCrawling, setIsCrawling] = useState(false);
  const [crawlProgress, setCrawlProgress] = useState(0);

  // UI States
  const [commandPaletteOpen, setCommandPaletteOpen] = useState(false);
  const [activeSearchQuery, setActiveSearchQuery] = useState("");

  // SEO Editor States
  const [currentDraft, setCurrentDraft] = useState(
    `# Online Yoga Teacher Training & Certification

Are you ready to transform your practice and become a certified instructor? Our online yoga teacher training provides everything you need to start teaching professionally.

## Why Choose Zuga's Program?

Our program stands out because we offer flexible scheduling options and complete guidance. We help you learn standard alignment principles, class styling, and vinyasa flows.

### Course Syllabus Highlights:
- History of Yoga & Ancient Texts
- Anatomy & Physiology for Yoga Instructors
- Business of Yoga & Marketing your classes`
  );

  const [seoScore, setSeoScore] = useState(64);
  const [readabilityScore, setReadabilityScore] = useState(72);

  // Notification Toast State
  const [toast, setToast] = useState<{ message: string; type: "success" | "info" | "warning" } | null>(null);

  const triggerNotification = (message: string, type: "success" | "info" | "warning" = "info") => {
    setToast({ message, type });
  };

  useEffect(() => {
    if (toast) {
      const timer = setTimeout(() => {
        setToast(null);
      }, 4000);
      return () => clearTimeout(timer);
    }
  }, [toast]);

  // SEO Editor scoring engine simulation
  const [seoChecks, setSeoChecks] = useState<AppState["seoChecks"]>([
    { id: "chk-1", text: "Primary keyword 'online yoga teacher training' in H1", passed: true, tip: "H1 contains the correct phrase.", impact: "High" },
    { id: "chk-2", text: "Syllabus and curriculum detail mentioned", passed: false, tip: "Add 'syllabus requirements' or 'curriculum' keywords to increase semantic depth.", impact: "High" },
    { id: "chk-3", text: "Presence of internal links", passed: false, tip: "Link to your beginner classes page to boost crawl juice.", impact: "Medium" },
    { id: "chk-4", text: "Readability and sentence structure", passed: true, tip: "Sentences are concise and easy to read.", impact: "Low" },
    { id: "chk-5", text: "Incorporate 'yoga teacher certification' directly", passed: true, tip: "Excellent phrase alignment.", impact: "High" },
    { id: "chk-6", text: "Include EEAT signals / instructor credentials", passed: false, tip: "Add a short bio of the registered teachers.", impact: "High" }
  ]);

  const updateDraft = (text: string) => {
    setCurrentDraft(text);

    // Dynamic scoring logic based on content changes!
    let score = 50;
    const checks = [...seoChecks];

    const hasSyllabus = text.toLowerCase().includes("syllabus") || text.toLowerCase().includes("curriculum");
    checks[1].passed = hasSyllabus;
    if (hasSyllabus) score += 15;

    const hasInternalLink = text.includes("https://") || text.includes("(/classes");
    checks[2].passed = hasInternalLink;
    if (hasInternalLink) score += 15;

    const hasCredentials = text.toLowerCase().includes("credentials") || text.toLowerCase().includes("certified") || text.toLowerCase().includes("registered");
    checks[5].passed = hasCredentials;
    if (hasCredentials) score += 10;

    const hasYogaTeacherTr = text.toLowerCase().includes("online yoga teacher training");
    checks[0].passed = hasYogaTeacherTr;
    if (hasYogaTeacherTr) score += 10;

    // Readability simulation
    const words = text.split(/\s+/).filter(Boolean).length;
    const paragraphs = text.split("\n\n").filter(Boolean).length;
    let readScore = Math.min(95, Math.max(45, Math.round(75 + paragraphs - (words / 50))));

    setSeoScore(Math.min(100, score));
    setReadabilityScore(readScore);
    setSeoChecks(checks);
  };

  // Performance Metrics
  const [performanceMetrics] = useState<AppState["performanceMetrics"]>({
    lcp: 1.2, // seconds
    fid: 12, // ms
    cls: 0.04,
    speedIndex: 1.4 // seconds
  });

  // Keyword CRUD
  const addKeyword = (phrase: string, intent: Keyword["intent"], difficulty: number, volume: number) => {
    const opp = Math.max(10, Math.min(99, Math.round(100 - difficulty + (volume / 200))));
    const newKw: Keyword = {
      id: `kw-${Date.now()}`,
      phrase,
      intent,
      difficulty,
      volume,
      ranking: 99,
      previousRanking: 99,
      opportunityScore: opp,
      isPinned: false
    };
    setKeywords((prev) => [newKw, ...prev]);
    triggerNotification(`Successfully started tracking keyword: "${phrase}"`, "success");
  };

  const togglePinKeyword = (id: string) => {
    setKeywords((prev) =>
      prev.map((kw) => (kw.id === id ? { ...kw, isPinned: !kw.isPinned } : kw))
    );
  };

  const deleteKeyword = (id: string) => {
    const kw = keywords.find((k) => k.id === id);
    setKeywords((prev) => prev.filter((k) => k.id !== id));
    if (kw) {
      triggerNotification(`Removed keyword "${kw.phrase}" from tracker.`, "info");
    }
  };

  // Recommendation Management
  const toggleStep = (recId: string, stepId: string) => {
    setRecommendations((prev) =>
      prev.map((rec) => {
        if (rec.id === recId) {
          const updatedSteps = rec.steps.map((st) => (st.id === stepId ? { ...st, done: !st.done } : st));
          const allCompleted = updatedSteps.every((st) => st.done);
          return {
            ...rec,
            steps: updatedSteps,
            status: allCompleted ? "COMPLETED" : "PENDING" as any
          };
        }
        return rec;
      })
    );
  };

  const completeRecommendation = (recId: string) => {
    setRecommendations((prev) =>
      prev.map((rec) => {
        if (rec.id === recId) {
          return {
            ...rec,
            status: "COMPLETED",
            steps: rec.steps.map((st) => ({ ...st, done: true }))
          };
        }
        return rec;
      })
    );
    const rec = recommendations.find((r) => r.id === recId);
    if (rec) {
      triggerNotification(`Completed recommendation! Outstanding growth ROI points captured.`, "success");
    }
  };

  const addRecommendation = (rec: Omit<Recommendation, "id" | "status">) => {
    const newRec: Recommendation = {
      ...rec,
      id: `rec-${Date.now()}`,
      status: "PENDING"
    };
    setRecommendations((prev) => [newRec, ...prev]);
  };

  // Crawler Simulation
  const startCrawl = () => {
    if (isCrawling) return;
    setIsCrawling(true);
    setCrawlProgress(0);
    triggerNotification("Starting SEO Crawler Engine... scanning sitemap and competitor nodes.", "info");

    const interval = setInterval(() => {
      setCrawlProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval);
          setIsCrawling(false);
          // Randomly trigger mock additions/updates
          addRecommendation({
            title: "Optimize NRI Yoga syllabus after crawler discovery",
            description: "Discovered low keyword competition and 12% rise in monthly queries for weekend online schedules.",
            priority: "CRITICAL",
            category: "Keywords",
            roiScore: 92,
            difficulty: "Easy",
            confidence: "High",
            timeToExecute: "15 min",
            whyItMatters: "Weekend timezone availability for USA-based NRI professionals has high conversion indices.",
            expectedOutcome: "Immediate indexing and potential ranking of #3-5.",
            steps: [
              { id: "crawl-st-1", text: "Create /classes/nri-weekend-yoga target folder.", done: false },
              { id: "crawl-st-2", text: "Draft dynamic local schedule table widget.", done: false }
            ]
          });
          triggerNotification("SEO Crawl complete. Found 1 high-priority NRI organic keyword gap!", "success");
          return 100;
        }
        return prev + 10;
      });
    }, 400);
  };

  // Backlink opportunity status updates
  const updateBacklinkStatus = (id: string, status: BacklinkOpportunity["status"]) => {
    setBacklinkOpportunities((prev) =>
      prev.map((bl) => (bl.id === id ? { ...bl, status } : bl))
    );
    triggerNotification(`Outreach pitch updated to ${status}.`, "success");
  };

  // Technical issues resolving
  const resolveTechnicalIssue = (id: string) => {
    setTechnicalIssues((prev) =>
      prev.map((ti) => (ti.id === id ? { ...ti, status: "RESOLVED" } : ti))
    );
    const issue = technicalIssues.find((t) => t.id === id);
    if (issue) {
      triggerNotification(`Successfully resolved: "${issue.title}". Validating changes on next recrawl.`, "success");
    }
  };

  return (
    <AppContext.Provider
      value={{
        keywords,
        recommendations,
        competitors,
        backlinkOpportunities,
        technicalIssues,
        isCrawling,
        crawlProgress,
        commandPaletteOpen,
        activeSearchQuery,
        currentDraft,
        seoScore,
        readabilityScore,
        seoChecks,
        performanceMetrics,
        setCommandPaletteOpen,
        setActiveSearchQuery,
        addKeyword,
        togglePinKeyword,
        deleteKeyword,
        toggleStep,
        completeRecommendation,
        addRecommendation,
        startCrawl,
        updateDraft,
        updateBacklinkStatus,
        resolveTechnicalIssue,
        triggerNotification,
        toast
      }}
    >
      {children}
    </AppContext.Provider>
  );
};

export const useAppState = () => {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error("useAppState must be used within an AppProvider");
  }
  return context;
};
