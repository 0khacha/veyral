import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { videosAPI, analysisAPI } from '../services/api';
import { ArrowLeft, TrendingUp, Zap, MessageSquare, Lightbulb } from 'lucide-react';
import ScoreCard from '../components/ScoreCard';
import ViralIntelligencePanel from '../components/ViralIntelligencePanel';
import ActionableIntelligencePanel from '../components/ActionableIntelligencePanel';
import AIAnalysisSection from '../components/AIAnalysisSection';


export default function VideoAnalysis() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [video, setVideo] = useState(null);
    const [analysis, setAnalysis] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchVideoAndAnalysis();
    }, [id]);

    // Poll for AI analysis status updates
    useEffect(() => {
        if (analysis?.ai_insights?.status === 'processing') {
            console.log('🔄 AI analysis in progress, polling for updates...');
            const interval = setInterval(() => {
                console.log('📊 Polling analysis status...');
                fetchVideoAndAnalysis();
            }, 5000); // Poll every 5 seconds

            return () => clearInterval(interval);
        } else if (analysis?.ai_insights?.status === 'ready') {
            console.log('✅ AI analysis COMPLETED! Status is ready. Polling stopped.');
        } else if (analysis?.ai_insights?.status === 'error') {
            console.log('❌ AI analysis FAILED! Status is error. Polling stopped.');
        }
    }, [analysis?.ai_insights?.status]);

    const fetchVideoAndAnalysis = async () => {
        try {
            const videoResponse = await videosAPI.get(id);
            setVideo(videoResponse.data);

            if (videoResponse.data.analysis) {
                // Fetch full analysis details including viral intelligence and AI insights
                try {
                    const analysisResponse = await analysisAPI.get(videoResponse.data.analysis.id);
                    console.log('Got detailed analysis with AI insights:', analysisResponse.data);
                    console.log('🔍 AI Insights status:', analysisResponse.data?.ai_insights?.status);

                    // Check if analysis is complete
                    if (analysisResponse.data?.ai_insights?.status === 'ready' || analysisResponse.data?.ai_insights?.status === 'error') {
                        console.log('✅ Analysis READY! Stopping polling.');
                    }

                    setAnalysis(analysisResponse.data);
                } catch (err) {
                    console.error("Failed to fetch detailed analysis", err);
                    // Fallback to basic analysis from video response
                    console.log('Falling back to video response analysis');
                    setAnalysis(videoResponse.data.analysis);
                }
            }
        } catch (error) {
            console.error('Failed to fetch video:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleRequestAI = async () => {
        if (!analysis) return;
        try {
            console.log('Requesting AI analysis for analysis ID:', analysis.id);
            const requestResponse = await analysisAPI.requestAI(analysis.id);
            console.log('AI request response:', requestResponse.data);

            // Optimistic update: Show processing immediately
            setAnalysis(prev => ({
                ...prev,
                ai_insights: {
                    status: 'processing',
                    message: 'Starting analysis...'
                }
            }));

            // Then fetch to sync with backend
            await new Promise(resolve => setTimeout(resolve, 1000)); // Small delay
            const response = await analysisAPI.get(analysis.id);
            setAnalysis(response.data);
        } catch (error) {
            console.error('Request AI failed:', error);
            alert("Failed to request AI analysis. Please check your credits. Error: " + error.message);
        }
    };

    const handleRefresh = async () => {
        console.log('Manual refresh clicked');
        try {
            const response = await analysisAPI.get(analysis.id);
            console.log('Refreshed analysis status:', response.data?.ai_insights?.status);
            setAnalysis(response.data);
        } catch (error) {
            console.error('Refresh failed:', error);
            alert("Failed to refresh status. Error: " + error.message);
        }
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-gray-50 flex items-center justify-center">
                <div className="text-xl">Loading analysis...</div>
            </div>
        );
    }

    if (!video || !analysis) {
        return (
            <div className="min-h-screen bg-gray-50 flex items-center justify-center">
                <div className="text-xl text-gray-600">Analysis not available</div>
            </div>
        );
    }

    const getScoreColor = (score) => {
        if (score >= 80) return 'text-green-600';
        if (score >= 60) return 'text-yellow-600';
        return 'text-red-600';
    };

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Header */}
            <div className="bg-white shadow-sm">
                <div className="max-w-7xl mx-auto px-6 py-4">
                    <button
                        onClick={() => navigate('/dashboard')}
                        className="flex items-center gap-2 text-gray-600 hover:text-gray-800 transition"
                    >
                        <ArrowLeft className="w-5 h-5" />
                        Back to Dashboard
                    </button>
                </div>
            </div>

            <div className="max-w-7xl mx-auto px-6 py-8">
                {/* Video Info */}
                <div className="bg-white rounded-xl shadow-sm p-8 mb-8">
                    <h1 className="text-3xl font-bold mb-2 text-gray-900">{video.filename}</h1>
                    <p className="text-gray-600">
                        Analyzed on {new Date(analysis.created_at).toLocaleString()}
                    </p>

                    {/* Secure Video Player */}
                    <div className="mt-6 bg-black rounded-lg overflow-hidden aspect-video max-w-2xl mx-auto shadow-lg">
                        <video
                            controls
                            className="w-full h-full"
                            src={videosAPI.getStreamUrl(video.id)}
                            poster={null} // Could add thumbnail endpoint later
                        >
                            Your browser does not support the video tag.
                        </video>
                    </div>
                </div>

                {/* Overall Score */}
                <div className="bg-gradient-to-r from-purple-600 to-pink-600 rounded-xl shadow-lg p-8 mb-8 text-white">
                    <div className="flex items-center justify-between">
                        <div>
                            <h2 className="text-2xl font-bold mb-2">Overall Viral Score</h2>
                            <p className="text-lg opacity-90">{analysis.viral_prediction}</p>
                        </div>
                        <div className="text-6xl font-bold">
                            {isNaN(analysis.overall_score) ? 0 : Math.round(analysis.overall_score)}/100
                        </div>
                    </div>
                </div>

                {/* Score Breakdown */}
                <div className="grid md:grid-cols-3 gap-6 mb-8">
                    <ScoreCard
                        title="Hook Score"
                        score={analysis.hook_score}
                        icon={<TrendingUp className="w-8 h-8" />}
                        description="First 3 seconds analysis"
                    />
                    <ScoreCard
                        title="Pacing Score"
                        score={analysis.pacing_score}
                        icon={<Zap className="w-8 h-8" />}
                        description="Cuts and retention"
                    />
                    <ScoreCard
                        title="Caption Score"
                        score={analysis.caption_score}
                        icon={<MessageSquare className="w-8 h-8" />}
                        description="Text and hashtags"
                    />
                </div>

                {/* Recommendations */}
                <div className="bg-gradient-to-br from-yellow-50 to-amber-50 rounded-xl shadow-lg p-6 border-2 border-yellow-200">
                    <div className="flex items-center gap-2 mb-4">
                        <Lightbulb className="w-5 h-5 text-yellow-600" />
                        <h2 className="text-lg font-bold text-yellow-900">Quick Improvements</h2>
                    </div>

                    <div className="space-y-3">
                        {analysis.recommendations.map((rec, index) => {
                            // Handle both old string format and new object format
                            const isObject = typeof rec === 'object';
                            const priority = isObject ? rec.priority : 'medium';
                            const text = isObject ? (rec.suggestion || rec.issue) : rec;
                            const category = isObject ? rec.category : '';
                            const impact = isObject ? rec.expected_impact : '';

                            const priorityConfig = {
                                high: {
                                    bg: 'from-red-50 to-orange-50',
                                    border: 'border-red-400',
                                    badge: 'bg-red-500 text-white',
                                    icon: '🔥',
                                    label: 'HIGH PRIORITY'
                                },
                                medium: {
                                    bg: 'from-yellow-50 to-amber-50',
                                    border: 'border-yellow-400',
                                    badge: 'bg-yellow-500 text-white',
                                    icon: '⚡',
                                    label: 'MEDIUM'
                                },
                                low: {
                                    bg: 'from-blue-50 to-cyan-50',
                                    border: 'border-blue-400',
                                    badge: 'bg-blue-500 text-white',
                                    icon: '💡',
                                    label: 'NICE TO HAVE'
                                }
                            };

                            const config = priorityConfig[priority] || priorityConfig.medium;

                            return (
                                <div
                                    key={index}
                                    className={`bg-gradient-to-r ${config.bg} border-l-4 ${config.border} p-4 rounded-lg shadow-sm hover:shadow-md transition-all`}
                                >
                                    <div className="flex items-start gap-4">
                                        <div className="flex-shrink-0 w-8 h-8 bg-white rounded-full flex items-center justify-center text-xl shadow-sm">
                                            {config.icon}
                                        </div>
                                        <div className="flex-1">
                                            <div className="flex items-center gap-2 mb-2">
                                                <span className={`px-3 py-1 rounded-full text-xs font-bold ${config.badge} shadow-sm`}>
                                                    {config.label}
                                                </span>
                                                {isObject && category && (
                                                    <span className="px-3 py-1 rounded-full text-xs font-semibold bg-white text-gray-700 border border-gray-300">
                                                        {category.toUpperCase()}
                                                    </span>
                                                )}
                                            </div>
                                            <p className="text-gray-900 font-medium text-sm mb-2 leading-relaxed">
                                                {text}
                                            </p>
                                            {isObject && impact && (
                                                <div className="bg-white/70 rounded-lg p-2 border border-gray-200">
                                                    <p className="text-sm text-gray-700">
                                                        <span className="font-semibold text-green-700">✓ Expected Impact:</span> {impact}
                                                    </p>
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            );
                        })}
                    </div>

                    {/* Summary footer */}
                    <div className="mt-6 bg-white rounded-lg p-4 border-2 border-yellow-300">
                        <div className="flex items-center justify-between">
                            <div className="flex items-center gap-2">
                                <span className="text-2xl">📋</span>
                                <span className="font-semibold text-gray-900">
                                    {analysis.recommendations.length} improvement{analysis.recommendations.length !== 1 ? 's' : ''} identified
                                </span>
                            </div>
                            <div className="text-sm text-gray-600">
                                Start with <span className="font-bold text-red-600">HIGH PRIORITY</span> items first
                            </div>
                        </div>
                    </div>
                </div>


                {/* AI Analysis Section */}
                <AIAnalysisSection
                    analysisId={analysis.id}
                    aiInsights={analysis.ai_insights}
                    creditsRemaining={analysis.ai_insights?.credits_remaining || 0}
                    onRequestAI={handleRequestAI}
                    onRefresh={handleRefresh}
                />

                {/* Actionable Intelligence Panel - NEW! */}
                <ActionableIntelligencePanel aiInsights={analysis.ai_insights} />

                {/* Report Performance CTA */}
                <div className="bg-gradient-to-r from-green-50 to-emerald-50 rounded-lg p-6 mt-6 text-center shadow-sm">
                    <h3 className="text-xl font-bold text-gray-900 mb-2">
                        📊 Did this video go viral?
                    </h3>
                    <p className="text-gray-600 mb-4">
                        Report your results to help other creators & earn bonus AI credits!
                    </p>
                    <button
                        onClick={() => alert("Report feature coming soon!")}
                        className="bg-green-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-green-700 transition"
                    >
                        Report Performance
                    </button>
                    <p className="text-xs text-gray-500 mt-2">
                        100k+ views = +3 AI credits 🎁
                    </p>
                </div>
            </div>
        </div>
    );
}
