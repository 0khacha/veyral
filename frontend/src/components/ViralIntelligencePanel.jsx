import React from 'react';
import { TrendingUp, CheckCircle, AlertCircle, Zap } from 'lucide-react';

export default function ViralIntelligencePanel({ viralData }) {
    if (!viralData || viralData.error) {
        return (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mt-6">
                <p className="text-yellow-800">
                    {viralData?.error || 'No viral intelligence available for this category yet.'}
                </p>
                <p className="text-sm text-yellow-600 mt-2">
                    {viralData?.suggestion || 'Be the first to contribute viral data for this category!'}
                </p>
            </div>
        );
    }

    const { benchmarks, gaps, advantages, overall_match_score } = viralData;

    return (
        <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-lg p-6 mt-6">
            {/* Header */}
            <div className="flex items-center justify-between mb-4">
                <h3 className="text-2xl font-bold text-purple-900 flex items-center">
                    <TrendingUp className="mr-2 w-7 h-7" />
                    🔥 Viral Intelligence
                </h3>
                <div className="text-right">
                    <div className="text-3xl font-bold text-purple-600">
                        {overall_match_score}%
                    </div>
                    <div className="text-xs text-gray-600">Match Score</div>
                </div>
            </div>

            {/* Data Source Info */}
            <div className="text-sm text-gray-600 mb-4 bg-white/50 rounded p-2">
                📊 Based on {benchmarks.total_videos_analyzed} successful videos
                {benchmarks.manually_curated_count > 0 && ` (${benchmarks.manually_curated_count} curated)`}
                {benchmarks.user_contributed_count > 0 && ` + ${benchmarks.user_contributed_count} from our community`}
            </div>

            {/* Benchmarks Grid */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-6">
                <div className="bg-white rounded-lg p-4 shadow-sm">
                    <div className="text-xs text-gray-500 mb-1">Viral Avg Pacing</div>
                    <div className="text-2xl font-bold text-purple-600">
                        {benchmarks.avg_cuts_per_sec.toFixed(1)} <span className="text-sm">CPS</span>
                    </div>
                </div>

                <div className="bg-white rounded-lg p-4 shadow-sm">
                    <div className="text-xs text-gray-500 mb-1">Optimal Duration</div>
                    <div className="text-2xl font-bold text-purple-600">
                        {benchmarks.optimal_duration.toFixed(0)}<span className="text-sm">s</span>
                    </div>
                </div>

                <div className="bg-white rounded-lg p-4 shadow-sm">
                    <div className="text-xs text-gray-500 mb-1">Face in Hook</div>
                    <div className="text-2xl font-bold text-purple-600">
                        {benchmarks.face_in_hook_pct.toFixed(0)}<span className="text-sm">%</span>
                    </div>
                </div>
            </div>

            {/* Top Hook Types */}
            {benchmarks.top_hook_types && benchmarks.top_hook_types.length > 0 && (
                <div className="bg-white rounded-lg p-4 mb-4">
                    <div className="text-sm font-semibold text-gray-700 mb-2">
                        🎣 Top Hook Types Right Now:
                    </div>
                    <div className="flex flex-wrap gap-2">
                        {benchmarks.top_hook_types.map((hook, idx) => (
                            <span
                                key={idx}
                                className="px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-sm font-medium"
                            >
                                {hook.type.replace('_', ' ')} ({hook.percentage}%)
                            </span>
                        ))}
                    </div>
                </div>
            )}

            {/* Trending Topics - NEW! */}
            {benchmarks.trending_topics && benchmarks.trending_topics.length > 0 && (
                <div className="bg-gradient-to-r from-orange-50 to-red-50 rounded-lg p-4 mb-4 border-2 border-orange-200">
                    <div className="text-sm font-bold text-orange-900 mb-3 flex items-center">
                        🔥 TRENDING TOPICS THIS WEEK
                        <span className="ml-2 text-xs bg-orange-200 text-orange-800 px-2 py-1 rounded-full">
                            Real YouTube Data
                        </span>
                    </div>
                    <div className="flex flex-wrap gap-2 mb-3">
                        {benchmarks.trending_topics.slice(0, 10).map((topic, idx) => (
                            <span
                                key={idx}
                                className="px-3 py-1.5 bg-white border-2 border-orange-300 text-orange-900 rounded-lg text-sm font-semibold shadow-sm hover:shadow-md transition-shadow"
                                title={`Appears in ${topic.count} videos (${topic.percentage}%)`}
                            >
                                {topic.topic}
                                <span className="ml-1.5 text-xs text-orange-600">
                                    ({topic.count})
                                </span>
                            </span>
                        ))}
                    </div>
                    <div className="text-xs text-orange-700 bg-white/60 rounded p-2">
                        💡 <strong>Pro Tip:</strong> Videos featuring these topics are getting millions of views right now.
                        Consider creating content around these trending keywords!
                    </div>
                </div>
            )}

            {/* Advantages */}
            {advantages.length > 0 && (
                <div className="mb-4">
                    <h4 className="font-semibold text-green-900 mb-2 flex items-center">
                        <CheckCircle className="mr-2 w-5 h-5" />
                        ✅ What You're Doing Right
                    </h4>
                    {advantages.map((adv, idx) => (
                        <div
                            key={idx}
                            className="bg-green-50 border-l-4 border-green-500 p-3 mb-2 rounded"
                        >
                            <div className="font-medium text-green-900">{adv.metric}</div>
                            <div className="text-sm text-green-700">{adv.strength}</div>
                        </div>
                    ))}
                </div>
            )}

            {/* Gaps */}
            {gaps.length > 0 && (
                <div>
                    <h4 className="font-semibold text-orange-900 mb-2 flex items-center">
                        <AlertCircle className="mr-2 w-5 h-5" />
                        ⚠️ Opportunities for Improvement
                    </h4>
                    {gaps.map((gap, idx) => (
                        <div
                            key={idx}
                            className={`border-l-4 p-3 mb-2 rounded ${gap.priority === 'high'
                                ? 'bg-red-50 border-red-500'
                                : gap.priority === 'medium'
                                    ? 'bg-orange-50 border-orange-500'
                                    : 'bg-yellow-50 border-yellow-500'
                                }`}
                        >
                            <div className="flex items-center justify-between mb-1">
                                <div className="font-medium text-gray-900">{gap.metric}</div>
                                <span
                                    className={`text-xs px-2 py-1 rounded font-medium ${gap.priority === 'high'
                                        ? 'bg-red-100 text-red-800'
                                        : gap.priority === 'medium'
                                            ? 'bg-orange-100 text-orange-800'
                                            : 'bg-yellow-100 text-yellow-800'
                                        }`}
                                >
                                    {gap.priority}
                                </span>
                            </div>
                            <div className="text-sm text-gray-700 mb-1">{gap.issue}</div>
                            <div className="text-sm font-medium text-gray-900 flex items-center">
                                <Zap className="w-3 h-3 mr-1" />
                                {gap.recommendation}
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
