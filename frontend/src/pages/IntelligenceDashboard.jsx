import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { AlertTriangle, Brain, DollarSign, RefreshCw, TrendingUp, Zap } from 'lucide-react';
import { intelligenceAPI } from '../services/api';
import { EmptyState, ErrorState, LoadingState } from '../components/ui/AsyncStates';

const formatNumber = (value) => {
    const numeric = Number(value);
    if (!Number.isFinite(numeric)) return '0';
    return numeric.toLocaleString();
};

const scoreClass = (value) => {
    if (value >= 80) return 'good';
    if (value >= 50) return 'warn';
    return 'bad';
};

const IntelligenceDashboard = () => {
    const [intelligence, setIntelligence] = useState(null);
    const [loading, setLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);
    const [error, setError] = useState('');

    const loadIntelligence = useCallback(async (initial = false) => {
        if (initial) setLoading(true);
        setRefreshing(true);
        setError('');

        try {
            const response = await intelligenceAPI.getEverything();
            setIntelligence(response.data || null);
        } catch (err) {
            console.error('Failed to fetch intelligence', err);
            setError('Unable to load intelligence data from the backend.');
            setIntelligence(null);
        } finally {
            setLoading(false);
            setRefreshing(false);
        }
    }, []);

    useEffect(() => {
        loadIntelligence(true);
    }, [loadIntelligence]);

    const handleRefresh = async () => {
        setRefreshing(true);
        setError('');
        try {
            await intelligenceAPI.refresh();
            await loadIntelligence(false);
        } catch (err) {
            console.error('Failed to refresh intelligence', err);
            setError('Refresh failed. Please retry.');
            setRefreshing(false);
        }
    };

    const healthScore = useMemo(() => Math.round(intelligence?.health_score || 0), [intelligence]);
    const dataPoints = intelligence?.data_points_analyzed || 0;
    const growth = intelligence?.growth_forecasting || {};
    const posting = intelligence?.posting_optimization || {};
    const revenue = intelligence?.revenue_intelligence || {};
    const risks = intelligence?.risk_detection?.risks || {};
    const recommendations = intelligence?.strategic_recommendations || {};
    const projection30 = revenue?.projections?.['30d'] || {};
    const forecast30 = growth?.forecast_30d || {};

    return (
        <div className="page-shell">
            <header className="page-header">
                <div>
                    <h1>Creator Intelligence OS</h1>
                    <p className="soft-text">Forecasting, risk, and monetization insights computed from your real analysis history.</p>
                </div>
                <button className="btn btn-secondary" onClick={handleRefresh} disabled={refreshing}>
                    <RefreshCw size={16} className={refreshing ? 'animate-spin' : ''} />
                    {refreshing ? 'Refreshing...' : 'Refresh'}
                </button>
            </header>

            {loading && <LoadingState label="Computing intelligence..." />}
            {!loading && error && <ErrorState message={error} onRetry={() => loadIntelligence(false)} />}

            {!loading && !error && intelligence && dataPoints < 3 && (
                <EmptyState
                    title="Intelligence unlocks after 3 analyzed videos"
                    description={`You currently have ${dataPoints} analyzed video${dataPoints === 1 ? '' : 's'}. Upload more to unlock high-confidence forecasting.`}
                />
            )}

            {!loading && !error && !intelligence && (
                <EmptyState
                    title="No intelligence payload available"
                    description="The endpoint returned no data. Try refreshing after uploading and analyzing videos."
                />
            )}

            {!loading && !error && intelligence && dataPoints >= 3 && (
                <>
                    <section className="metrics-grid">
                        <div className="stat-card">
                            <div className="meta-row"><Brain size={16} /><span className="stat-label">Health Score</span></div>
                            <div className="stat-value">{healthScore}</div>
                        </div>
                        <div className="stat-card">
                            <div className="meta-row"><TrendingUp size={16} /><span className="stat-label">Growth Velocity</span></div>
                            <div className="stat-value" style={{ color: Number(growth.velocity || 0) >= 0 ? 'var(--accent-green)' : 'var(--accent-coral)' }}>
                                {Number(growth.velocity || 0) >= 0 ? '+' : ''}{Number(growth.velocity || 0).toFixed(1)}%
                            </div>
                        </div>
                        <div className="stat-card">
                            <div className="meta-row"><DollarSign size={16} /><span className="stat-label">30d Revenue (Likely)</span></div>
                            <div className="stat-value">${formatNumber(projection30.likely)}</div>
                        </div>
                        <div className="stat-card">
                            <div className="meta-row"><AlertTriangle size={16} /><span className="stat-label">Confidence</span></div>
                            <div className="stat-value">{Math.round(intelligence.confidence_score || 0)}%</div>
                        </div>
                    </section>

                    <section className="app-grid">
                        <div className="panel">
                            <div className="panel-header">
                                <h2 style={{ fontSize: '1.125rem' }}>Forecasts and Strategy</h2>
                            </div>
                            <div className="panel-body" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                <div className="card" style={{ padding: '1rem' }}>
                                    <div className="soft-text">Projected Views (30d likely)</div>
                                    <div style={{ fontSize: '1.75rem', fontWeight: 800 }}>{formatNumber(forecast30.views?.likely)}</div>
                                    <div className="soft-text" style={{ marginTop: '0.375rem' }}>
                                        Range: {formatNumber(forecast30.views?.min)} - {formatNumber(forecast30.views?.max)}
                                    </div>
                                </div>

                                <div className="card" style={{ padding: '1rem' }}>
                                    <div className="soft-text">Posting Frequency Recommendation</div>
                                    <div style={{ fontWeight: 700, marginTop: '0.375rem' }}>{posting.frequency_recommendation || 'No recommendation returned'}</div>
                                    <div className="meta-row" style={{ marginTop: '0.75rem' }}>
                                        {(posting.optimal_times || []).slice(0, 4).map((time, index) => (
                                            <span key={`${time.day}-${time.hour}-${index}`} className="status-pill">
                                                {time.day} {time.hour}:00
                                            </span>
                                        ))}
                                    </div>
                                </div>

                                <div className="card" style={{ padding: '1rem' }}>
                                    <div className="soft-text">Immediate Actions</div>
                                    {(recommendations.immediate_actions || []).length === 0 && (
                                        <p className="soft-text" style={{ marginTop: '0.5rem' }}>No immediate actions returned.</p>
                                    )}
                                    {(recommendations.immediate_actions || []).map((action, index) => (
                                        <div key={`${action}-${index}`} style={{ marginTop: '0.625rem', display: 'flex', gap: '0.5rem' }}>
                                            <span className="status-pill good">{index + 1}</span>
                                            <span>{action}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        </div>

                        <aside style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                            <div className="panel">
                                <div className="panel-header">
                                    <h3 style={{ fontSize: '1rem' }}>Risk Profile</h3>
                                </div>
                                <div className="panel-body" style={{ display: 'flex', flexDirection: 'column', gap: '0.625rem' }}>
                                    {Object.keys(risks).length === 0 && (
                                        <p className="soft-text">No risk values available yet.</p>
                                    )}
                                    {Object.entries(risks).map(([risk, value]) => (
                                        <div key={risk} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                            <span className="soft-text" style={{ textTransform: 'capitalize' }}>{risk.replace(/_/g, ' ')}</span>
                                            <span className={`status-pill ${scoreClass(Number(value || 0))}`}>{Math.round(Number(value || 0))}%</span>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            <div className="panel">
                                <div className="panel-header">
                                    <h3 style={{ fontSize: '1rem' }}>Strategic Summary</h3>
                                </div>
                                <div className="panel-body" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                                    <div>
                                        <div className="soft-text">Biggest Opportunity</div>
                                        <strong>{recommendations.biggest_opportunity || 'Not available'}</strong>
                                    </div>
                                    <div>
                                        <div className="soft-text">Biggest Threat</div>
                                        <strong>{recommendations.biggest_threat || 'Not available'}</strong>
                                    </div>
                                    <div>
                                        <div className="soft-text">Competitive Advantage</div>
                                        <strong>{recommendations.competitive_advantage || 'Not available'}</strong>
                                    </div>
                                </div>
                            </div>

                            <div className="panel">
                                <div className="panel-body">
                                    <div className="meta-row"><Zap size={16} /><strong>Data Coverage</strong></div>
                                    <p className="soft-text" style={{ marginTop: '0.5rem' }}>
                                        Analyzed videos: {dataPoints}
                                    </p>
                                    <p className="soft-text">
                                        Last update: {intelligence.last_updated ? new Date(intelligence.last_updated).toLocaleString() : 'Unknown'}
                                    </p>
                                </div>
                            </div>
                        </aside>
                    </section>
                </>
            )}
        </div>
    );
};

export default IntelligenceDashboard;
