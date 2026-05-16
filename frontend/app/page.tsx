"use client";

import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { 
  Brain, 
  Zap, 
  Activity, 
  History as HistoryIcon, 
  Compass, 
  Settings, 
  ChevronRight,
  Sun,
  Moon,
  Info,
  CheckCircle2,
  AlertCircle,
  LineChart,
  Calendar,
  Clock,
  RefreshCw,
  Sparkles,
  PenLine,
  Trash2,
  TrendingUp,
  Target,
  Star
} from "lucide-react";

// --- Components ---

const RadiantBackground = () => (
  <div className="fixed inset-0 pointer-events-none z-0 overflow-hidden bg-[#F1F5F9]">
    <div className="absolute top-[-15%] left-[-10%] w-[50%] h-[50%] bg-blue-200/40 rounded-full blur-[140px]" />
    <div className="absolute bottom-[-10%] right-[-10%] w-[50%] h-[50%] bg-purple-200/40 rounded-full blur-[140px]" />
    <div className="absolute top-[20%] right-[15%] w-[35%] h-[35%] bg-emerald-100/40 rounded-full blur-[120px]" />
  </div>
);

const NeuralBurst = ({ active }: { active: boolean }) => {
  if (!active) return null;
  return (
    <div className="fixed inset-0 pointer-events-none z-[100] flex items-center justify-center">
      <motion.div 
        initial={{ scale: 0, opacity: 0 }}
        animate={{ scale: [0, 1.2, 1], opacity: [0, 1, 0] }}
        transition={{ duration: 1.5, ease: "easeOut" }}
        className="absolute w-[600px] h-[600px] bg-primary/10 rounded-full blur-[100px]"
      />
      {[...Array(30)].map((_, i) => (
        <motion.div
          key={i}
          initial={{ scale: 0, opacity: 1, x: 0, y: 0, rotate: 0 }}
          animate={{ 
            scale: [0, 1, 0.5, 0], 
            opacity: [1, 1, 1, 0],
            x: (Math.random() - 0.5) * 1000,
            y: (Math.random() - 0.5) * 1000,
            rotate: Math.random() * 360
          }}
          transition={{ duration: 2, ease: "easeOut" }}
          className="absolute"
        >
          <Star size={Math.random() * 24 + 12} className="text-amber-400 fill-amber-400 shadow-[0_0_20px_rgba(251,191,36,0.6)]" />
        </motion.div>
      ))}
      {[...Array(20)].map((_, i) => (
        <motion.div
          key={`sparkle-${i}`}
          initial={{ scale: 0, opacity: 1, x: 0, y: 0 }}
          animate={{ 
            scale: [0, 1, 0], 
            opacity: [1, 1, 0],
            x: (Math.random() - 0.5) * 1200,
            y: (Math.random() - 0.5) * 1200,
          }}
          transition={{ duration: 1.5, ease: "easeOut", delay: 0.1 }}
          className="absolute"
        >
          <Sparkles className="text-primary w-6 h-6" />
        </motion.div>
      ))}
    </div>
  );
};

const Sparkline = ({ color }: { color: string }) => (
  <svg width="40" height="15" className="opacity-40">
    <motion.path
      d="M0 10 L8 5 L16 12 L24 3 L32 8 L40 5"
      fill="none"
      stroke={color}
      strokeWidth="2"
      initial={{ pathLength: 0 }}
      animate={{ pathLength: 1 }}
      transition={{ duration: 2, repeat: Infinity, repeatType: "reverse" }}
    />
  </svg>
);

const LiveClock = () => {
  const [time, setTime] = useState(new Date());
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    const timer = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);
  
  if (!mounted) return <div className="h-4 w-32 bg-slate-200 animate-pulse rounded" />;

  return (
    <div className="flex items-center gap-3 text-slate-500 font-mono text-[10px] tracking-widest bg-white/60 px-5 py-2.5 rounded-2xl border border-white/80 shadow-sm backdrop-blur-md">
       <Clock size={12} className="text-primary animate-spin-slow" />
       {time.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
       <span className="text-slate-300 ml-1">/</span>
       <span className="text-slate-400 font-black uppercase">{time.toLocaleDateString([], { weekday: 'short', month: 'short', day: 'numeric' })}</span>
    </div>
  );
};

export default function AurenCelebrationDashboard() {
  const [currentTab, setCurrentTab] = useState<"dashboard" | "archive" | "insights">("dashboard");
  const [journal, setJournal] = useState("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isSyncing, setIsSyncing] = useState(false);
  const [lastStatus, setLastStatus] = useState<"idle" | "success" | "error">("idle");
  const [lastSync, setLastSync] = useState<string | null>(null);
  const [showCelebration, setShowCelebration] = useState(false);
  
  const [auditData, setAuditData] = useState<any>(null);
  const [recommendations, setRecommendations] = useState<any[]>([]);
  const [journals, setJournals] = useState<any[]>([]);
  const [memories, setMemories] = useState<any[]>([]);

  const API_BASE = "http://127.0.0.1:8000";

  useEffect(() => {
    fetchAllData();
  }, [currentTab]);

  const fetchAllData = async () => {
    setIsSyncing(true);
    
    // Non-blocking parallel fetching
    const fetchItem = async (url: string, setter: (data: any) => void) => {
        try {
            const res = await fetch(url);
            if (res.ok) {
                const data = await res.json();
                setter(data);
            }
        } catch (e) {
            console.error(`Fetch failed for ${url}:`, e);
        }
    };

    await Promise.all([
        fetchItem(`${API_BASE}/api/audit`, setAuditData),
        fetchItem(`${API_BASE}/api/recommendations`, setRecommendations),
        fetchItem(`${API_BASE}/api/journals`, setJournals),
        fetchItem(`${API_BASE}/api/memories`, setMemories)
    ]);
    
    setLastSync(new Date().toLocaleTimeString());
    setIsSyncing(false);
  };

  const handleSubmit = async () => {
    if (!journal.trim()) return;
    setIsAnalyzing(true);
    setLastStatus("idle");
    
    try {
      const res = await fetch(`${API_BASE}/api/journals`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content: journal })
      });
      
      if (res.ok) {
        setLastStatus("success");
        setShowCelebration(true);
        setTimeout(() => setShowCelebration(false), 2000);
        setJournal("");
        setTimeout(() => fetchAllData(), 1200);
        setTimeout(() => setLastStatus("idle"), 4000);
      } else {
        setLastStatus("error");
      }
    } catch (e) {
      setLastStatus("error");
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await fetch(`${API_BASE}/api/journals/${id}`, { method: "DELETE" });
      fetchAllData();
    } catch (e) {
      console.error("Deletion failed:", e);
    }
  };

  const getMetrics = () => {
    const m = auditData?.mood_chart_data || [{ v: 0.5 }, { v: 0.5 }, { v: 0.2 }];
    const scale = (val: number) => {
        const base = val > 1 ? val : val * 100;
        return Math.min(100, Math.max(0, Math.round(base * 10) / 10));
    };
    return [
      { label: "Focus", val: scale(m[1]?.v || 0.5), color: "#3B82F6", grad: "from-blue-400 to-blue-600" },
      { label: "Stability", val: scale(m[0]?.v || 0.5), color: "#10B981", grad: "from-emerald-400 to-emerald-600" },
      { label: "Stress", val: scale(m[2]?.v || 0.2), color: "#F43F5E", grad: "from-rose-400 to-rose-600" }
    ];
  };

  return (
    <div className="min-h-screen w-full flex flex-col font-sans selection:bg-primary/20 text-slate-900 bg-slate-50">
      <RadiantBackground />
      <NeuralBurst active={showCelebration} />

      {/* 1. Header */}
      <nav className="h-24 w-full border-b border-slate-200/60 px-12 flex items-center justify-between sticky top-0 bg-white/40 backdrop-blur-2xl z-50">
        <div className="flex items-center gap-16">
          <div className="flex items-center gap-4 cursor-pointer group">
            <div className="w-11 h-11 rounded-[1.25rem] bg-slate-900 flex items-center justify-center shadow-2xl group-hover:bg-primary transition-all duration-500">
              <Brain size={24} className="text-white" />
            </div>
            <span className="font-black tracking-tighter text-2xl uppercase italic text-slate-900">Auren</span>
          </div>
          
          <div className="flex items-center gap-12 text-[10px] font-black uppercase tracking-[0.4em] text-slate-400">
             {[
               { id: "dashboard", label: "Dashboard", icon: Compass },
               { id: "archive", label: "Archive", icon: HistoryIcon },
               { id: "insights", label: "Insights", icon: LineChart }
             ].map((tab) => (
               <button 
                 key={tab.id}
                 onClick={() => setCurrentTab(tab.id as any)}
                 className={`flex items-center gap-3 transition-all pb-1.5 border-b-2 ${
                   currentTab === tab.id ? "text-primary border-primary" : "border-transparent hover:text-slate-900"
                 }`}
               >
                 <tab.icon size={14} />
                 {tab.label}
               </button>
             ))}
          </div>
        </div>
        
        <div className="flex items-center gap-10">
           <LiveClock />
           <button 
             onClick={fetchAllData}
             disabled={isSyncing}
             className="w-10 h-10 rounded-full bg-white/80 border border-slate-200 flex items-center justify-center text-slate-400 hover:text-primary hover:border-primary/40 transition-all shadow-sm"
           >
             <RefreshCw size={16} className={isSyncing ? "animate-spin text-primary" : ""} />
           </button>
        </div>
      </nav>

      {/* 2. Grid */}
      <div className="flex-1 grid grid-cols-1 md:grid-cols-12 gap-10 p-12 max-w-[1850px] mx-auto w-full z-10">
        
        <aside className="md:col-span-3 flex flex-col gap-10">
          <section className="bg-white/80 border border-white/60 shadow-2xl shadow-slate-200/50 p-10 rounded-[3rem] backdrop-blur-xl">
            <div className="flex items-center justify-between mb-8">
              <h3 className="text-[10px] font-black uppercase tracking-[0.4em] text-slate-400 flex items-center gap-2">
                 <Zap size={14} className="text-primary" /> Persona Audit
              </h3>
              <div className="status-dot w-2 h-2 rounded-full bg-emerald-500 animate-pulse shadow-[0_0_10px_rgba(16,185,129,0.5)]" />
            </div>
            <div className="text-md leading-relaxed text-slate-600 mb-10 font-medium italic border-l-[3px] border-primary/20 pl-6">
              {auditData?.narrative_summary || "Synthesizing behavioral patterns from your current resonance..."}
            </div>
            <div className="space-y-3">
              {auditData?.active_patterns_description?.slice(0, 4).map((p: string, i: number) => (
                <motion.div 
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.1 }}
                  key={i} 
                  className="p-5 rounded-2xl bg-slate-50/50 border border-slate-100/80 text-[11px] font-black text-slate-500 flex items-center gap-4 hover:bg-white transition-all group"
                >
                  <Sparkline color="#A855F7" />
                  {p}
                </motion.div>
              ))}
            </div>
          </section>

          <section className="bg-white/20 border border-white/60 backdrop-blur-md p-10 rounded-[3rem] flex-1">
             <h3 className="text-[10px] font-black uppercase tracking-[0.4em] text-slate-400 mb-12 flex items-center gap-3">
                <Activity size={14} className="text-slate-300" /> Cognitive Flow
             </h3>
             <div className="space-y-12">
                {getMetrics().map((s) => (
                  <div key={s.label} className="space-y-4">
                    <div className="flex justify-between text-[11px] font-black text-slate-400 uppercase tracking-[0.4em]">
                       <span>{s.label}</span>
                       <span className="text-slate-900 font-mono text-xs">{s.val}%</span>
                    </div>
                    <div className="h-2.5 w-full bg-slate-200/50 rounded-full overflow-hidden p-0.5 border border-white/40 shadow-inner">
                       <motion.div 
                         initial={{ width: 0 }} 
                         animate={{ width: `${s.val}%` }} 
                         transition={{ duration: 1.2, ease: "circOut" }}
                         className={`h-full rounded-full bg-gradient-to-r ${s.grad} shadow-lg`} 
                       />
                    </div>
                  </div>
                ))}
             </div>
          </section>
        </aside>

        <main className="md:col-span-6 flex flex-col gap-10">
          <AnimatePresence mode="wait">
            {currentTab === "dashboard" && (
              <motion.section key="dashboard" initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} className="flex-1 flex flex-col">
                <div className="bg-white border border-slate-100 shadow-3xl shadow-slate-200/60 rounded-[4.5rem] p-16 flex-1 flex flex-col gap-10 relative overflow-hidden focus-within:border-primary/40 focus-within:shadow-primary/5 transition-all duration-700">
                  <div className="absolute top-0 right-0 p-12 opacity-[0.03] rotate-12">
                     <Brain size={200} />
                  </div>
                  
                  <div className="space-y-3 z-10">
                    <h2 className="text-5xl font-black tracking-tighter text-slate-900">Evolve with Auren.</h2>
                    <p className="text-slate-400 font-medium text-lg leading-relaxed">Your journal entries update your long-term cognitive model in real-time.</p>
                  </div>

                  <div className="flex-1 bg-slate-50/50 rounded-[3rem] border border-slate-100 p-10 flex flex-col gap-4 focus-within:bg-white focus-within:shadow-xl focus-within:shadow-primary/5 transition-all z-10">
                    <textarea 
                      value={journal}
                      onChange={(e) => setJournal(e.target.value)}
                      className="flex-1 bg-transparent border-none outline-none focus:outline-none focus:ring-0 text-3xl font-light leading-relaxed text-slate-700 placeholder:text-slate-200 resize-none italic"
                      placeholder="Share your resonance... Auren is listening."
                    />
                    <div className="flex items-center justify-between">
                       <div className="flex items-center gap-4">
                         {isAnalyzing && <div className="text-primary text-[10px] font-black uppercase flex items-center gap-2 animate-pulse"><RefreshCw size={14} className="animate-spin"/> Synchronizing Delta...</div>}
                         {lastStatus === "success" && <div className="text-emerald-500 text-[10px] font-black uppercase flex items-center gap-2"><CheckCircle2 size={14}/> Persona Refined</div>}
                       </div>
                       <motion.button 
                        whileHover={{ scale: 1.05, boxShadow: "0 20px 40px rgba(0,0,0,0.1)" }}
                        whileTap={{ scale: 0.95 }}
                        onClick={handleSubmit} 
                        disabled={isAnalyzing || !journal.trim()}
                        className="bg-slate-900 text-white font-black px-12 py-5 rounded-[2rem] flex items-center gap-3 shadow-2xl hover:bg-primary transition-all duration-500"
                      >
                        Update Brain <ChevronRight size={20} />
                      </motion.button>
                    </div>
                  </div>
                </div>
              </motion.section>
            )}

            {currentTab === "archive" && (
              <motion.section key="archive" initial={{ opacity: 0, y: 40 }} animate={{ opacity: 1, y: 0 }} className="bg-white border border-slate-100 shadow-3xl p-16 rounded-[4.5rem] flex-1 overflow-y-auto">
                <h2 className="text-3xl font-black mb-12 text-slate-900 flex items-center gap-4">
                   <HistoryIcon size={28} className="text-primary" /> Temporal Archive
                </h2>
                <div className="space-y-8">
                  {journals.length > 0 ? journals.map((j) => (
                    <motion.div key={j.id} layout className="p-10 rounded-[3rem] bg-slate-50 border border-slate-100 hover:bg-white hover:border-primary/30 transition-all group relative">
                       <button 
                         onClick={() => handleDelete(j.id)}
                         className="absolute top-8 right-8 p-3 rounded-2xl bg-white text-slate-300 hover:text-rose-500 hover:bg-rose-50 transition-all opacity-0 group-hover:opacity-100 shadow-sm"
                       >
                         <Trash2 size={16} />
                       </button>
                       <div className="text-[10px] text-primary/60 font-black uppercase tracking-[0.25em] mb-6 flex items-center gap-3">
                          <Calendar size={14}/> {new Date(j.created_at).toLocaleDateString(undefined, { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
                       </div>
                       <p className="text-xl text-slate-600 leading-relaxed font-light italic">"{j.content}"</p>
                    </motion.div>
                  )) : <div className="text-slate-300 italic text-center mt-32 text-xl font-light">Your cognitive history is currently a blank canvas.</div>}
                </div>
              </motion.section>
            )}

            {currentTab === "insights" && (
              <motion.section key="insights" initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} className="bg-white border border-slate-100 shadow-3xl p-16 rounded-[4.5rem] flex-1 overflow-y-auto">
                <h2 className="text-3xl font-black mb-12 text-slate-900 flex items-center gap-4">
                   <TrendingUp size={28} className="text-primary" /> Intelligence Fragments
                </h2>
                <div className="grid grid-cols-2 gap-8">
                  {memories.length > 0 ? memories.map((m) => (
                    <div key={m.id} className="p-10 rounded-[3.5rem] bg-slate-50 border border-slate-100 hover:bg-white hover:shadow-2xl hover:shadow-primary/5 transition-all group relative overflow-hidden">
                       <div className="absolute top-0 right-0 p-8 opacity-[0.05] group-hover:scale-125 transition-transform">
                          <Activity size={40} />
                       </div>
                       <div className="text-[10px] text-primary font-black uppercase tracking-[0.4em] mb-6">{m.kind}</div>
                       <p className="text-lg text-slate-600 leading-relaxed mb-8 font-bold italic">"{m.content}"</p>
                       <div className="flex items-center gap-4">
                         <div className="h-1.5 flex-1 bg-slate-100 rounded-full overflow-hidden border border-slate-200/40">
                            <motion.div initial={{ width: 0 }} animate={{ width: `${m.strength * 100}%` }} className="h-full bg-primary" />
                         </div>
                         <div className="text-[10px] font-black text-slate-300">{Math.round(m.strength * 100)}%</div>
                       </div>
                    </div>
                  )) : <div className="col-span-2 text-slate-300 italic text-center mt-32 text-xl font-light">Deep cognitive patterns are still forming.</div>}
                </div>
              </motion.section>
            )}
          </AnimatePresence>
        </main>

        <aside className="md:col-span-3 flex flex-col gap-10">
          <section className="bg-white border border-slate-200 p-8 rounded-[3rem] shadow-sm">
             <h3 className="text-[10px] font-black uppercase tracking-[0.4em] text-slate-400 mb-8 px-4 flex items-center gap-3">
                <Sun size={14} className="text-amber-500" /> Atmospheric Sync
             </h3>
             <div className="grid grid-cols-2 gap-6">
                <div className="p-6 rounded-[2rem] bg-slate-50 border border-slate-100 text-center group hover:bg-white hover:border-primary/20 transition-all cursor-default">
                   <Sun size={24} className="mx-auto mb-4 text-amber-500/40 group-hover:text-amber-500 transition-all group-hover:scale-110" />
                   <div className="text-[9px] text-slate-400 font-black uppercase tracking-widest">Environment</div>
                   <div className="text-xs font-black text-slate-900 mt-1 uppercase italic tracking-tighter">Luminous</div>
                </div>
                <div className="p-6 rounded-[2rem] bg-slate-50 border border-slate-100 text-center group hover:bg-white hover:border-primary/20 transition-all cursor-default">
                   <Moon size={24} className="mx-auto mb-4 text-indigo-500/40 group-hover:text-indigo-500 transition-all group-hover:scale-110" />
                   <div className="text-[9px] text-slate-400 font-black uppercase tracking-widest">Aesthetic</div>
                   <div className="text-xs font-black text-slate-900 mt-1 uppercase italic tracking-tighter">Serene</div>
                </div>
             </div>
          </section>

          <section className="flex-1 flex flex-col gap-6 overflow-hidden">
             <h3 className="text-[10px] font-black uppercase tracking-[0.4em] text-primary px-8 flex items-center gap-3">
                <Target size={14} /> Intelligence Directives
             </h3>
             <div className="space-y-6 overflow-y-auto pr-2 px-1 custom-scrollbar">
                {recommendations.length > 0 ? recommendations.map((r, i) => (
                  <motion.div 
                    key={i}
                    whileHover={{ scale: 1.05, x: -10 }} 
                    className="p-10 rounded-[3.5rem] bg-white border border-slate-200 shadow-xl shadow-slate-200/30 hover:border-primary transition-all cursor-pointer group relative overflow-hidden"
                  >
                     <div className="absolute top-0 right-0 p-8 opacity-[0.03] group-hover:rotate-12 transition-transform">
                        <Zap size={36} />
                     </div>
                     <div className="text-[9px] font-black text-primary tracking-[0.5em] mb-4 uppercase">{r.category}</div>
                     <h4 className="font-black text-slate-900 text-lg leading-tight group-hover:text-primary transition-colors">{r.activity_name}</h4>
                     <p className="text-[12px] text-slate-500 mt-6 leading-relaxed font-medium">{r.reasoning}</p>
                  </motion.div>
                )) : <div className="px-10 italic text-slate-300 text-xs mt-10 font-medium">Awaiting neural resonance for suggestions...</div>}
             </div>
          </section>
        </aside>

      </div>
    </div>
  );
}
