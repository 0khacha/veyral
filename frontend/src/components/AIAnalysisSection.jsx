import React, { useState, useEffect } from 'react';
import { Sparkles, MessageCircle, Star, RefreshCw } from 'lucide-react';
import { analysisAPI } from '../services/api';

export default function AIAnalysisSection({
    analysisId,
    aiInsights,
    creditsRemaining,
    onRequestAI,
    onRefresh
}) {
    const [chatOpen, setChatOpen] = useState(false);
    const [question, setQuestion] = useState('');
    const [chatHistory, setChatHistory] = useState([]);
    const [isAsking, setIsAsking] = useState(false);
    const [elapsedTime, setElapsedTime] = useState(0);

    // Log status changes for debugging
    useEffect(() => {
        console.log('🔍 AIAnalysisSection - aiInsights status:', aiInsights?.status);
        console.log('🔍 AIAnalysisSection - Full aiInsights:', aiInsights);
    }, [aiInsights]);

    async function handleAskQuestion() {
        if (!question.trim() || isAsking) return;

        const userQuestion = question;
        setQuestion('');
        setChatHistory([...chatHistory, { role: 'user', content: userQuestion }]);
        setIsAsking(true);

        try {
            const response = await analysisAPI.chat(analysisId, userQuestion);

            setChatHistory(prev => [
                ...prev,
                { role: 'assistant', content: response.data.answer }
            ]);
        } catch (error) {
            console.error("Chat error:", error);
            setChatHistory(prev => [
                ...prev,
                { role: 'assistant', content: 'Sorry, I encountered an error. Please try again.' }
            ]);
        } finally {
            setIsAsking(false);
        }
    }

    // Track elapsed time during processing
    useEffect(() => {
        if (aiInsights?.status === 'processing') {
            console.log('⏱️ Starting elapsed time counter for processing status');
            const startTime = Date.now();
            const interval = setInterval(() => {
                const elapsed = Math.floor((Date.now() - startTime) / 1000);
                setElapsedTime(elapsed);
            }, 1000);
            return () => clearInterval(interval);
        } else {
            console.log('⏹️ Stopping elapsed time counter - Status is:', aiInsights?.status);
            setElapsedTime(0);
        }
    }, [aiInsights?.status]);

    // Not requested yet - show request button
    if (!aiInsights || aiInsights.status === 'available') {
        console.log('💡 Showing Request AI button - status:', aiInsights?.status);
        return (
            <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg p-8 text-center mt-6">
                <Sparkles className="w-12 h-12 mx-auto text-indigo-600 mb-4" />
                <h3 className="text-2xl font-bold text-gray-900 mb-2">
                    🤖 Get AI-Powered Coaching
                </h3>
                <p className="text-gray-600 mb-4 max-w-2xl mx-auto">
                    Let Gemini AI analyze your video's storytelling, emotional impact, and content quality.
                    Get personalized, actionable recommendations that go beyond just metrics.
                </p>
                <div className="text-sm text-gray-500 mb-4">
                    ✨ Uses Gemini 2.5 Flash • 🆓 100% Free API
                </div>
                <button
                    onClick={onRequestAI}
                    className="bg-indigo-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-indigo-700 transition"
                >
                    Request AI Analysis (1 credit)
                </button>
                <div className="text-sm text-gray-600 mt-3">
                    {creditsRemaining} credits remaining this month
                </div>
            </div>
        );
    }

    // Processing
    if (aiInsights.status === 'processing') {
        return (
            <div className="bg-blue-50 rounded-lg p-6 text-center mt-6">
                <div className="animate-spin w-8 h-8 border-4 border-indigo-600 border-t-transparent rounded-full mx-auto mb-3"></div>
                <p className="text-gray-700 font-medium">AI is analyzing your video...</p>
                <p className="text-sm text-gray-600 mt-1">This usually takes 30-60 seconds</p>
                <p className="text-xs text-gray-500 mt-2">Elapsed: {elapsedTime}s</p>
                {elapsedTime > 60 && (
                    <button
                        onClick={onRefresh}
                        className="mt-3 text-indigo-600 hover:text-indigo-800 text-sm flex items-center gap-1 mx-auto"
                    >
                        <RefreshCw className="w-4 h-4" />
                        Refresh Status
                    </button>
                )}
            </div>
        );
    }

    // Error state - comprehensive error handling
    if (aiInsights.status === 'error' || aiInsights.error_message) {
        const errorMessage = aiInsights.error_message || aiInsights.error || 'An error occurred during analysis. Please try again.';
        
        return (
            <div className="bg-red-50 border-2 border-red-200 rounded-lg p-6 mt-6">
                <h3 className="text-xl font-bold text-red-800 mb-3">
                    ❌ AI Analysis Failed
                </h3>
                <div className="bg-white rounded-lg p-4 mb-4">
                    <p className="text-sm text-gray-700 font-medium mb-2">Error Details:</p>
                    <p className="text-sm text-red-700">{errorMessage}</p>
                </div>
                
                <div className="bg-yellow-50 border border-yellow-200 rounded p-3 mb-4">
                    <p className="text-sm text-yellow-800 font-medium mb-2">💡 Solutions:</p>
                    <ul className="text-sm text-yellow-700 space-y-1 list-disc list-inside">
                        <li><strong>Wait 60 seconds</strong> - Gemini API rate limit (15/min)</li>
                        <li>Try a smaller video (under 10MB)</li>
                        <li>Check API key is valid</li>
                    </ul>
                </div>
                
                <button
                    onClick={onRequestAI}
                    className="bg-indigo-600 text-white px-6 py-3 rounded-lg hover:bg-indigo-700 transition font-semibold w-full"
                >
                    ♻️ Retry Analysis
                </button>
            </div>
        );
    }

    // Ready - show full insights
    if (aiInsights.status === 'ready' && aiInsights.semantic_analysis) {
        console.log('✅ Showing AI insights');
        return (
            <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg p-6 mt-6">
                <h3 className="text-2xl font-bold text-indigo-900 mb-4 flex items-center">
                    <Sparkles className="mr-2" />
                    🤖 AI Coach Insights
                </h3>

                {aiInsights.viral_potential && (
                    <div className={`inline-block px-4 py-2 rounded-full mb-4 font-semibold ${
                        aiInsights.viral_potential === 'high' ? 'bg-green-100 text-green-800' :
                        aiInsights.viral_potential === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                        'bg-gray-100 text-gray-800'
                    }`}>
                        🎯 Viral Potential: {aiInsights.viral_potential.toUpperCase()}
                    </div>
                )}

                <div className="bg-white rounded-lg p-4 mb-4">
                    <h4 className="font-semibold text-gray-900 mb-2">📖 Content Analysis</h4>
                    <p className="text-gray-700">{aiInsights.semantic_analysis}</p>
                </div>

                {aiInsights.hook_evaluation && (
                    <div className="bg-white rounded-lg p-4 mb-4">
                        <div className="flex items-center justify-between mb-3">
                            <h4 className="font-semibold text-gray-900">🎣 Hook Quality</h4>
                            <div className="flex items-center">
                                <Star className="w-5 h-5 text-yellow-500 mr-1" />
                                <span className="text-2xl font-bold text-indigo-600">
                                    {aiInsights.hook_evaluation.score || 0}/100
                                </span>
                            </div>
                        </div>

                        {aiInsights.hook_evaluation.specific_feedback && (
                            <p className="text-sm text-gray-700 mb-3 italic">
                                "{aiInsights.hook_evaluation.specific_feedback}"
                            </p>
                        )}

                        {aiInsights.hook_evaluation.strengths?.length > 0 && (
                            <div className="mb-2">
                                <div className="text-sm font-medium text-green-700 mb-1">✅ Strengths:</div>
                                <ul className="list-disc list-inside text-sm text-gray-700 space-y-1">
                                    {aiInsights.hook_evaluation.strengths.map((s, i) => <li key={i}>{s}</li>)}
                                </ul>
                            </div>
                        )}

                        {aiInsights.hook_evaluation.weaknesses?.length > 0 && (
                            <div>
                                <div className="text-sm font-medium text-orange-700 mb-1">⚠️ Areas to Improve:</div>
                                <ul className="list-disc list-inside text-sm text-gray-700 space-y-1">
                                    {aiInsights.hook_evaluation.weaknesses.map((w, i) => <li key={i}>{w}</li>)}
                                </ul>
                            </div>
                        )}
                    </div>
                )}

                <div className="grid grid-cols-2 gap-3 mb-4">
                    <div className="bg-white rounded-lg p-3 text-center">
                        <div className="text-xs text-gray-500">Storytelling</div>
                        <div className="text-xl font-bold text-indigo-600">{aiInsights.storytelling_score || 0}/100</div>
                    </div>
                    <div className="bg-white rounded-lg p-3 text-center">
                        <div className="text-xs text-gray-500">Content Quality</div>
                        <div className="text-xl font-bold text-indigo-600">{aiInsights.content_quality_score || 0}/100</div>
                    </div>
                </div>

                {aiInsights.emotional_impact && (
                    <div className="bg-white rounded-lg p-4 mb-4">
                        <h4 className="font-semibold text-gray-900 mb-2">💭 Emotional Impact</h4>
                        <p className="text-gray-700 text-sm">{aiInsights.emotional_impact}</p>
                    </div>
                )}

                {aiInsights.recommendations?.length > 0 && (
                    <div className="bg-white rounded-lg p-4 mb-4">
                        <h4 className="font-semibold text-gray-900 mb-3">💡 AI Recommendations</h4>
                        <div className="space-y-3">
                            {aiInsights.recommendations.map((rec, i) => (
                                <div key={i} className={`p-3 rounded border-l-4 ${
                                    rec.priority === 'high' ? 'border-red-500 bg-red-50' :
                                    rec.priority === 'medium' ? 'border-yellow-500 bg-yellow-50' :
                                    'border-blue-500 bg-blue-50'
                                }`}>
                                    <div className="flex items-center justify-between mb-1">
                                        <span className="font-medium text-gray-900 text-sm">{rec.category}</span>
                                        <span className={`text-xs px-2 py-1 rounded font-medium ${
                                            rec.priority === 'high' ? 'bg-red-200 text-red-800' :
                                            rec.priority === 'medium' ? 'bg-yellow-200 text-yellow-800' :
                                            'bg-blue-200 text-blue-800'
                                        }`}>{rec.priority}</span>
                                    </div>
                                    <p className="text-sm text-gray-700 mb-1">{rec.suggestion}</p>
                                    {rec.example && <p className="text-xs text-gray-600 italic mt-1">💡 {rec.example}</p>}
                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {aiInsights.trend_alignment && (
                    <div className="bg-white rounded-lg p-4 mb-4">
                        <h4 className="font-semibold text-gray-900 mb-2">📈 Trend Alignment</h4>
                        <p className="text-gray-700 text-sm">{aiInsights.trend_alignment}</p>
                    </div>
                )}
            </div>
        );
    }

    // Default fallback
    return (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6 text-center mt-6">
            <p className="text-yellow-800 font-medium">⚠️ Loading AI Insights...</p>
            <button onClick={onRefresh} className="mt-4 text-yellow-600 hover:text-yellow-800 text-sm">
                <RefreshCw className="w-4 h-4 inline mr-1" />
                Refresh
            </button>
        </div>
    );
}
