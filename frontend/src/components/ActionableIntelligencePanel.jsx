import { useState } from 'react';
import { Copy, CheckCircle, Clock, Zap, TrendingUp, Edit3, Hash, Lightbulb, Target, Award, ChevronDown, ChevronUp, Dna, BarChart2, FileText, Activity, AlertCircle, Scissors, Sparkles } from 'lucide-react';

const CollapsibleSection = ({ title, icon: Icon, children, defaultOpen = false, gradient = "from-purple-50 to-indigo-50", borderColor = "border-purple-200", textColor = "text-purple-900" }) => {
    const [isOpen, setIsOpen] = useState(defaultOpen);

    return (
        <div className={`rounded-2xl border ${borderColor} overflow-hidden transition-all duration-300 shadow-sm hover:shadow-md mb-6 bg-white`}>
            {/* Header */}
            <button
                onClick={() => setIsOpen(!isOpen)}
                className={`w-full flex items-center justify-between p-5 bg-gradient-to-r ${gradient} hover:opacity-95 transition-opacity`}
            >
                <div className="flex items-center gap-4">
                    <div className={`p-2.5 rounded-xl bg-white/80 shadow-sm ${textColor}`}>
                        <Icon className="w-5 h-5" />
                    </div>
                    <h3 className={`font-black text-sm uppercase tracking-widest ${textColor}`}>
                        {title}
                    </h3>
                </div>
                {isOpen ? (
                    <ChevronUp className={`w-5 h-5 ${textColor} opacity-70`} />
                ) : (
                    <ChevronDown className={`w-5 h-5 ${textColor} opacity-70`} />
                )}
            </button>

            {/* Content */}
            <div className={`transition-all duration-300 ease-in-out overflow-hidden ${isOpen ? 'max-h-[3000px] opacity-100' : 'max-h-0 opacity-0'}`}>
                <div className="p-6 border-t border-gray-100/50">
                    {children}
                </div>
            </div>
        </div>
    );
};

export default function ActionableIntelligencePanel({ aiInsights }) {
    if (!aiInsights) return null;

    const [copiedItems, setCopiedItems] = useState({});

    const copyToClipboard = (text, id) => {
        if (!text) return;
        navigator.clipboard.writeText(text);
        setCopiedItems(prev => ({ ...prev, [id]: true }));
        setTimeout(() => {
            setCopiedItems(prev => ({ ...prev, [id]: false }));
        }, 2000);
    };

    // Extract data from various possible response formats
    const data = aiInsights.raw_response || aiInsights || {};

    const {
        instant_action_plan = [],
        hook_generator = {},
        editing_blueprint = {},
        hashtag_caption_strategy = {},
        whats_working_now = {},
        score_projection = {},
        quick_wins_5min = [],
        viral_dna = {},
        retention_engineering = {},
        viral_readiness_score = {},
        proprietary_metrics = {},
        re_edit_suggestions = [],
        transcript = null
    } = data;

    // Visibility Check
    const hasData = (
        (instant_action_plan && instant_action_plan.length > 0) ||
        (re_edit_suggestions && re_edit_suggestions.length > 0) ||
        (hook_generator && hook_generator.options && hook_generator.options.length > 0) ||
        (editing_blueprint && Object.keys(editing_blueprint).length > 0) ||
        (proprietary_metrics && Object.keys(proprietary_metrics).length > 0) ||
        transcript
    );

    const growthVelocityValue = Number.isFinite(Number(data.velocity)) ? Math.round(Number(data.velocity)) : null;

    return (
        <div className="space-y-6 mt-8 max-w-5xl mx-auto">

            {/* 1. TOP-TIER PERFORMANCE SCORE */}
            <div className="bg-slate-900 rounded-3xl p-8 shadow-2xl border border-slate-800 text-white relative overflow-hidden mb-8">
                <div className="absolute top-0 right-0 w-64 h-64 bg-purple-600 rounded-full blur-[100px] opacity-20 -mr-20 -mt-20"></div>
                <div className="absolute bottom-0 left-0 w-64 h-64 bg-blue-600 rounded-full blur-[100px] opacity-10 -ml-20 -mb-20"></div>

                <div className="relative z-10">
                    <div className="flex flex-col md:flex-row justify-between items-center gap-8">
                        <div className="text-center md:text-left">
                            <h2 className="text-3xl font-black mb-2 flex items-center justify-center md:justify-start gap-3">
                                <Zap className="text-yellow-400 w-8 h-8" />
                                VEYRAL INTELLIGENCE
                            </h2>
                            <p className="text-slate-400 font-bold uppercase tracking-widest text-sm">Strategic Performance Audit</p>
                        </div>

                        <div className="flex items-center gap-6">
                            <div className="bg-white/5 backdrop-blur-md rounded-2xl p-4 border border-white/10 text-center min-w-[140px]">
                                <div className="text-[10px] font-black uppercase text-purple-400 mb-1">Viral Potential</div>
                                <div className="text-4xl font-black">{viral_readiness_score?.total_score || score_projection?.current_score || 0}%</div>
                            </div>
                            <div className="bg-white/5 backdrop-blur-md rounded-2xl p-4 border border-white/10 text-center min-w-[140px]">
                                <div className="text-[10px] font-black uppercase text-green-400 mb-1">Growth Velocity</div>
                                <div className="text-4xl font-black text-green-400">
                                    {growthVelocityValue === null ? '--' : `${growthVelocityValue >= 0 ? '+' : ''}${growthVelocityValue}%`}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            {/* 2. RE-EDIT PROTOCOL: The "Killer Feature" */}
            {re_edit_suggestions && re_edit_suggestions.length > 0 && (
                <CollapsibleSection
                    title="VIDEO REPAIR PROTOCOL (Surgical Edits)"
                    icon={Scissors}
                    gradient="from-orange-50 to-red-50"
                    borderColor="border-orange-200"
                    textColor="text-orange-900"
                    defaultOpen={true}
                >
                    <div className="space-y-4">
                        <p className="text-sm font-bold text-orange-800 bg-orange-100/50 p-4 rounded-xl border border-orange-200 mb-4">
                            🚨 ACTION REQUIRED: Implement these surgical edits to increase retention by an estimated 25-40%.
                        </p>
                        <div className="grid gap-4">
                            {re_edit_suggestions.map((item, idx) => (
                                <div key={idx} className="bg-white rounded-2xl p-5 shadow-sm border border-orange-100 flex gap-5 items-start hover:shadow-md transition-all">
                                    <div className="bg-orange-600 text-white font-black px-3 py-1.5 rounded-lg text-xs font-mono shadow-sm">
                                        {item.timestamp}
                                    </div>
                                    <div className="flex-1">
                                        <h4 className="font-black text-slate-900 mb-1 flex items-center gap-2">
                                            {item.action || "Surgical Edit"}
                                            <span className="text-[10px] bg-red-100 text-red-700 px-2 py-0.5 rounded uppercase tracking-tighter">High Impact</span>
                                        </h4>
                                        <p className="text-slate-600 text-sm leading-relaxed mb-3">"{item.instruction}"</p>
                                        <div className="flex items-center gap-2 text-[11px] font-bold text-slate-400 uppercase">
                                            <Activity className="w-3 h-3" />
                                            Why: {item.why_it_works || item.reason}
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </CollapsibleSection>
            )}

            {/* 3. INSTANT ACTION PLAN */}
            {instant_action_plan && instant_action_plan.length > 0 && (
                <CollapsibleSection
                    title="MISSION CRITICAL: 5-MIN FIXES"
                    icon={Zap}
                    gradient="from-yellow-50 to-amber-50"
                    borderColor="border-yellow-200"
                    textColor="text-amber-900"
                >
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {instant_action_plan.map((item, idx) => (
                            <div key={idx} className="bg-white rounded-2xl p-5 border border-amber-100 shadow-sm relative overflow-hidden group">
                                <div className="absolute top-0 right-0 w-24 h-24 bg-amber-400/5 rounded-full -mr-12 -mt-12 transition-all group-hover:scale-110"></div>
                                <div className="relative z-10">
                                    <div className="flex justify-between items-start mb-3">
                                        <span className="bg-amber-600 text-white w-6 h-6 rounded-full flex items-center justify-center font-black text-xs">{idx + 1}</span>
                                        <div className="flex gap-2">
                                            <span className="bg-blue-50 text-blue-700 px-2 py-0.5 rounded font-black text-[10px] uppercase">{item.time_required}</span>
                                            <span className="bg-green-50 text-green-700 px-2 py-0.5 rounded font-black text-[10px] uppercase">+{item.expected_impact}VP</span>
                                        </div>
                                    </div>
                                    <h4 className="font-black text-slate-900 mb-2 leading-tight">{item.action}</h4>
                                    <p className="text-slate-600 text-xs leading-relaxed">{item.instruction}</p>
                                </div>
                            </div>
                        ))}
                    </div>
                </CollapsibleSection>
            )}

            {/* 4. HOOK MATRIX */}
            {hook_generator && hook_generator.options && hook_generator.options.length > 0 && (
                <CollapsibleSection
                    title="SCROLL-STOPPER HOOK MATRIX"
                    icon={Target}
                    gradient="from-purple-50 to-pink-50"
                    borderColor="border-purple-200"
                    textColor="text-purple-900"
                >
                    <div className="space-y-4">
                        {hook_generator.options.map((option, idx) => (
                            <div key={idx} className="bg-slate-50 rounded-2xl p-6 border-2 border-white shadow-sm flex flex-col md:flex-row gap-4 items-center">
                                <div className="flex-1">
                                    <div className="text-[10px] font-black text-purple-400 uppercase mb-2">Psychological Pattern: {option.type || "The Authority Gap"}</div>
                                    <p className="text-lg font-black text-slate-900 mb-1 leading-snug">"{option.text}"</p>
                                    <p className="text-slate-500 text-xs italic">Impact: {option.why}</p>
                                </div>
                                <button
                                    onClick={() => copyToClipboard(option.text, `hook-${idx}`)}
                                    className="bg-purple-600 hover:bg-purple-700 text-white px-6 py-3 rounded-xl font-bold transition-all shadow-lg flex items-center gap-2 whitespace-nowrap"
                                >
                                    {copiedItems[`hook-${idx}`] ? <CheckCircle className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
                                    {copiedItems[`hook-${idx}`] ? "COPIED" : "USE THIS"}
                                </button>
                            </div>
                        ))}
                    </div>
                </CollapsibleSection>
            )}

            {/* 5. VIRAL DNA */}
            {viral_dna && Object.keys(viral_dna).length > 0 && (
                <CollapsibleSection
                    title="ALGORITHM DNA MATCH"
                    icon={Dna}
                    gradient="from-blue-50 to-indigo-50"
                    borderColor="border-blue-200"
                    textColor="text-indigo-900"
                >
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div className="bg-white rounded-2xl p-6 border border-slate-100 shadow-sm">
                            <h4 className="font-black text-slate-900 mb-4 flex items-center gap-2">
                                <Activity className="w-4 h-4 text-green-500" />
                                Niche Patterns detected
                            </h4>
                            <div className="flex flex-wrap gap-2">
                                {(viral_dna.niche_patterns_detected || []).length === 0 && (
                                    <span className="text-slate-500 text-sm">No niche pattern data returned.</span>
                                )}
                                {(viral_dna.niche_patterns_detected || []).map((p, i) => (
                                    <span key={i} className="bg-slate-100 text-slate-700 px-3 py-1.5 rounded-xl font-black text-[11px] uppercase border border-slate-200">{p}</span>
                                ))}
                            </div>
                        </div>
                        <div className="bg-indigo-900 rounded-2xl p-6 text-white relative overflow-hidden">
                            <Sparkles className="absolute top-2 right-2 text-indigo-400 opacity-30 w-12 h-12" />
                            <h4 className="font-black mb-2 flex items-center gap-2">CROSS-PLATFORM IQ</h4>
                            <p className="text-indigo-200 text-xs leading-relaxed">
                                {viral_dna.cross_platform_tips?.[0] || "No cross-platform intelligence returned."}
                            </p>
                        </div>
                    </div>
                </CollapsibleSection>
            )}

            {/* 6. TRANSCRIPT */}
            {transcript && (
                <CollapsibleSection
                    title="EXACT TRANSCRIPT & TOPIC MAP"
                    icon={FileText}
                    gradient="from-slate-50 to-gray-50"
                    borderColor="border-slate-200"
                    textColor="text-slate-800"
                >
                    <div className="bg-slate-50 rounded-2xl p-6 border-2 border-white shadow-inner max-h-[400px] overflow-y-auto">
                        <p className="text-slate-700 leading-relaxed font-medium font-serif text-lg">"{transcript}"</p>
                    </div>
                </CollapsibleSection>
            )}

        </div>
    );
}
