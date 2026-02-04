import React, { useState } from 'react';
import { Copy, CheckCircle, Clock, Zap, TrendingUp, Edit3, Hash, Lightbulb, Target, Award, ChevronDown, ChevronUp } from 'lucide-react';

// Collapsible Section Component
function CollapsibleSection({ title, icon: Icon, gradient, borderColor, textColor = 'text-gray-900', children, defaultOpen = false }) {
    const [isOpen, setIsOpen] = useState(defaultOpen);

    return (
        <div className={`bg-gradient-to-br ${gradient} rounded-xl border-2 ${borderColor} overflow-hidden transition-all duration-300 ${isOpen ? 'shadow-lg' : 'shadow-md'}`}>
            <button
                onClick={() => setIsOpen(!isOpen)}
                className={`w-full p-4 flex items-center justify-between hover:bg-white/30 transition-colors ${textColor}`}
            >
                <h3 className="text-lg font-bold flex items-center">
                    {Icon && <Icon className="mr-2 w-5 h-5" />}
                    {title}
                </h3>
                <div className="flex items-center gap-2">
                    <span className="text-sm font-medium px-3 py-1 bg-white/50 rounded-full">
                        {isOpen ? 'Hide' : 'Show Details'}
                    </span>
                    {isOpen ? (
                        <ChevronUp className="w-6 h-6" />
                    ) : (
                        <ChevronDown className="w-6 h-6" />
                    )}
                </div>
            </button>

            <div className={`transition-all duration-300 ease-in-out ${isOpen ? 'max-h-[5000px] opacity-100' : 'max-h-0 opacity-0 overflow-hidden'}`}>
                <div className="px-6 pb-6">
                    {children}
                </div>
            </div>
        </div>
    );
}

export default function ActionableIntelligencePanel({ aiInsights }) {
    const [copiedItems, setCopiedItems] = useState({});

    if (!aiInsights || aiInsights.status !== 'ready') {
        return null;
    }

    const copyToClipboard = (text, key) => {
        navigator.clipboard.writeText(text);
        setCopiedItems({ ...copiedItems, [key]: true });
        setTimeout(() => {
            setCopiedItems({ ...copiedItems, [key]: false });
        }, 2000);
    };

    const {
        instant_action_plan = [],
        hook_generator = {},
        editing_blueprint = {},
        hashtag_caption_strategy = {},
        whats_working_now = {},
        score_projection = {},
        quick_wins_5min = []
    } = aiInsights.raw_response || aiInsights || {};

    // Check if we have any actionable data
    const hasActionableData = (
        (instant_action_plan && instant_action_plan.length > 0) ||
        (hook_generator && hook_generator.options && hook_generator.options.length > 0) ||
        (editing_blueprint && Object.keys(editing_blueprint).length > 0) ||
        (hashtag_caption_strategy && Object.keys(hashtag_caption_strategy).length > 0) ||
        (whats_working_now && Object.keys(whats_working_now).length > 0) ||
        (score_projection && Object.keys(score_projection).length > 0) ||
        (quick_wins_5min && quick_wins_5min.length > 0)
    );

    if (!hasActionableData) {
        return (
            <div className="bg-yellow-50 border-2 border-yellow-200 rounded-lg p-6 mt-6">
                <h3 className="text-xl font-bold text-yellow-900 mb-2">
                    ⚠️ Actionable Intelligence Not Available
                </h3>
                <p className="text-yellow-700 mb-3">
                    The AI analysis completed, but the new actionable intelligence format wasn't generated.
                    This might be because the analysis was done before the update.
                </p>
                <div className="bg-white rounded p-3 text-sm">
                    <p className="font-medium text-gray-900 mb-2">💡 To get actionable intelligence:</p>
                    <ol className="list-decimal list-inside space-y-1 text-gray-700">
                        <li>Request a new AI analysis for this video</li>
                        <li>The new format will include copy-paste hooks, captions, and editing blueprints</li>
                    </ol>
                </div>
            </div>
        );
    }

    return (
        <div className="space-y-4 mt-6">
            {/* Header */}
            <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl p-6 text-center shadow-lg border-2 border-purple-200">
                <h2 className="text-2xl font-bold text-purple-900 mb-2">🎯 Your Actionable Intelligence Report</h2>
                <p className="text-base text-purple-700">Copy-paste ready solutions to make your video go viral</p>
            </div>

            {/* 1. INSTANT ACTION PLAN */}
            {instant_action_plan && instant_action_plan.length > 0 && (
                <CollapsibleSection
                    title="INSTANT ACTION PLAN (Top Priority)"
                    icon={Target}
                    gradient="from-red-50 to-orange-50"
                    borderColor="border-red-300"
                    textColor="text-red-900"
                    defaultOpen={true}
                >
                    <div className="space-y-3">
                        {instant_action_plan.map((item, idx) => (
                            <div key={idx} className="bg-white rounded-lg p-4 shadow-sm border-l-4 border-red-500 hover:shadow-md transition-shadow">
                                <div className="flex items-start justify-between mb-2">
                                    <div className="font-semibold text-sm text-gray-900">
                                        {idx + 1}. {item.action}
                                    </div>
                                    <div className="flex gap-2 text-xs flex-shrink-0 ml-2">
                                        <span className="bg-blue-100 text-blue-800 px-2 py-1 rounded font-medium flex items-center whitespace-nowrap">
                                            <Clock className="w-3 h-3 mr-1" />
                                            {item.time_required}
                                        </span>
                                        <span className="bg-green-100 text-green-800 px-2 py-1 rounded font-medium flex items-center whitespace-nowrap">
                                            <Zap className="w-3 h-3 mr-1" />
                                            {item.expected_impact}
                                        </span>
                                    </div>
                                </div>
                                <div className="text-gray-700 mb-2 text-sm">
                                    <strong>📝 Do this:</strong> {item.instruction}
                                </div>
                                <div className="text-sm text-gray-600 bg-gray-50 rounded p-2">
                                    <strong>💡 Why:</strong> {item.why_it_works}
                                </div>
                            </div>
                        ))}
                    </div>
                </CollapsibleSection>
            )}

            {/* 2. HOOK GENERATOR */}
            {hook_generator && hook_generator.options && hook_generator.options.length > 0 && (
                <CollapsibleSection
                    title="HOOK GENERATOR (Copy-Paste Ready)"
                    icon={Lightbulb}
                    gradient="from-purple-50 to-pink-50"
                    borderColor="border-purple-300"
                    textColor="text-purple-900"
                >
                    <div className="space-y-3">
                        {hook_generator.options.map((option, idx) => (
                            <div key={idx} className="bg-white rounded-lg p-4 shadow-sm hover:shadow-md transition-all">
                                <div className="flex items-start justify-between">
                                    <div className="flex-1">
                                        <div className="font-medium text-gray-900 mb-1 text-sm">
                                            Option {idx + 1}: "{option.text}"
                                        </div>
                                        <div className="text-sm text-gray-600">
                                            ✓ {option.why}
                                        </div>
                                    </div>
                                    <button
                                        onClick={() => copyToClipboard(option.text, `hook-${idx}`)}
                                        className="ml-3 px-3 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors flex items-center text-sm font-medium flex-shrink-0"
                                    >
                                        {copiedItems[`hook-${idx}`] ? (
                                            <>
                                                <CheckCircle className="w-4 h-4 mr-1" />
                                                Copied!
                                            </>
                                        ) : (
                                            <>
                                                <Copy className="w-4 h-4 mr-1" />
                                                Copy
                                            </>
                                        )}
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>

                    {hook_generator.visual_guide && (
                        <div className="bg-white rounded-lg p-4 mt-4 border-2 border-purple-200">
                            <h4 className="font-medium text-purple-800 mb-3 flex items-center text-xs">
                                📹 Visual Hook Guide
                            </h4>
                            <div className="space-y-2 text-sm">
                                <div className="flex items-start">
                                    <span className="font-semibold text-gray-700 w-32 flex-shrink-0">Start frame:</span>
                                    <span className="text-gray-600">{hook_generator.visual_guide.start_frame}</span>
                                </div>
                                <div className="flex items-start">
                                    <span className="font-semibold text-gray-700 w-32 flex-shrink-0">Text overlay:</span>
                                    <span className="text-gray-600">{hook_generator.visual_guide.text_overlay}</span>
                                </div>
                                <div className="flex items-start">
                                    <span className="font-semibold text-gray-700 w-32 flex-shrink-0">Face position:</span>
                                    <span className="text-gray-600">{hook_generator.visual_guide.face_position}</span>
                                </div>
                            </div>
                        </div>
                    )}
                </CollapsibleSection>
            )}

            {/* 3. EDITING BLUEPRINT */}
            {editing_blueprint && Object.keys(editing_blueprint).length > 0 && (
                <CollapsibleSection
                    title="EDITING BLUEPRINT (Step-by-Step)"
                    icon={Edit3}
                    gradient="from-blue-50 to-cyan-50"
                    borderColor="border-blue-300"
                    textColor="text-blue-900"
                >
                    <div className="space-y-3">
                        {editing_blueprint.hook_zone && (
                            <div className="bg-white rounded-lg p-4 border-l-4 border-blue-500">
                                <div className="font-medium text-blue-900 mb-2 flex items-center text-xs">
                                    <span className="bg-blue-100 text-blue-800 px-2 py-1 rounded text-sm mr-2">
                                        {editing_blueprint.hook_zone.timestamp}
                                    </span>
                                    Hook Zone
                                </div>
                                <ul className="space-y-1 text-sm text-gray-700 ml-4">
                                    <li>• {editing_blueprint.hook_zone.shot_description}</li>
                                    <li>• Add text: <span className="font-semibold">"{editing_blueprint.hook_zone.text_to_add}"</span></li>
                                    <li>• Cuts needed: <span className="font-semibold">{editing_blueprint.hook_zone.cuts_needed}</span></li>
                                </ul>
                            </div>
                        )}

                        {editing_blueprint.main_content && (
                            <div className="bg-white rounded-lg p-4 border-l-4 border-cyan-500">
                                <div className="font-medium text-cyan-900 mb-2 flex items-center text-xs">
                                    <span className="bg-cyan-100 text-cyan-800 px-2 py-1 rounded text-sm mr-2">
                                        {editing_blueprint.main_content.timestamp}
                                    </span>
                                    Main Content
                                </div>
                                <ul className="space-y-1 text-sm text-gray-700 ml-4">
                                    <li>• {editing_blueprint.main_content.shot_sequence}</li>
                                    <li>• Add <span className="font-semibold">{editing_blueprint.main_content.cuts_needed} cuts</span> here ({editing_blueprint.main_content.cut_frequency})</li>
                                </ul>
                            </div>
                        )}

                        {editing_blueprint.payoff_cta && (
                            <div className="bg-white rounded-lg p-4 border-l-4 border-indigo-500">
                                <div className="font-medium text-indigo-900 mb-2 flex items-center text-xs">
                                    <span className="bg-indigo-100 text-indigo-800 px-2 py-1 rounded text-sm mr-2">
                                        {editing_blueprint.payoff_cta.timestamp}
                                    </span>
                                    Payoff/CTA
                                </div>
                                <ul className="space-y-1 text-sm text-gray-700 ml-4">
                                    <li>• {editing_blueprint.payoff_cta.shot_description}</li>
                                    <li>• End with: <span className="font-semibold">"{editing_blueprint.payoff_cta.cta_text}"</span></li>
                                </ul>
                            </div>
                        )}

                        <div className="bg-gradient-to-r from-blue-100 to-cyan-100 rounded-lg p-4 text-sm font-medium text-blue-900">
                            <div className="flex items-center justify-between">
                                <span>Total cuts needed:</span>
                                <span className="text-lg font-bold">{editing_blueprint.total_cuts_needed}</span>
                            </div>
                            <div className="flex items-center justify-between mt-1">
                                <span>Current cuts:</span>
                                <span className="text-lg font-bold text-red-600">{editing_blueprint.current_cuts}</span>
                            </div>
                        </div>
                    </div>
                </CollapsibleSection>
            )}

            {/* 4. HASHTAG & CAPTION STRATEGY */}
            {hashtag_caption_strategy && Object.keys(hashtag_caption_strategy).length > 0 && (
                <CollapsibleSection
                    title="HASHTAG & CAPTION STRATEGY"
                    icon={Hash}
                    gradient="from-green-50 to-emerald-50"
                    borderColor="border-green-300"
                    textColor="text-green-900"
                >
                    {hashtag_caption_strategy.optimized_caption && (
                        <div className="bg-white rounded-lg p-4 mb-4 shadow-sm">
                            <div className="flex items-start justify-between mb-3">
                                <h4 className="font-medium text-green-800 text-sm">Your Optimized Caption:</h4>
                                <button
                                    onClick={() => copyToClipboard(hashtag_caption_strategy.optimized_caption, 'caption')}
                                    className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors flex items-center text-sm font-medium flex-shrink-0"
                                >
                                    {copiedItems['caption'] ? (
                                        <>
                                            <CheckCircle className="w-4 h-4 mr-1" />
                                            Copied!
                                        </>
                                    ) : (
                                        <>
                                            <Copy className="w-4 h-4 mr-1" />
                                            Copy Caption
                                        </>
                                    )}
                                </button>
                            </div>
                            <div className="text-gray-700 bg-gradient-to-r from-green-50 to-emerald-50 rounded-lg p-4 border-2 border-green-200">
                                <p className="text-base leading-relaxed">"{hashtag_caption_strategy.optimized_caption}"</p>
                            </div>
                        </div>
                    )}

                    {hashtag_caption_strategy.hashtag_mix && (
                        <div className="bg-white rounded-lg p-4 shadow-sm">
                            <h4 className="font-medium text-green-800 mb-4 text-sm">Your Hashtag Mix:</h4>

                            <div className="space-y-4">
                                {hashtag_caption_strategy.hashtag_mix.primary && (
                                    <div>
                                        <div className="text-sm font-semibold text-gray-700 mb-2 flex items-center">
                                            <span className="bg-green-100 text-green-800 px-2 py-1 rounded mr-2">Primary</span>
                                            Must use these
                                        </div>
                                        <div className="flex flex-wrap gap-2">
                                            {hashtag_caption_strategy.hashtag_mix.primary.map((tag, idx) => (
                                                <span key={idx} className="px-3 py-1.5 bg-green-100 text-green-800 rounded-full text-sm font-medium border-2 border-green-300">
                                                    {tag}
                                                </span>
                                            ))}
                                        </div>
                                    </div>
                                )}

                                {hashtag_caption_strategy.hashtag_mix.trending_boosters && (
                                    <div>
                                        <div className="text-sm font-semibold text-gray-700 mb-2 flex items-center">
                                            <span className="bg-orange-100 text-orange-800 px-2 py-1 rounded mr-2">Trending</span>
                                            Add 2-3 of these
                                        </div>
                                        <div className="flex flex-wrap gap-2">
                                            {hashtag_caption_strategy.hashtag_mix.trending_boosters.map((tag, idx) => (
                                                <span key={idx} className="px-3 py-1.5 bg-orange-100 text-orange-800 rounded-full text-sm font-medium border-2 border-orange-300">
                                                    {tag}
                                                </span>
                                            ))}
                                        </div>
                                    </div>
                                )}

                                {hashtag_caption_strategy.hashtag_mix.avoid && (
                                    <div>
                                        <div className="text-sm font-semibold text-gray-700 mb-2 flex items-center">
                                            <span className="bg-red-100 text-red-800 px-2 py-1 rounded mr-2">Avoid</span>
                                            Oversaturated tags
                                        </div>
                                        <div className="flex flex-wrap gap-2">
                                            {hashtag_caption_strategy.hashtag_mix.avoid.map((tag, idx) => (
                                                <span key={idx} className="px-3 py-1.5 bg-red-100 text-red-800 rounded-full text-sm font-medium line-through opacity-60">
                                                    {tag}
                                                </span>
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>

                            <button
                                onClick={() => {
                                    const allHashtags = [
                                        ...(hashtag_caption_strategy.hashtag_mix.primary || []),
                                        ...(hashtag_caption_strategy.hashtag_mix.trending_boosters || [])
                                    ].join(' ');
                                    copyToClipboard(allHashtags, 'hashtags');
                                }}
                                className="mt-4 w-full px-4 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors flex items-center justify-center font-semibold text-base shadow-md hover:shadow-lg"
                            >
                                {copiedItems['hashtags'] ? (
                                    <>
                                        <CheckCircle className="w-5 h-5 mr-2" />
                                        Copied All Hashtags!
                                    </>
                                ) : (
                                    <>
                                        <Copy className="w-5 h-5 mr-2" />
                                        Copy All Hashtags
                                    </>
                                )}
                            </button>
                        </div>
                    )}

                    {hashtag_caption_strategy.why_this_works && (
                        <div className="text-sm text-green-800 bg-white rounded-lg p-4 mt-4 border-2 border-green-200">
                            <strong className="block mb-1">💡 Why this combo works:</strong>
                            <p className="text-gray-700">{hashtag_caption_strategy.why_this_works}</p>
                        </div>
                    )}
                </CollapsibleSection>
            )}

            {/* 5. WHAT'S WORKING RIGHT NOW */}
            {whats_working_now && Object.keys(whats_working_now).length > 0 && (
                <CollapsibleSection
                    title="WHAT'S WORKING RIGHT NOW"
                    icon={TrendingUp}
                    gradient="from-yellow-50 to-amber-50"
                    borderColor="border-yellow-300"
                    textColor="text-yellow-900"
                >
                    {whats_working_now.viral_pattern && (
                        <div className="bg-white rounded-lg p-4 mb-4 shadow-sm border-l-4 border-yellow-500">
                            <h4 className="font-medium text-yellow-800 mb-2 flex items-center text-xs">
                                <span className="text-2xl mr-2">🎯</span>
                                Viral Pattern Detected:
                            </h4>
                            <p className="text-gray-700 text-base">{whats_working_now.viral_pattern}</p>
                        </div>
                    )}

                    {whats_working_now.steal_worthy_examples && whats_working_now.steal_worthy_examples.length > 0 && (
                        <div className="space-y-3">
                            <h4 className="font-medium text-yellow-800 text-sm">Videos You Should Study:</h4>
                            {whats_working_now.steal_worthy_examples.map((example, idx) => (
                                <div key={idx} className="bg-white rounded-lg p-4 shadow-sm hover:shadow-md transition-shadow">
                                    <div className="font-semibold text-gray-900 mb-2 flex items-start">
                                        <span className="bg-yellow-500 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm mr-2 flex-shrink-0 mt-0.5">
                                            {idx + 1}
                                        </span>
                                        <span>{example.description}</span>
                                    </div>
                                    <div className="text-sm text-gray-600 mb-2 ml-8">
                                        <strong>Why it worked:</strong> {example.why_it_worked}
                                    </div>
                                    <div className="text-sm text-yellow-800 bg-yellow-50 rounded p-3 ml-8 border-l-2 border-yellow-400">
                                        <strong>✨ Apply to yours:</strong> {example.apply_to_yours}
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </CollapsibleSection>
            )}

            {/* 6. SCORE PROJECTION */}
            {score_projection && Object.keys(score_projection).length > 0 && (
                <CollapsibleSection
                    title="SCORE PROJECTION"
                    icon={Award}
                    gradient="from-indigo-50 to-purple-50"
                    borderColor="border-indigo-300"
                    textColor="text-indigo-900"
                >
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                        <div className="bg-white rounded-lg p-6 shadow-md text-center border-2 border-red-200">
                            <div className="text-sm text-gray-600 mb-2 font-medium">Current Score</div>
                            <div className="text-5xl font-bold text-red-600 mb-1">
                                {score_projection.current_score}
                            </div>
                            <div className="text-gray-500 text-sm">out of 100</div>
                        </div>
                        <div className="bg-white rounded-lg p-6 shadow-md text-center border-2 border-green-200">
                            <div className="text-sm text-gray-600 mb-2 font-medium">After All Fixes</div>
                            <div className="text-5xl font-bold text-green-600 mb-1">
                                {score_projection.if_fix_all}
                            </div>
                            <div className="text-gray-500 text-sm">out of 100</div>
                        </div>
                    </div>

                    <div className="bg-white rounded-lg p-5 mb-4 shadow-sm">
                        <h4 className="font-medium text-indigo-800 mb-4 text-sm">Incremental Improvements:</h4>
                        <div className="space-y-3">
                            <div className="flex items-center justify-between p-3 bg-indigo-50 rounded-lg">
                                <div>
                                    <div className="font-medium text-gray-900">Hook + Face</div>
                                    <div className="text-xs text-gray-600">5 minutes</div>
                                </div>
                                <div className="text-right">
                                    <div className="font-bold text-indigo-600 text-lg">→ {score_projection.if_fix_hook_face}</div>
                                    <div className="text-xs text-gray-600">+{score_projection.if_fix_hook_face - score_projection.current_score} points</div>
                                </div>
                            </div>
                            <div className="flex items-center justify-between p-3 bg-indigo-50 rounded-lg">
                                <div>
                                    <div className="font-medium text-gray-900">Pacing + Cuts</div>
                                    <div className="text-xs text-gray-600">15 minutes</div>
                                </div>
                                <div className="text-right">
                                    <div className="font-bold text-indigo-600 text-lg">→ {score_projection.if_fix_pacing}</div>
                                    <div className="text-xs text-gray-600">+{score_projection.if_fix_pacing - score_projection.current_score} points</div>
                                </div>
                            </div>
                            <div className="flex items-center justify-between p-3 bg-green-50 rounded-lg border-2 border-green-300">
                                <div>
                                    <div className="font-bold text-gray-900">All Recommendations</div>
                                    <div className="text-xs text-gray-600">30 minutes total</div>
                                </div>
                                <div className="text-right">
                                    <div className="font-bold text-green-600 text-xl">→ {score_projection.if_fix_all}</div>
                                    <div className="text-xs text-green-700 font-medium">+{score_projection.if_fix_all - score_projection.current_score} points!</div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div className="bg-gradient-to-r from-indigo-100 to-purple-100 rounded-lg p-5 shadow-sm">
                        <h4 className="font-medium text-indigo-900 mb-3 text-sm">📈 Reach Projection:</h4>
                        <div className="space-y-2">
                            <div className="flex items-center justify-between p-2 bg-white/60 rounded">
                                <span className="text-gray-700 font-medium">Current reach:</span>
                                <span className="font-bold text-red-600">{score_projection.current_reach}</span>
                            </div>
                            <div className="flex items-center justify-between p-2 bg-white/60 rounded">
                                <span className="text-gray-700 font-medium">After fixes:</span>
                                <span className="font-bold text-green-600">{score_projection.after_fixes}</span>
                            </div>
                            <div className="flex items-center justify-between p-2 bg-white/60 rounded">
                                <span className="text-gray-700 font-medium">Viral threshold (70+):</span>
                                <span className="font-bold text-purple-600">{score_projection.viral_threshold}</span>
                            </div>
                        </div>
                    </div>
                </CollapsibleSection>
            )}

            {/* 7. 5-MINUTE QUICK WINS */}
            {quick_wins_5min && quick_wins_5min.length > 0 && (
                <CollapsibleSection
                    title="5-MINUTE QUICK WINS"
                    icon={Zap}
                    gradient="from-pink-50 to-rose-50"
                    borderColor="border-pink-300"
                    textColor="text-pink-900"
                    defaultOpen={true}
                >
                    <div className="bg-white rounded-lg p-4 shadow-sm">
                        <p className="text-sm text-pink-800 font-semibold mb-4 text-center bg-pink-100 rounded-lg p-3">
                            🚀 Do These Right Now (Each Takes &lt;5 Minutes)
                        </p>
                        <div className="space-y-3">
                            {quick_wins_5min.map((win, idx) => (
                                <div key={idx} className="flex items-start gap-3 p-4 bg-gradient-to-r from-pink-50 to-rose-50 rounded-lg border-2 border-pink-200 hover:border-pink-300 transition-colors">
                                    <div className="flex-shrink-0 w-10 h-10 bg-gradient-to-br from-pink-500 to-rose-500 text-white rounded-full flex items-center justify-center font-bold text-lg shadow-md">
                                        {idx + 1}
                                    </div>
                                    <div className="flex-1">
                                        <div className="text-gray-900 font-semibold mb-2">{win.action}</div>
                                        <div className="flex gap-2">
                                            <span className="text-xs bg-blue-100 text-blue-800 px-3 py-1 rounded-full font-medium">
                                                ⏱️ {win.time}
                                            </span>
                                            <span className="text-xs bg-green-100 text-green-800 px-3 py-1 rounded-full font-medium">
                                                ⚡ {win.impact}
                                            </span>
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                    <div className="text-center mt-4 p-4 bg-gradient-to-r from-pink-100 to-rose-100 rounded-lg border-2 border-pink-300">
                        <div className="text-lg font-bold text-pink-900">
                            Expected Combined Impact:
                            <span className="text-2xl ml-2 text-pink-600">
                                +{quick_wins_5min.reduce((sum, win) => {
                                    const match = win.impact.match(/\+(\d+)/);
                                    return sum + (match ? parseInt(match[1]) : 0);
                                }, 0)} points
                            </span>
                        </div>
                        <div className="text-sm text-pink-700 mt-1">in less than 30 minutes total!</div>
                    </div>
                </CollapsibleSection>
            )}
        </div>
    );
}
