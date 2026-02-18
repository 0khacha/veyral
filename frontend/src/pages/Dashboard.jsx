import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Brain, Clock, Eye, Sparkles, TrendingUp, Upload, Zap } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { veyralAPI, videoAPI } from '../services/api';
import { EmptyState, ErrorState, LoadingState } from '../components/ui/AsyncStates';

const DEFAULT_DASHBOARD = {
    viralScore: 0,
    stats: {
        hookStrength: 0,
        avgWatchTime: '0s',
        growthPrediction: 'Low',
        weeklyViews: 0,
        viewsChange: 0
    },
    recentUploads: []
};

const numberFormatter = new Intl.NumberFormat('en-US');

const formatViews = (value) => {
    const numeric = Number.parseInt(value, 10);
    return Number.isFinite(numeric) ? numberFormatter.format(numeric) : '0';
};

const normalizeDashboard = (raw) => {
    const source = raw || {};
    const stats = source.stats || {};
    const uploads = Array.isArray(source.recentUploads) ? source.recentUploads : [];

    return {
        viralScore: Number.isFinite(source.viralScore) ? Math.round(source.viralScore) : 0,
        stats: {
            hookStrength: Number.isFinite(stats.hookStrength) ? Math.round(stats.hookStrength) : 0,
            avgWatchTime: stats.avgWatchTime || '0s',
            growthPrediction: stats.growthPrediction || 'Low',
            weeklyViews: Number.isFinite(stats.weeklyViews) ? Math.round(stats.weeklyViews) : 0,
            viewsChange: Number.isFinite(stats.viewsChange) ? Number(stats.viewsChange.toFixed(1)) : 0
        },
        recentUploads: uploads.map((item) => ({
            id: item.id,
            title: item.title || 'Untitled video',
            viralScore: Number.isFinite(item.viralScore) ? Math.round(item.viralScore) : 0,
            views: Number.isFinite(item.views) ? item.views : Number.parseInt(item.views, 10) || 0,
            platform: item.platform || 'Unknown',
            uploadDate: item.uploadDate || 'Unknown',
            status: item.status || 'completed'
        }))
    };
};

const growthBadgeClass = (prediction) => {
    if (prediction === 'High') return 'badge-success';
    if (prediction === 'Medium') return 'badge-warning';
    return 'badge-error';
};

const Dashboard = () => {
    const { user } = useAuth();
    const navigate = useNavigate();
    const [dashboard, setDashboard] = useState(DEFAULT_DASHBOARD);
    const [loading, setLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);
    const [error, setError] = useState('');

    const loadDashboard = useCallback(async (initial = false) => {
        if (initial) setLoading(true);
        setRefreshing(true);
        setError('');

        try {
            const response = await veyralAPI.getDashboard();
            setDashboard(normalizeDashboard(response.data));
        } catch (err) {
            console.error('Failed to load dashboard', err);
            setDashboard(DEFAULT_DASHBOARD);
            setError('Could not load dashboard data from the API.');
        } finally {
            setLoading(false);
            setRefreshing(false);
        }
    }, []);

    useEffect(() => {
        loadDashboard(true);
    }, [loadDashboard]);

    const firstName = useMemo(() => {
        const rawName = user?.full_name || user?.email?.split('@')[0] || 'Creator';
        const value = rawName.trim().split(' ')[0];
        return value.charAt(0).toUpperCase() + value.slice(1);
    }, [user]);

    const stats = dashboard.stats;

    return (
        <div className="page-shell">
            <header className="page-header">
                <div>
                    <h1>Welcome back, {firstName}</h1>
                    <p className="soft-text">Live performance metrics from your analyzed videos.</p>
                </div>
                <div className="page-toolbar">
                    <button className="btn btn-secondary" onClick={() => loadDashboard(false)} disabled={refreshing}>
                        <TrendingUp size={16} className={refreshing ? 'animate-spin' : ''} />
                        Refresh
                    </button>
                    <button className="btn btn-primary" onClick={() => navigate('/upload')}>
                        <Upload size={16} />
                        Upload video
                    </button>
                </div>
            </header>

            {loading && <LoadingState label="Loading dashboard..." />}
            {!loading && error && <ErrorState message={error} onRetry={() => loadDashboard(false)} />}

            {!loading && !error && (
                <>
                    <section className="metrics-grid">
                        <div className="stat-card">
                            <div className="meta-row"><Sparkles size={16} /><span className="stat-label">Viral Score</span></div>
                            <div className="stat-value" style={{ color: 'var(--accent-purple)' }}>{dashboard.viralScore}</div>
                        </div>

                        <div className="stat-card">
                            <div className="meta-row"><Zap size={16} /><span className="stat-label">Hook Strength</span></div>
                            <div className="stat-value" style={{ color: 'var(--accent-coral)' }}>{stats.hookStrength}%</div>
                        </div>

                        <div className="stat-card">
                            <div className="meta-row"><Clock size={16} /><span className="stat-label">Average Watch Time</span></div>
                            <div className="stat-value" style={{ color: 'var(--accent-blue)' }}>{stats.avgWatchTime}</div>
                        </div>

                        <div className="stat-card">
                            <div className="meta-row"><Eye size={16} /><span className="stat-label">Weekly Views</span></div>
                            <div className="stat-value">{formatViews(stats.weeklyViews)}</div>
                            <div className={`badge ${stats.viewsChange >= 0 ? 'badge-success' : 'badge-error'}`} style={{ marginTop: '0.5rem' }}>
                                {stats.viewsChange >= 0 ? '+' : ''}{stats.viewsChange}% vs prior week
                            </div>
                        </div>
                    </section>

                    <section className="panel">
                        <div className="panel-header" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', flexWrap: 'wrap' }}>
                            <div>
                                <h2 style={{ fontSize: '1.5rem' }}>Recent Uploads</h2>
                                <p className="soft-text">Latest completed videos and their live analysis scores.</p>
                            </div>
                            <div className={`badge ${growthBadgeClass(stats.growthPrediction)}`}>
                                Growth: {stats.growthPrediction}
                            </div>
                        </div>

                        <div className="panel-body">
                            {dashboard.recentUploads.length === 0 && (
                                <EmptyState
                                    title="No analyzed uploads yet"
                                    description="Upload a video and run analysis to populate your dashboard."
                                    action={<button className="btn btn-primary" onClick={() => navigate('/upload')}>Upload first video</button>}
                                />
                            )}

                            {dashboard.recentUploads.length > 0 && (
                                <div className="data-list">
                                    {dashboard.recentUploads.slice(0, 8).map((video) => (
                                        <article
                                            key={video.id}
                                            className="card"
                                            style={{ padding: '0.875rem', cursor: 'pointer' }}
                                            onClick={() => navigate(`/analytics?id=${video.id}`)}
                                        >
                                            <div style={{
                                                borderRadius: '12px',
                                                background: 'var(--bg-tertiary)',
                                                overflow: 'hidden',
                                                aspectRatio: '9 / 16',
                                                marginBottom: '0.75rem'
                                            }}>
                                                <video
                                                    src={videoAPI.getVideoStreamUrl(video.id)}
                                                    muted
                                                    playsInline
                                                    preload="metadata"
                                                    style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                                                />
                                            </div>

                                            <h3 style={{ fontSize: '0.95rem' }}>{video.title}</h3>
                                            <div className="meta-row" style={{ justifyContent: 'space-between', marginTop: '0.5rem' }}>
                                                <span className="soft-text">{formatViews(video.views)} views</span>
                                                <span className="soft-text">{video.uploadDate}</span>
                                            </div>
                                            <div className="meta-row" style={{ marginTop: '0.5rem', justifyContent: 'space-between' }}>
                                                <span className="status-pill">{video.platform}</span>
                                                <span className="status-pill good">Score {video.viralScore}</span>
                                            </div>
                                        </article>
                                    ))}
                                </div>
                            )}
                        </div>
                    </section>

                    <section className="panel">
                        <div className="panel-body" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', flexWrap: 'wrap' }}>
                            <div>
                                <div className="meta-row"><Brain size={16} /><strong>Creator Intelligence OS</strong></div>
                                <p className="soft-text" style={{ marginTop: '0.25rem' }}>
                                    Open growth forecasting, posting optimization, and revenue projection from your real account data.
                                </p>
                            </div>
                            <button className="btn btn-primary" onClick={() => navigate('/intelligence')}>
                                Open Intelligence
                            </button>
                        </div>
                    </section>
                </>
            )}
        </div>
    );
};

export default Dashboard;
