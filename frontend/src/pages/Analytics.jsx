import React, { useState, useEffect, useRef } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
    Zap, Eye, Target, MessageSquare, Music, TrendingUp,
    Award, Lightbulb, BarChart3, Clock, Users, Heart, RefreshCw,
    Search, Play, ChevronRight, Filter, AlertCircle, Info, Maximize2, Trash2, FileText, Copy, Check, X
} from 'lucide-react';
import { apiService, videoAPI, analysisAPI } from '../services/api';
import {
    LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area
} from 'recharts';
import ActionableIntelligencePanel from '../components/ActionableIntelligencePanel';

// --- Sub-component: Retention Curve ---
const RetentionCurve = ({ engagementData, duration }) => {
    if (!engagementData || engagementData.length === 0) {
        return (
            <div style={{
                width: '100%', height: 200, marginTop: '1rem',
                display: 'flex', flexDirection: 'column', alignItems: 'center',
                justifyContent: 'center', background: 'var(--bg-tertiary)',
                borderRadius: 'var(--radius-md)', border: '1px dashed var(--border-subtle)'
            }}>
                <TrendingUp size={24} style={{ color: 'var(--text-tertiary)', marginBottom: '0.5rem' }} />
                <p style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)' }}>Developing retention insights...</p>
            </div>
        );
    }

    const data = engagementData.map((score, index) => ({
        time: duration ? Math.round((index / (engagementData.length - 1)) * duration) : index,
        engagement: score
    }));

    return (
        <div style={{ width: '100%', height: 200, marginTop: '1.5rem' }}>
            <h4 style={{
                fontSize: '0.75rem',
                fontWeight: '700',
                color: 'var(--text-tertiary)',
                textTransform: 'uppercase',
                letterSpacing: '0.05em',
                marginBottom: '1rem',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem'
            }}>
                <TrendingUp size={14} />
                Viral Retention Curve
            </h4>
            <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data}>
                    <defs>
                        <linearGradient id="colorEngagement" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#8B7FF4" stopOpacity={0.4} />
                            <stop offset="95%" stopColor="#8B7FF4" stopOpacity={0} />
                        </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                    <XAxis
                        dataKey="time"
                        stroke="var(--text-tertiary)"
                        fontSize={10}
                        tickFormatter={(val) => `${val}s`}
                    />
                    <YAxis
                        stroke="var(--text-tertiary)"
                        fontSize={10}
                        domain={[0, 100]}
                        tickFormatter={(val) => `${val}%`}
                    />
                    <Tooltip
                        contentStyle={{
                            background: 'var(--bg-secondary)',
                            border: '1px solid var(--border-subtle)',
                            borderRadius: '8px',
                            fontSize: '11px',
                            boxShadow: 'var(--shadow-lg)'
                        }}
                    />
                    <Area
                        type="monotone"
                        dataKey="engagement"
                        stroke="#8B7FF4"
                        strokeWidth={3}
                        fillOpacity={1}
                        fill="url(#colorEngagement)"
                    />
                </AreaChart>
            </ResponsiveContainer>
        </div>
    );
};

// --- Helper: Truncate Title ---
const truncateTitle = (title, limit = 20) => {
    if (!title) return '';
    return title.length > limit ? title.substring(0, limit) + '...' : title;
};

// --- Sub-component: Video Card ---
const VideoSelectionCard = ({ video, isActive, onClick, onDelete }) => {
    const streamUrl = videoAPI.getVideoStreamUrl(video.id);
    const isProcessing = video.status === 'processing' || video.status === 'pending';
    const isFailed = video.status === 'failed';

    return (
        <div
            onClick={onClick}
            style={{
                display: 'flex',
                gap: '1rem',
                padding: '0.75rem',
                borderRadius: 'var(--radius-md)',
                background: isActive ? 'var(--accent-purple-light)' : 'transparent',
                border: `1px solid ${isActive ? 'var(--accent-purple)' : 'transparent'}`,
                cursor: 'pointer',
                transition: 'all 0.2s ease',
                marginBottom: '0.5rem',
                opacity: isFailed ? 0.7 : 1,
                position: 'relative'
            }}
            onMouseEnter={(e) => {
                if (!isActive) e.currentTarget.style.background = 'var(--bg-tertiary)';
                e.currentTarget.querySelector('.delete-btn').style.opacity = '1';
            }}
            onMouseLeave={(e) => {
                if (!isActive) e.currentTarget.style.background = 'transparent';
                e.currentTarget.querySelector('.delete-btn').style.opacity = '0';
            }}
        >
            <div style={{
                width: '60px',
                height: '80px',
                borderRadius: '4px',
                overflow: 'hidden',
                background: 'var(--bg-tertiary)',
                flexShrink: 0,
                position: 'relative',
                border: '1px solid var(--border-subtle)'
            }}>
                {streamUrl && !isProcessing ? (
                    <video
                        src={streamUrl}
                        style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                        muted
                        onMouseEnter={(e) => e.target.play()}
                        onMouseLeave={(e) => { e.target.pause(); e.target.currentTime = 0; }}
                    />
                ) : (
                    <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                        {isProcessing ? <RefreshCw size={16} className="animate-spin" /> : <Play size={16} />}
                    </div>
                )}
            </div>
            <div style={{ flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
                <h4 style={{
                    fontSize: '0.8125rem',
                    fontWeight: '600',
                    color: isActive ? 'var(--accent-purple-dark)' : 'var(--text-primary)',
                    marginBottom: '0.25rem',
                    whiteSpace: 'nowrap',
                    overflow: 'hidden',
                    textOverflow: 'ellipsis'
                }}>
                    {truncateTitle(video.filename)}
                </h4>
                <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)' }}>
                        {video.duration ? `${Math.round(video.duration)}s` : '0s'}
                    </span>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)' }}>•</span>
                    {isProcessing ? (
                        <span style={{ fontSize: '0.65rem', color: 'var(--accent-purple)', fontWeight: '600' }}>Analyzing...</span>
                    ) : isFailed ? (
                        <span style={{ fontSize: '0.65rem', color: 'var(--accent-coral)', fontWeight: '600' }}>Failed</span>
                    ) : (
                        <span style={{
                            fontSize: '0.75rem',
                            fontWeight: '700',
                            color: (video.analysis?.overall_score || video.viral_score) > 70 ? 'var(--accent-green)' : 'var(--accent-coral)'
                        }}>
                            {(video.analysis?.overall_score || video.viral_score) ? `${Math.round(video.analysis?.overall_score || video.viral_score)}%` : '--'}
                        </span>
                    )}
                </div>
            </div>

            {/* Delete Button */}
            <button
                className="delete-btn"
                onClick={(e) => {
                    e.stopPropagation();
                    if (window.confirm('Delete this video?')) {
                        onDelete(video.id);
                    }
                }}
                style={{
                    position: 'absolute',
                    right: '0.5rem',
                    top: '0.5rem',
                    padding: '0.4rem',
                    borderRadius: '50%',
                    background: 'var(--bg-primary)',
                    border: '1px solid var(--border-subtle)',
                    color: 'var(--accent-coral)',
                    opacity: 0,
                    transition: 'opacity 0.2s ease',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    zIndex: 5
                }}
            >
                <Trash2 size={12} />
            </button>

            {isActive && <div style={{
                width: '4px',
                height: '40px',
                background: 'var(--accent-purple)',
                borderRadius: '2px',
                alignSelf: 'center',
                marginLeft: '0.5rem'
            }} />}
        </div>
    );
};

const Analytics = () => {
    const [searchParams, setSearchParams] = useSearchParams();
    const [videos, setVideos] = useState([]);
    const [loading, setLoading] = useState(true);
    const [selectedVideoId, setSelectedVideoId] = useState(null);
    const [analysis, setAnalysis] = useState(null);
    const [error, setError] = useState(null);
    const [searchQuery, setSearchQuery] = useState('');
    const [repairing, setRepairing] = useState(false);
    const [viewTranscript, setViewTranscript] = useState(false);
    const [transcribing, setTranscribing] = useState(false);
    const [showCaptionSettings, setShowCaptionSettings] = useState(false);
    const [captionsEnabled, setCaptionsEnabled] = useState(false);
    const [captionSettings, setCaptionSettings] = useState({
        fontSize: 24,
        fontColor: '#FFFFFF',
        backgroundColor: '#000000',
        backgroundOpacity: 0.7,
        position: 'bottom', // 'top', 'center', 'bottom'
        fontWeight: 'bold',
        textAlign: 'center',
        padding: 12,
        borderRadius: 8,
        maxWidth: 80 // percentage
    });
    const [currentTime, setCurrentTime] = useState(0);
    const videoRef = useRef(null);

    // Track video time for synced captions
    useEffect(() => {
        const video = videoRef.current;
        if (!video) return;

        const handleTimeUpdate = () => {
            setCurrentTime(video.currentTime);
        };

        video.addEventListener('timeupdate', handleTimeUpdate);
        return () => video.removeEventListener('timeupdate', handleTimeUpdate);
    }, [selectedVideoId]);

    // Initial Load
    useEffect(() => {
        const loadVideos = async () => {
            setLoading(true);
            try {
                const response = await apiService.getVideos();
                const videosData = response.data.videos || response.data || [];
                setVideos(videosData);

                if (videosData.length > 0) {
                    const urlVideoId = searchParams.get('id');
                    const lastAnalyzedId = localStorage.getItem('veyral_lastAnalyzedVideoId');
                    let initialVideo = videosData[0];

                    if (urlVideoId) {
                        const found = videosData.find(v => v.id == urlVideoId);
                        if (found) {
                            initialVideo = found;
                        }
                    } else if (lastAnalyzedId) {
                        const found = videosData.find(v => v.id == lastAnalyzedId);
                        if (found) initialVideo = found;
                        localStorage.removeItem('veyral_lastAnalyzedVideoId');
                    }

                    setSelectedVideoId(initialVideo.id);
                    fetchVideoAnalysis(initialVideo.id);
                }
            } catch (err) {
                console.error("Failed to load videos:", err);
                setError("No videos found. Start by uploading one!");
            } finally {
                setLoading(false);
            }
        };
        loadVideos();
    }, []);

    const fetchVideoAnalysis = async (videoId) => {
        if (!videoId) return;

        try {
            const response = await apiService.getVideoAnalysis(videoId);
            const data = response.data;

            setAnalysis(data);
            setError(null);

            // Polling: If video is still processing, check again in 5 seconds
            if (data.status === 'processing' || data.status === 'pending') {
                setTimeout(() => {
                    // Only poll if the same video is still selected
                    setSelectedVideoId(currentId => {
                        if (currentId === videoId) {
                            fetchVideoAnalysis(videoId);
                        }
                        return currentId;
                    });
                }, 5000);
            }
        } catch (err) {
            console.error("Failed analysis fetch:", err);
            setError("Analysis data unavailable.");
        }
    };

    const handleVideoSelect = (video) => {
        setSelectedVideoId(video.id);
        fetchVideoAnalysis(video.id);
        if (videoRef.current) {
            videoRef.current.load();
        }
    };

    const handleDeleteVideo = async (videoId) => {
        try {
            await videoAPI.delete(videoId);
            setVideos(prev => prev.filter(v => v.id !== videoId));
            if (selectedVideoId === videoId) {
                setSelectedVideoId(null);
                setAnalysis(null);
            }
        } catch (err) {
            console.error("Failed to delete video:", err);
            setError("Failed to delete video. Please try again.");
        }
    };

    const currentVideo = videos.find(v => v.id === selectedVideoId);
    const filteredVideos = videos.filter(v =>
        v.filename.toLowerCase().includes(searchQuery.toLowerCase())
    );

    const scores = analysis ? {
        hook: analysis.hook_score || 0,
        pacing: analysis.pacing_score || 0,
        trend: analysis.trend_alignment_score || 0,
        caption: analysis.caption_score || 0,
        audio: analysis.audio_score || 0,
        overall: analysis.overall_score || 0
    } : { hook: 0, pacing: 0, trend: 0, caption: 0, audio: 0, overall: 0 };

    const handleRequestAI = async () => {
        if (!analysis || !analysis.id) return;

        setRepairing(true);
        setError(null);

        try {
            await analysisAPI.requestAI(analysis.id);
            // After requesting, start polling for results
            fetchVideoAnalysis(selectedVideoId);
        } catch (err) {
            console.error("Failed to request AI analysis:", err);
            setError("AI analysis failed to start. Check your credits!");
        } finally {
            // Keep the repairing state long enough for the polling to take over if fast,
            // or just clear it if we want to show the 'processing' state in the header
            setTimeout(() => setRepairing(false), 2000);
        }
    };

    const getActiveCaption = () => {
        if (!analysis?.transcript_data || !Array.isArray(analysis.transcript_data)) {
            // Fallback for old style or missing data
            return analysis?.transcript?.split(' ').slice(0, 8).join(' ') + '...';
        }

        const active = analysis.transcript_data.find(
            seg => currentTime >= seg.start && currentTime <= seg.end
        );

        return active ? active.text : '';
    };

    const handleTranscribe = async () => {
        if (!analysis || !analysis.id) return;

        setTranscribing(true);
        setError(null);

        try {
            const response = await analysisAPI.transcribe(analysis.id);
            if (response.data?.transcript) {
                setAnalysis(prev => ({
                    ...prev,
                    transcript: response.data.transcript,
                    transcript_confidence: response.data.confidence
                }));
            }
        } catch (err) {
            console.error("Failed to generate transcript:", err);
            setError("Transcription failed. Please try again.");
        } finally {
            setTranscribing(false);
        }
    };

    if (loading) return (
        <div style={{ display: 'flex', height: '80vh', alignItems: 'center', justifyContent: 'center' }}>
            <RefreshCw size={48} className="animate-spin" style={{ color: 'var(--accent-purple)' }} />
        </div>
    );

    if (videos.length === 0) return (
        <div style={{ padding: '10rem', textAlign: 'center', background: 'var(--bg-primary)', minHeight: '80vh' }}>
            <div className="animate-scale-in">
                <AlertCircle size={80} style={{ color: 'var(--text-tertiary)', marginBottom: '2rem' }} />
                <h2 style={{ fontSize: '2.5rem', fontWeight: '800', marginBottom: '1rem', color: 'var(--text-primary)' }}>No Videos Analyzed</h2>
                <p style={{ color: 'var(--text-secondary)', marginBottom: '2,5rem', fontSize: '1.25rem', maxWidth: '600px', margin: '0 auto 2.5rem' }}>
                    Unlock premium viral intelligence by analyzing your first video. Our AI will dissect your hook, pacing, and trend alignment.
                </p>
                <button
                    onClick={() => {
                        window.location.assign('/upload');
                    }}
                    className="btn btn-primary btn-lg"
                    style={{
                        padding: '1.25rem 2.5rem',
                        fontSize: '1.25rem',
                        fontWeight: '800',
                        boxShadow: 'var(--shadow-lg)',
                        position: 'relative',
                        zIndex: 100,
                        pointerEvents: 'auto'
                    }}
                >
                    <Sparkles size={24} style={{ marginRight: '0.75rem' }} />
                    Begin AI Analysis
                </button>
            </div>
        </div>
    );

    return (
        <div style={{ display: 'flex', height: 'calc(100vh - 0px)', overflow: 'hidden' }}>
            {/* Left Sidebar: Video Library */}
            <div style={{
                width: '320px',
                background: 'var(--bg-secondary)',
                borderRight: '1px solid var(--border-color)',
                display: 'flex',
                flexDirection: 'column',
                flexShrink: 0
            }}>
                <div style={{ padding: '1.5rem', borderBottom: '1px solid var(--border-color)' }}>
                    <h2 style={{ fontSize: '1.25rem', fontWeight: '700', marginBottom: '1rem' }}>Video Library</h2>
                    <div style={{ position: 'relative' }}>
                        <Search size={14} style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-tertiary)' }} />
                        <input
                            type="text"
                            placeholder="Find videos..."
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                            className="input"
                            style={{ paddingLeft: '2.25rem', fontSize: '0.875rem' }}
                        />
                    </div>
                </div>
                <div style={{ flex: 1, overflowY: 'auto', padding: '1rem' }}>
                    {filteredVideos.map(vid => (
                        <VideoSelectionCard
                            key={vid.id}
                            video={vid}
                            isActive={selectedVideoId === vid.id}
                            onClick={() => handleVideoSelect(vid)}
                            onDelete={handleDeleteVideo}
                        />
                    ))}
                    {filteredVideos.length === 0 && (
                        <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-tertiary)' }}>
                            No matches found.
                        </div>
                    )}
                </div>
            </div>

            {/* Main View: Player & Analytics */}
            <div style={{ flex: 1, overflowY: 'auto', background: 'var(--bg-primary)' }}>
                <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '2.5rem' }}>

                    {/* Top Section: Hero Analysis */}
                    <div style={{ display: 'flex', gap: '2.5rem', marginBottom: '3rem' }} className="mobile-stack">
                        {/* Video Player with Caption Overlay */}
                        <div style={{ flex: '1 1 500px' }}>
                            <div className="card" style={{
                                padding: '0.5rem',
                                background: 'black',
                                borderRadius: 'var(--radius-lg)',
                                boxShadow: 'var(--shadow-xl)',
                                position: 'relative',
                                aspectRatio: '9/16',
                                overflow: 'hidden',
                                maxWidth: '400px',
                                margin: '0 auto'
                            }}>
                                {selectedVideoId && (
                                    <>
                                        <video
                                            ref={videoRef}
                                            controls
                                            src={videoAPI.getVideoStreamUrl(selectedVideoId)}
                                            style={{ width: '100%', height: '100%', borderRadius: '8px' }}
                                        />

                                        {/* Caption Overlay */}
                                        {captionsEnabled && analysis?.transcript && (
                                            <div style={{
                                                position: 'absolute',
                                                left: '50%',
                                                transform: 'translateX(-50%)',
                                                ...(captionSettings.position === 'top' && { top: '20px' }),
                                                ...(captionSettings.position === 'center' && { top: '50%', transform: 'translate(-50%, -50%)' }),
                                                ...(captionSettings.position === 'bottom' && { bottom: '60px' }),
                                                width: `${captionSettings.maxWidth}%`,
                                                pointerEvents: 'none',
                                                zIndex: 10
                                            }}>
                                                <div style={{
                                                    fontSize: `${captionSettings.fontSize}px`,
                                                    color: captionSettings.fontColor,
                                                    backgroundColor: `${captionSettings.backgroundColor}${Math.round(captionSettings.backgroundOpacity * 255).toString(16).padStart(2, '0')}`,
                                                    fontWeight: captionSettings.fontWeight,
                                                    textAlign: captionSettings.textAlign,
                                                    padding: `${captionSettings.padding}px`,
                                                    borderRadius: `${captionSettings.borderRadius}px`,
                                                    lineHeight: '1.4',
                                                    wordWrap: 'break-word',
                                                    textShadow: '2px 2px 4px rgba(0,0,0,0.8)',
                                                    fontFamily: 'Inter, system-ui, sans-serif',
                                                    transition: 'all 0.2s ease'
                                                }}>
                                                    {getActiveCaption()}
                                                </div>
                                            </div>
                                        )}
                                    </>
                                )}
                                {!selectedVideoId && (
                                    <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white' }}>
                                        Select a video to preview
                                    </div>
                                )}
                            </div>

                            {/* Caption Controls & Transcribe Button */}
                            <div style={{ marginTop: '1.5rem', display: 'flex', flexWrap: 'wrap', gap: '0.75rem', justifyContent: 'center' }}>
                                {analysis?.transcript ? (
                                    <>
                                        <button
                                            onClick={() => setCaptionsEnabled(!captionsEnabled)}
                                            className={`btn ${captionsEnabled ? 'btn-primary' : 'btn-secondary'}`}
                                            style={{
                                                padding: '0.75rem 1.5rem',
                                                fontSize: '0.875rem',
                                                fontWeight: '700',
                                                display: 'flex',
                                                alignItems: 'center',
                                                gap: '0.5rem',
                                                boxShadow: captionsEnabled ? '0 0 15px var(--accent-purple-alpha)' : 'none'
                                            }}
                                        >
                                            <MessageSquare size={16} />
                                            {captionsEnabled ? 'Hide Captions' : 'Show Captions'}
                                        </button>
                                        {captionsEnabled && (
                                            <button
                                                onClick={() => setShowCaptionSettings(!showCaptionSettings)}
                                                className="btn btn-secondary"
                                                style={{
                                                    padding: '0.75rem 1.5rem',
                                                    fontSize: '0.875rem',
                                                    fontWeight: '700'
                                                }}
                                            >
                                                ⚙️ Customize
                                            </button>
                                        )}
                                    </>
                                ) : selectedVideoId && !transcribing && (
                                    <button
                                        onClick={handleTranscribe}
                                        className="btn btn-primary animate-pulse"
                                        style={{
                                            padding: '1rem 2rem',
                                            fontSize: '1rem',
                                            fontWeight: '800',
                                            display: 'flex',
                                            alignItems: 'center',
                                            gap: '0.75rem',
                                            background: 'linear-gradient(135deg, var(--accent-purple), var(--accent-blue))',
                                            border: 'none',
                                            boxShadow: '0 4px 20px rgba(108, 92, 231, 0.4)'
                                        }}
                                    >
                                        <Zap size={20} fill="currentColor" />
                                        Transcribe Audio
                                    </button>
                                )}

                                {transcribing && (
                                    <div style={{
                                        padding: '0.75rem 1.5rem',
                                        background: 'var(--bg-secondary)',
                                        borderRadius: '30px',
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '0.75rem',
                                        border: '1px solid var(--border-color)'
                                    }}>
                                        <div className="spinner-small" />
                                        <span style={{ fontSize: '0.875rem', fontWeight: '600' }}>AI Transcribing...</span>
                                    </div>
                                )}
                            </div>

                            {/* Caption Settings Panel */}
                            {showCaptionSettings && captionsEnabled && (
                                <div className="card animate-fade-in" style={{
                                    marginTop: '1rem',
                                    padding: '1.5rem',
                                    background: 'var(--bg-secondary)',
                                    border: '1px solid var(--border-color)'
                                }}>
                                    <h4 style={{ fontSize: '1rem', fontWeight: '700', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                        <Zap size={16} style={{ color: 'var(--accent-purple)' }} />
                                        Caption Customization
                                    </h4>

                                    <div style={{ display: 'grid', gap: '1rem' }}>
                                        {/* Font Size */}
                                        <div>
                                            <label style={{ fontSize: '0.75rem', fontWeight: '600', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.5rem' }}>
                                                Font Size: {captionSettings.fontSize}px
                                            </label>
                                            <input
                                                type="range"
                                                min="14"
                                                max="48"
                                                value={captionSettings.fontSize}
                                                onChange={(e) => setCaptionSettings({ ...captionSettings, fontSize: parseInt(e.target.value) })}
                                                style={{ width: '100%' }}
                                            />
                                        </div>

                                        {/* Colors */}
                                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                                            <div>
                                                <label style={{ fontSize: '0.75rem', fontWeight: '600', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.5rem' }}>
                                                    Text Color
                                                </label>
                                                <input
                                                    type="color"
                                                    value={captionSettings.fontColor}
                                                    onChange={(e) => setCaptionSettings({ ...captionSettings, fontColor: e.target.value })}
                                                    style={{ width: '100%', height: '40px', borderRadius: '8px', border: '1px solid var(--border-color)', cursor: 'pointer' }}
                                                />
                                            </div>
                                            <div>
                                                <label style={{ fontSize: '0.75rem', fontWeight: '600', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.5rem' }}>
                                                    Background
                                                </label>
                                                <input
                                                    type="color"
                                                    value={captionSettings.backgroundColor}
                                                    onChange={(e) => setCaptionSettings({ ...captionSettings, backgroundColor: e.target.value })}
                                                    style={{ width: '100%', height: '40px', borderRadius: '8px', border: '1px solid var(--border-color)', cursor: 'pointer' }}
                                                />
                                            </div>
                                        </div>

                                        {/* Background Opacity */}
                                        <div>
                                            <label style={{ fontSize: '0.75rem', fontWeight: '600', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.5rem' }}>
                                                Background Opacity: {Math.round(captionSettings.backgroundOpacity * 100)}%
                                            </label>
                                            <input
                                                type="range"
                                                min="0"
                                                max="1"
                                                step="0.1"
                                                value={captionSettings.backgroundOpacity}
                                                onChange={(e) => setCaptionSettings({ ...captionSettings, backgroundOpacity: parseFloat(e.target.value) })}
                                                style={{ width: '100%' }}
                                            />
                                        </div>

                                        {/* Position */}
                                        <div>
                                            <label style={{ fontSize: '0.75rem', fontWeight: '600', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.5rem' }}>
                                                Position
                                            </label>
                                            <div style={{ display: 'flex', gap: '0.5rem' }}>
                                                {['top', 'center', 'bottom'].map(pos => (
                                                    <button
                                                        key={pos}
                                                        onClick={() => setCaptionSettings({ ...captionSettings, position: pos })}
                                                        className={`btn ${captionSettings.position === pos ? 'btn-primary' : 'btn-secondary'}`}
                                                        style={{ flex: 1, padding: '0.5rem', fontSize: '0.75rem', textTransform: 'capitalize' }}
                                                    >
                                                        {pos}
                                                    </button>
                                                ))}
                                            </div>
                                        </div>

                                        {/* Width */}
                                        <div>
                                            <label style={{ fontSize: '0.75rem', fontWeight: '600', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.5rem' }}>
                                                Width: {captionSettings.maxWidth}%
                                            </label>
                                            <input
                                                type="range"
                                                min="50"
                                                max="95"
                                                value={captionSettings.maxWidth}
                                                onChange={(e) => setCaptionSettings({ ...captionSettings, maxWidth: parseInt(e.target.value) })}
                                                style={{ width: '100%' }}
                                            />
                                        </div>

                                        {/* Presets */}
                                        <div>
                                            <label style={{ fontSize: '0.75rem', fontWeight: '600', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.5rem' }}>
                                                Quick Presets
                                            </label>
                                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                                                <button
                                                    onClick={() => setCaptionSettings({
                                                        ...captionSettings,
                                                        fontColor: '#FFFFFF',
                                                        backgroundColor: '#000000',
                                                        backgroundOpacity: 0.8,
                                                        fontSize: 24
                                                    })}
                                                    className="btn btn-secondary"
                                                    style={{ padding: '0.5rem', fontSize: '0.75rem' }}
                                                >
                                                    🎬 Classic
                                                </button>
                                                <button
                                                    onClick={() => setCaptionSettings({
                                                        ...captionSettings,
                                                        fontColor: '#FFD700',
                                                        backgroundColor: '#000000',
                                                        backgroundOpacity: 0.9,
                                                        fontSize: 28
                                                    })}
                                                    className="btn btn-secondary"
                                                    style={{ padding: '0.5rem', fontSize: '0.75rem' }}
                                                >
                                                    ✨ Gold
                                                </button>
                                                <button
                                                    onClick={() => setCaptionSettings({
                                                        ...captionSettings,
                                                        fontColor: '#FF1493',
                                                        backgroundColor: '#FFFFFF',
                                                        backgroundOpacity: 0.9,
                                                        fontSize: 26
                                                    })}
                                                    className="btn btn-secondary"
                                                    style={{ padding: '0.5rem', fontSize: '0.75rem' }}
                                                >
                                                    💖 Vibrant
                                                </button>
                                                <button
                                                    onClick={() => setCaptionSettings({
                                                        ...captionSettings,
                                                        fontColor: '#00FF00',
                                                        backgroundColor: '#000000',
                                                        backgroundOpacity: 0.7,
                                                        fontSize: 22
                                                    })}
                                                    className="btn btn-secondary"
                                                    style={{ padding: '0.5rem', fontSize: '0.75rem' }}
                                                >
                                                    🎮 Neon
                                                </button>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>

                        {/* Summary Score View */}
                        <div style={{ flex: '1 1 400px' }}>
                            <div style={{ marginBottom: '2rem' }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                                    <div>
                                        <h1 style={{ fontSize: '2.25rem', fontWeight: '800', marginBottom: '0.5rem' }}>
                                            {truncateTitle(currentVideo?.filename, 30)}
                                        </h1>
                                        <p style={{ color: 'var(--text-secondary)', fontSize: '1.125rem' }}>
                                            Viral Intelligence Prediction: <span style={{
                                                color: (analysis?.status === 'processing' || analysis?.status === 'pending') ? 'var(--accent-blue)' : 'var(--accent-purple)',
                                                fontWeight: '700'
                                            }}>
                                                {analysis?.viral_prediction || (analysis?.status === 'processing' ? 'Analysis in Progress...' : 'Ready for Analysis')}
                                            </span>
                                        </p>

                                        {/* Transcript Button */}
                                        {analysis?.transcript && (
                                            <button
                                                onClick={() => setViewTranscript(true)}
                                                className="btn btn-secondary"
                                                style={{
                                                    marginTop: '1rem',
                                                    padding: '0.5rem 1rem',
                                                    fontSize: '0.875rem',
                                                    display: 'flex',
                                                    alignItems: 'center',
                                                    gap: '0.5rem',
                                                    background: 'rgba(139, 127, 244, 0.1)',
                                                    color: 'var(--accent-purple)',
                                                    border: '1px solid var(--accent-purple-light)'
                                                }}
                                            >
                                                <FileText size={16} />
                                                View Transcript
                                            </button>
                                        )}
                                    </div>
                                    <div style={{ textAlign: 'right' }}>
                                        <div style={{
                                            fontSize: '3.5rem',
                                            fontWeight: '800',
                                            lineHeight: '1',
                                            background: 'var(--gradient-multicolor)',
                                            WebkitBackgroundClip: 'text',
                                            WebkitTextFillColor: 'transparent'
                                        }}>
                                            {Math.round(scores.overall)}
                                        </div>
                                        <span style={{ fontSize: '0.875rem', fontWeight: '700', color: 'var(--text-tertiary)', textTransform: 'uppercase' }}>
                                            Global Score
                                        </span>
                                    </div>
                                </div>
                            </div>

                            {/* Main Score Grid */}
                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.25rem' }}>
                                {[
                                    { label: 'Hook Impact', value: scores.hook, color: 'var(--accent-coral)', icon: Zap },
                                    { label: 'Pacing Score', value: scores.pacing, color: 'var(--accent-blue)', icon: BarChart3 },
                                    { label: 'Trend Match', value: scores.trend, color: 'var(--accent-purple)', icon: TrendingUp },
                                    { label: 'Audio Vibes', value: scores.audio, color: 'var(--accent-yellow)', icon: Music }
                                ].map((item, i) => (
                                    <div key={i} className="stat-card" style={{ border: `1px solid ${item.color}20` }}>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
                                            <item.icon size={16} style={{ color: item.color }} />
                                            <span style={{ fontSize: '0.75rem', fontWeight: '700', color: 'var(--text-tertiary)', textTransform: 'uppercase' }}>{item.label}</span>
                                        </div>
                                        <div style={{ fontSize: '1.75rem', fontWeight: '800', color: 'var(--text-primary)' }}>{Math.round(item.value)}%</div>
                                        <div className="progress-bar" style={{ height: '4px', marginTop: '0.5rem' }}>
                                            <div className="progress-fill" style={{ width: `${item.value}%`, background: item.color }} />
                                        </div>
                                    </div>
                                ))}
                            </div>

                            {/* Retention Sub-view */}
                            {analysis && (
                                <div className="card" style={{ marginTop: '1.5rem', padding: '1.5rem' }}>
                                    <RetentionCurve
                                        engagementData={analysis.analysis_metadata?.technical_analysis?.pacing?.retention_analysis?.engagement_by_segment || []}
                                        duration={currentVideo?.duration || 60}
                                    />
                                </div>
                            )}
                        </div>
                    </div>

                    {/* Detailed Insights Section */}
                    {analysis && (
                        <div className="animate-fade-in">
                            <h3 style={{ fontSize: '1.5rem', fontWeight: '700', marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                                <Lightbulb size={24} style={{ color: 'var(--accent-yellow)' }} />
                                Strategically Generated Insights
                            </h3>

                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))', gap: '1.5rem' }}>
                                {/* Hook Analysis Card */}
                                <div className="card" style={{ padding: '1.5rem' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.25rem' }}>
                                        <div style={{ width: '40px', height: '40px', background: 'var(--accent-coral-light)', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                            <Zap size={20} style={{ color: 'var(--accent-coral)' }} />
                                        </div>
                                        <h4 style={{ fontWeight: '700', fontSize: '1.125rem' }}>Hook Analysis</h4>
                                    </div>
                                    <ul style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                                        {(analysis.recommendations || []).filter(r => r.category === 'hook' || r.recommendation_type === 'visual').slice(0, 3).map((r, idx) => (
                                            <li key={idx} style={{ display: 'flex', gap: '0.75rem', fontSize: '0.9375rem', lineHeight: '1.5' }}>
                                                <div style={{ color: 'var(--accent-green)', fontWeight: '800' }}>✓</div>
                                                {r.suggestion || r.recommendation}
                                            </li>
                                        ))}
                                    </ul>
                                </div>

                                {/* Content Repair Card */}
                                <div className="card card-premium" style={{
                                    padding: '1.5rem',
                                    position: 'relative',
                                    overflow: 'hidden',
                                    border: '1px solid var(--accent-purple-light)'
                                }}>
                                    {repairing && (
                                        <div style={{
                                            position: 'absolute', inset: 0, background: 'rgba(139, 127, 244, 0.95)',
                                            display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
                                            zIndex: 20, backdropFilter: 'blur(8px)', animation: 'fade-in 0.3s ease'
                                        }}>
                                            <RefreshCw size={40} className="animate-spin" style={{ color: 'white', marginBottom: '1rem' }} />
                                            <p style={{ color: 'white', fontWeight: '800', fontSize: '1.125rem' }}>Applying AI Smart Repairs...</p>
                                        </div>
                                    )}
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.25rem' }}>
                                        <div style={{ width: '40px', height: '40px', background: 'rgba(255, 255, 255, 0.2)', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                            <Zap size={20} style={{ color: 'white' }} />
                                        </div>
                                        <h4 style={{ fontWeight: '800', fontSize: '1.25rem', color: 'white' }}>Repair My Video</h4>
                                    </div>

                                    {analysis.re_edit_suggestions && analysis.re_edit_suggestions.length > 0 ? (
                                        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                            {analysis.re_edit_suggestions.slice(0, 3).map((item, i) => (
                                                <div key={i} style={{
                                                    padding: '1rem',
                                                    background: 'rgba(255, 255, 255, 0.1)',
                                                    borderRadius: '8px',
                                                    fontSize: '0.875rem',
                                                    color: 'white',
                                                    border: '1px solid rgba(255, 255, 255, 0.1)'
                                                }}>
                                                    <span style={{ fontWeight: '800', color: 'var(--accent-yellow)' }}>{item.timestamp}:</span> {item.action}
                                                </div>
                                            ))}
                                            <button
                                                className="btn"
                                                onClick={() => {
                                                    setRepairing(true);
                                                    setTimeout(() => setRepairing(false), 2500);
                                                }}
                                                style={{
                                                    marginTop: '0.5rem',
                                                    background: 'white',
                                                    color: 'var(--accent-purple)',
                                                    fontWeight: '800'
                                                }}
                                            >
                                                Apply AI Repairs
                                            </button>
                                        </div>
                                    ) : (
                                        <div style={{ color: 'rgba(255, 255, 255, 0.8)', fontSize: '0.9375rem' }}>
                                            <p style={{ marginBottom: '1.5rem' }}>Our AI has generated 5 specific editing tweaks to maximize this video's viral potential.</p>
                                            <button
                                                className="btn"
                                                onClick={handleRequestAI}
                                                style={{
                                                    width: '100%',
                                                    background: 'white',
                                                    color: 'var(--accent-purple)',
                                                    fontWeight: '800'
                                                }}
                                            >
                                                Generate & Apply Repairs
                                            </button>
                                        </div>
                                    )}
                                </div>

                                {/* Transcript Card */}
                                {analysis.transcript ? (
                                    <div className="card" style={{ padding: '1.5rem', gridColumn: '1 / -1' }}>
                                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.25rem' }}>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                                                <div style={{ width: '40px', height: '40px', background: 'var(--bg-secondary)', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                                    <FileText size={20} style={{ color: 'var(--text-primary)' }} />
                                                </div>
                                                <h4 style={{ fontWeight: '700', fontSize: '1.125rem' }}>Video Transcript</h4>
                                            </div>
                                            <button
                                                onClick={() => {
                                                    navigator.clipboard.writeText(analysis.transcript);
                                                    const btn = document.getElementById('copy-transcript-btn');
                                                    if (btn) {
                                                        btn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg> Copied!';
                                                        setTimeout(() => {
                                                            btn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="14" height="14" x="8" y="8" rx="2" ry="2"></rect><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"></path></svg> Copy';
                                                        }, 2000);
                                                    }
                                                }}
                                                className="btn btn-secondary"
                                                id="copy-transcript-btn"
                                                style={{ padding: '0.5rem 1rem', fontSize: '0.875rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}
                                            >
                                                <Copy size={14} /> Copy
                                            </button>
                                        </div>
                                        <div style={{
                                            maxHeight: '300px',
                                            overflowY: 'auto',
                                            padding: '1rem',
                                            background: 'var(--bg-secondary)',
                                            borderRadius: '8px',
                                            fontSize: '0.9375rem',
                                            lineHeight: '1.6',
                                            color: 'var(--text-secondary)',
                                            whiteSpace: 'pre-wrap',
                                            border: '1px solid var(--border-subtle)'
                                        }}>
                                            {analysis.transcript}
                                        </div>
                                    </div>
                                ) : (
                                    <div className="card" style={{
                                        padding: '2.5rem',
                                        gridColumn: '1 / -1',
                                        textAlign: 'center',
                                        background: 'rgba(139, 127, 244, 0.02)',
                                        border: '1px dashed var(--accent-purple-light)'
                                    }}>
                                        <FileText size={48} style={{ color: 'var(--text-tertiary)', marginBottom: '1rem', opacity: 0.5 }} />
                                        <h4 style={{ fontWeight: '700', marginBottom: '0.5rem' }}>No Transcript Available</h4>
                                        <p style={{ color: 'var(--text-secondary)', marginBottom: '1.5rem', maxWidth: '400px', margin: '0 auto 1.5rem' }}>
                                            Generate an AI transcript to help our engine provide deeper content insights and strategic hooks.
                                        </p>
                                        <button
                                            className="btn btn-primary"
                                            onClick={handleTranscribe}
                                            disabled={transcribing}
                                            style={{
                                                padding: '0.75rem 2rem',
                                                fontWeight: '800',
                                                boxShadow: 'var(--shadow-md)',
                                                display: 'flex',
                                                alignItems: 'center',
                                                gap: '0.75rem',
                                                margin: '0 auto'
                                            }}
                                        >
                                            {transcribing ? (
                                                <>
                                                    <RefreshCw size={18} className="animate-spin" />
                                                    Transcribing...
                                                </>
                                            ) : (
                                                <>
                                                    <MessageSquare size={18} />
                                                    Generate Transcription
                                                </>
                                            )}
                                        </button>
                                    </div>
                                )}
                            </div>
                        </div>
                    )}

                    {/* AI Intelligence Report (Actionable Intelligence Panel) */}
                    {analysis?.ai_insights?.status === 'ready' && (
                        <div className="animate-fade-in" style={{ marginTop: '2rem' }}>
                            <ActionableIntelligencePanel aiInsights={analysis.ai_insights} />
                        </div>
                    )}

                    {/* AI Analysis Processing State */}
                    {analysis?.ai_insights?.status === 'processing' && (
                        <div className="card animate-fade-in" style={{
                            padding: '2rem', marginTop: '2rem', textAlign: 'center',
                            border: '1px solid var(--accent-purple-light)',
                            background: 'rgba(139, 127, 244, 0.05)'
                        }}>
                            <RefreshCw size={32} className="animate-spin" style={{ color: 'var(--accent-purple)', marginBottom: '1rem' }} />
                            <h3 style={{ fontWeight: '700', marginBottom: '0.5rem' }}>AI Analysis in Progress</h3>
                            <p style={{ color: 'var(--text-secondary)' }}>
                                {analysis.ai_insights.message || 'Gemini is analyzing your video content. This typically takes 30-60 seconds...'}
                            </p>
                        </div>
                    )}

                    {/* AI Analysis Error State */}
                    {analysis?.ai_insights?.status === 'error' && (
                        <div className="card animate-fade-in" style={{
                            padding: '2rem', marginTop: '2rem', textAlign: 'center',
                            border: '1px solid var(--accent-coral-light)',
                            background: 'rgba(255, 107, 107, 0.05)'
                        }}>
                            <AlertCircle size={32} style={{ color: 'var(--accent-coral)', marginBottom: '1rem' }} />
                            <h3 style={{ fontWeight: '700', marginBottom: '0.5rem' }}>AI Analysis Failed</h3>
                            <p style={{ color: 'var(--text-secondary)', marginBottom: '1rem' }}>
                                {analysis.ai_insights.error_message || 'Something went wrong during analysis.'}
                            </p>
                            <button
                                className="btn btn-primary"
                                onClick={handleRequestAI}
                                style={{ fontWeight: '700' }}
                            >
                                Retry AI Analysis
                            </button>
                        </div>
                    )}
                </div>
            </div>

            <style>{`
                .mobile-stack {
                    @media (max-width: 900px) {
                        flex-direction: column !important;
                    }
                }
                ::-webkit-scrollbar {
                    width: 6px;
                }
                ::-webkit-scrollbar-thumb {
                    background: var(--border-color);
                    border-radius: 10px;
                }
            `}</style>

            {/* Transcript Modal */}
            {viewTranscript && analysis?.transcript && (
                <div style={{
                    position: 'fixed',
                    inset: 0,
                    background: 'rgba(0,0,0,0.7)',
                    zIndex: 100,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    backdropFilter: 'blur(5px)',
                    animation: 'fade-in 0.2s ease'
                }}>
                    <div className="card" style={{
                        width: '90%',
                        maxWidth: '600px',
                        maxHeight: '80vh',
                        display: 'flex',
                        flexDirection: 'column',
                        padding: '0',
                        overflow: 'hidden',
                        boxShadow: 'var(--shadow-2xl)'
                    }}>
                        {/* Modal Header */}
                        <div style={{
                            padding: '1.5rem',
                            borderBottom: '1px solid var(--border-subtle)',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            background: 'var(--bg-secondary)'
                        }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                                <FileText size={20} style={{ color: 'var(--accent-purple)' }} />
                                <h3 style={{ fontSize: '1.25rem', fontWeight: '700' }}>Video Transcript</h3>
                            </div>
                            <div style={{ display: 'flex', gap: '0.5rem' }}>
                                <button
                                    onClick={() => {
                                        navigator.clipboard.writeText(analysis.transcript);
                                        const btn = document.getElementById('modal-copy-btn');
                                        if (btn) {
                                            const originalText = btn.innerHTML;
                                            btn.innerHTML = '<span>Copied!</span>';
                                            setTimeout(() => btn.innerHTML = originalText, 2000);
                                        }
                                    }}
                                    className="btn btn-secondary"
                                    id="modal-copy-btn"
                                    style={{ padding: '0.5rem', fontSize: '0.875rem' }}
                                >
                                    <Copy size={16} />
                                </button>
                                <button
                                    onClick={() => setViewTranscript(false)}
                                    className="btn btn-ghost"
                                    style={{ padding: '0.5rem', color: 'var(--text-tertiary)' }}
                                >
                                    <X size={20} />
                                </button>
                            </div>
                        </div>

                        {/* Modal Body */}
                        <div style={{
                            padding: '1.5rem',
                            overflowY: 'auto',
                            fontSize: '1rem',
                            lineHeight: '1.6',
                            color: 'var(--text-secondary)',
                            whiteSpace: 'pre-wrap'
                        }}>
                            {analysis.transcript}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Analytics;
