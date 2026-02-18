import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
    Activity,
    AlertCircle,
    Brain,
    Globe,
    Hash,
    Music,
    RefreshCw,
    Search,
    ShieldCheck,
    TrendingUp,
    Zap
} from 'lucide-react';
import { trendsAPI } from '../services/api';
import { EmptyState, ErrorState, LoadingState } from '../components/ui/AsyncStates';

const NICHE_OPTIONS = ['all', 'business', 'lifestyle', 'education', 'entertainment', 'tech', 'health'];
const PLATFORM_OPTIONS = ['all', 'youtube', 'tiktok', 'instagram'];

const toNumber = (value) => {
    if (typeof value === 'number') return value;
    if (typeof value === 'string') {
        const parsed = Number.parseFloat(value.replace(/[^0-9.-]/g, ''));
        return Number.isFinite(parsed) ? parsed : 0;
    }
    return 0;
};

const normalizeTrend = (item, index) => ({
    id: item.id ?? `trend-${index}`,
    title: item.title || 'Untitled trend',
    category: item.category || 'rising',
    velocity: item.velocity || '0%',
    velocityValue: toNumber(item.velocity),
    engagement: item.engagement || '0%',
    engagementValue: toNumber(item.engagement),
    platform: item.platform || 'Unknown',
    niche: item.niche || 'General',
    recommendation: item.recommendation || 'Analyze this trend and adapt your hook structure quickly.',
    saturation: Math.max(0, Math.min(100, Math.round(toNumber(item.saturation))))
});

const normalizeArbitrage = (item, index) => ({
    id: item.id ?? `gap-${index}`,
    trend: item.trend || 'Unnamed gap',
    explodingOn: item.exploding_platform || item.exploding_on || 'Unknown',
    gapPlatforms: Array.isArray(item.gap_platforms) ? item.gap_platforms : [],
    velocity: item.velocity || 0,
    niche: item.niche || 'General'
});

const normalizeHook = (item, index) => ({
    id: item.id ?? `hook-${index}`,
    structure: item.structure || 'No structure available',
    example: item.example || '',
    type: item.type || 'unknown',
    score: Math.max(0, Math.min(100, Math.round(toNumber(item.score)))),
    why: item.why || 'No rationale returned by the API.'
});

const normalizeSound = (item, index) => ({
    id: item.id ?? `sound-${index}`,
    title: item.title || 'Untitled',
    velocity: item.velocity || '0%',
    platform: item.platform || 'Unknown'
});

const normalizeHashtag = (item, index) => {
    const rawTag = item.tag || item.name || `trend-${index + 1}`;
    return {
        id: item.id ?? `tag-${index}`,
        tag: rawTag.startsWith('#') ? rawTag : `#${rawTag}`,
        relevance: Math.max(0, Math.min(100, Math.round(toNumber(item.relevance)))),
        growth: item.growth || ''
    };
};

const TrendLabEnhanced = () => {
    const [activeTab, setActiveTab] = useState('trends');
    const [niche, setNiche] = useState('all');
    const [platform, setPlatform] = useState('all');
    const [query, setQuery] = useState('');

    const [trends, setTrends] = useState([]);
    const [arbitrage, setArbitrage] = useState([]);
    const [hooks, setHooks] = useState([]);
    const [sounds, setSounds] = useState([]);
    const [hashtags, setHashtags] = useState([]);

    const [loading, setLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);
    const [discovering, setDiscovering] = useState(false);
    const [lastSync, setLastSync] = useState(null);
    const [discoveryMessage, setDiscoveryMessage] = useState('');
    const [errors, setErrors] = useState({
        trends: '',
        arbitrage: '',
        hooks: '',
        sounds: '',
        hashtags: ''
    });

    const loadData = useCallback(async (initial = false) => {
        if (initial) setLoading(true);
        setRefreshing(true);
        setErrors({ trends: '', arbitrage: '', hooks: '', sounds: '', hashtags: '' });

        const trendFilters = {};
        if (niche !== 'all') trendFilters.niche = niche;
        if (platform !== 'all') trendFilters.platform = platform;

        const [trendsRes, arbitrageRes, hooksRes, soundsRes, hashtagsRes] = await Promise.allSettled([
            trendsAPI.getTrends(trendFilters),
            trendsAPI.getArbitrage(),
            trendsAPI.getViralHooks(niche),
            trendsAPI.getSounds(platform),
            trendsAPI.getHashtags(platform)
        ]);

        if (trendsRes.status === 'fulfilled') {
            setTrends((Array.isArray(trendsRes.value.data) ? trendsRes.value.data : []).map(normalizeTrend));
        } else {
            setTrends([]);
            setErrors((prev) => ({ ...prev, trends: 'Failed to load trend discovery data.' }));
        }

        if (arbitrageRes.status === 'fulfilled') {
            setArbitrage((Array.isArray(arbitrageRes.value.data) ? arbitrageRes.value.data : []).map(normalizeArbitrage));
        } else {
            setArbitrage([]);
            setErrors((prev) => ({ ...prev, arbitrage: 'Failed to load arbitrage opportunities.' }));
        }

        if (hooksRes.status === 'fulfilled') {
            setHooks((Array.isArray(hooksRes.value.data) ? hooksRes.value.data : []).map(normalizeHook));
        } else {
            setHooks([]);
            setErrors((prev) => ({ ...prev, hooks: 'Failed to load hook blueprints.' }));
        }

        if (soundsRes.status === 'fulfilled') {
            setSounds((Array.isArray(soundsRes.value.data) ? soundsRes.value.data : []).map(normalizeSound));
        } else {
            setSounds([]);
            setErrors((prev) => ({ ...prev, sounds: 'Failed to load supporting sound data.' }));
        }

        if (hashtagsRes.status === 'fulfilled') {
            setHashtags((Array.isArray(hashtagsRes.value.data) ? hashtagsRes.value.data : []).map(normalizeHashtag));
        } else {
            setHashtags([]);
            setErrors((prev) => ({ ...prev, hashtags: 'Failed to load hashtag intelligence.' }));
        }

        setLastSync(new Date());
        setLoading(false);
        setRefreshing(false);
    }, [niche, platform]);

    useEffect(() => {
        loadData(true);
    }, [loadData]);

    const handleDiscovery = async () => {
        setDiscovering(true);
        setDiscoveryMessage('');
        try {
            await trendsAPI.triggerDiscovery(niche === 'all' ? 'general' : niche);
            setDiscoveryMessage('Discovery cycle completed and data refreshed.');
            await loadData(false);
        } catch (err) {
            console.error('Discovery cycle failed', err);
            setDiscoveryMessage('Discovery cycle failed. Check API configuration and try again.');
        } finally {
            setDiscovering(false);
        }
    };

    const queryLower = query.trim().toLowerCase();
    const filteredTrends = useMemo(() => {
        if (!queryLower) return trends;
        return trends.filter((item) =>
            item.title.toLowerCase().includes(queryLower) ||
            item.niche.toLowerCase().includes(queryLower) ||
            item.platform.toLowerCase().includes(queryLower)
        );
    }, [queryLower, trends]);

    const filteredArbitrage = useMemo(() => {
        if (!queryLower) return arbitrage;
        return arbitrage.filter((item) =>
            item.trend.toLowerCase().includes(queryLower) ||
            item.explodingOn.toLowerCase().includes(queryLower) ||
            item.niche.toLowerCase().includes(queryLower)
        );
    }, [queryLower, arbitrage]);

    const filteredHooks = useMemo(() => {
        if (!queryLower) return hooks;
        return hooks.filter((item) =>
            item.structure.toLowerCase().includes(queryLower) ||
            item.type.toLowerCase().includes(queryLower) ||
            item.why.toLowerCase().includes(queryLower)
        );
    }, [queryLower, hooks]);

    const tabItems = [
        { id: 'trends', label: 'Market Discovery', icon: Globe },
        { id: 'arbitrage', label: 'Arbitrage Gaps', icon: Zap },
        { id: 'hooks', label: 'Hook Blueprints', icon: ShieldCheck }
    ];

    const activeTabError = errors[activeTab];

    return (
        <div className="page-shell">
            <header className="page-header">
                <div>
                    <div className="page-header-title">
                        <div style={{
                            width: '44px',
                            height: '44px',
                            borderRadius: '12px',
                            background: 'var(--gradient-purple)',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center'
                        }}>
                            <Brain size={22} color="white" />
                        </div>
                        <div>
                            <h1>Trend Lab</h1>
                            <p className="soft-text">Real market intelligence, hooks, and platform gaps from API data.</p>
                        </div>
                    </div>
                    <div className="meta-row" style={{ marginTop: '0.5rem' }}>
                        <span className="status-pill good">Live intelligence</span>
                        {lastSync && <span className="soft-text">Last sync: {lastSync.toLocaleTimeString()}</span>}
                    </div>
                </div>

                <div className="page-toolbar">
                    <button className="btn btn-secondary" onClick={() => loadData(false)} disabled={refreshing}>
                        <RefreshCw size={16} className={refreshing ? 'animate-spin' : ''} />
                        Refresh
                    </button>
                    <button className="btn btn-primary" onClick={handleDiscovery} disabled={discovering}>
                        {discovering ? <RefreshCw size={16} className="animate-spin" /> : <Activity size={16} />}
                        {discovering ? 'Running discovery...' : 'Run discovery'}
                    </button>
                </div>
            </header>

            {discoveryMessage && (
                <div className={discoveryMessage.toLowerCase().includes('failed') ? 'error-block' : 'panel'} style={discoveryMessage.toLowerCase().includes('failed') ? {} : { padding: '0.875rem 1rem' }}>
                    {discoveryMessage}
                </div>
            )}

            <section className="app-grid">
                <div className="panel">
                    <div className="panel-header">
                        <div className="page-toolbar">
                            <div style={{ position: 'relative', flex: 1, minWidth: '220px' }}>
                                <Search size={16} style={{ position: 'absolute', left: '0.75rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-tertiary)' }} />
                                <input
                                    className="input"
                                    style={{ paddingLeft: '2.25rem' }}
                                    placeholder="Search trends, hooks, platforms"
                                    value={query}
                                    onChange={(event) => setQuery(event.target.value)}
                                    aria-label="Search intelligence"
                                />
                            </div>

                            <select className="input" value={niche} onChange={(event) => setNiche(event.target.value)} style={{ width: '170px', maxWidth: '100%' }}>
                                {NICHE_OPTIONS.map((option) => (
                                    <option key={option} value={option}>{option === 'all' ? 'All niches' : option}</option>
                                ))}
                            </select>

                            <select className="input" value={platform} onChange={(event) => setPlatform(event.target.value)} style={{ width: '170px', maxWidth: '100%' }}>
                                {PLATFORM_OPTIONS.map((option) => (
                                    <option key={option} value={option}>{option === 'all' ? 'All platforms' : option}</option>
                                ))}
                            </select>
                        </div>

                        <div className="meta-row" style={{ marginTop: '0.75rem' }}>
                            {tabItems.map((item) => (
                                <button
                                    key={item.id}
                                    className={`btn ${activeTab === item.id ? 'btn-primary' : 'btn-secondary'}`}
                                    onClick={() => setActiveTab(item.id)}
                                >
                                    <item.icon size={15} />
                                    {item.label}
                                </button>
                            ))}
                        </div>
                    </div>

                    <div className="panel-body">
                        {loading && <LoadingState label="Loading market intelligence..." />}
                        {!loading && activeTabError && <ErrorState message={activeTabError} onRetry={() => loadData(false)} />}

                        {!loading && !activeTabError && activeTab === 'trends' && (
                            filteredTrends.length === 0 ? (
                                <EmptyState
                                    title="No trends available"
                                    description="No trend records matched your current niche/platform filters."
                                />
                            ) : (
                                <div className="data-list-wide">
                                    {filteredTrends.map((trend) => (
                                        <article key={trend.id} className="card" style={{ padding: '1rem' }}>
                                            <div className="meta-row" style={{ justifyContent: 'space-between' }}>
                                                <span className={`status-pill ${trend.category === 'exploding' ? 'bad' : 'good'}`}>
                                                    {trend.category}
                                                </span>
                                                <span className="status-pill">{trend.platform}</span>
                                            </div>
                                            <h3 style={{ fontSize: '1.125rem', marginTop: '0.75rem' }}>{trend.title}</h3>
                                            <p className="soft-text" style={{ marginTop: '0.25rem' }}>Niche: {trend.niche}</p>

                                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', marginTop: '0.875rem' }}>
                                                <div>
                                                    <div className="soft-text"><TrendingUp size={12} style={{ display: 'inline', marginRight: 4 }} />Velocity</div>
                                                    <div style={{ fontWeight: 800 }}>{trend.velocity}</div>
                                                </div>
                                                <div>
                                                    <div className="soft-text">Engagement</div>
                                                    <div style={{ fontWeight: 800 }}>{trend.engagement}</div>
                                                </div>
                                            </div>

                                            <div style={{ marginTop: '0.875rem' }}>
                                                <div className="meta-row" style={{ justifyContent: 'space-between' }}>
                                                    <span className="soft-text">Saturation</span>
                                                    <span style={{ fontWeight: 700 }}>{trend.saturation}%</span>
                                                </div>
                                                <div className="progress-bar" style={{ marginTop: '0.375rem' }}>
                                                    <div className="progress-fill progress-blue" style={{ width: `${trend.saturation}%` }} />
                                                </div>
                                            </div>

                                            <div style={{
                                                marginTop: '0.875rem',
                                                padding: '0.75rem',
                                                borderRadius: '10px',
                                                background: 'var(--bg-tertiary)'
                                            }}>
                                                <span className="soft-text" style={{ fontWeight: 700 }}>Recommended move: </span>
                                                <span style={{ fontSize: '0.875rem' }}>{trend.recommendation}</span>
                                            </div>
                                        </article>
                                    ))}
                                </div>
                            )
                        )}

                        {!loading && !activeTabError && activeTab === 'arbitrage' && (
                            filteredArbitrage.length === 0 ? (
                                <EmptyState
                                    title="No arbitrage gaps found"
                                    description="Run a discovery cycle to compute cross-platform opportunities."
                                    action={<button className="btn btn-primary" onClick={handleDiscovery}>Run discovery</button>}
                                />
                            ) : (
                                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.875rem' }}>
                                    {filteredArbitrage.map((item) => (
                                        <article key={item.id} className="card" style={{ padding: '1rem' }}>
                                            <div className="meta-row" style={{ justifyContent: 'space-between' }}>
                                                <h3 style={{ fontSize: '1rem' }}>{item.trend}</h3>
                                                <span className="status-pill good">Velocity: {Math.round(item.velocity || 0)}</span>
                                            </div>
                                            <p className="soft-text" style={{ marginTop: '0.25rem' }}>
                                                Exploding on <strong>{item.explodingOn}</strong> · Niche {item.niche}
                                            </p>
                                            <div className="meta-row" style={{ marginTop: '0.625rem' }}>
                                                {item.gapPlatforms.map((platformName) => (
                                                    <span key={platformName} className="status-pill warn">{platformName}</span>
                                                ))}
                                            </div>
                                        </article>
                                    ))}
                                </div>
                            )
                        )}

                        {!loading && !activeTabError && activeTab === 'hooks' && (
                            filteredHooks.length === 0 ? (
                                <EmptyState
                                    title="No hook blueprints available"
                                    description="Run discovery to extract new hooks from current trend data."
                                />
                            ) : (
                                <div className="data-list-wide">
                                    {filteredHooks.map((hook) => (
                                        <article key={hook.id} className="card" style={{ padding: '1rem' }}>
                                            <div className="meta-row" style={{ justifyContent: 'space-between' }}>
                                                <span className="status-pill">{hook.type.replace(/_/g, ' ')}</span>
                                                <span className="status-pill good">{hook.score}%</span>
                                            </div>
                                            <p style={{ marginTop: '0.75rem', fontWeight: 700 }}>{hook.structure}</p>
                                            {hook.example && (
                                                <p className="soft-text" style={{ marginTop: '0.5rem' }}>
                                                    Example: "{hook.example}"
                                                </p>
                                            )}
                                            <p className="soft-text" style={{ marginTop: '0.625rem' }}>
                                                Why it works: {hook.why}
                                            </p>
                                        </article>
                                    ))}
                                </div>
                            )
                        )}
                    </div>
                </div>

                <aside style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <div className="panel">
                        <div className="panel-header">
                            <div className="meta-row">
                                <Music size={16} />
                                <h3 style={{ fontSize: '1rem' }}>Sound Momentum</h3>
                            </div>
                        </div>
                        <div className="panel-body">
                            {errors.sounds && <ErrorState message={errors.sounds} onRetry={() => loadData(false)} />}
                            {!errors.sounds && sounds.length === 0 && (
                                <EmptyState title="No sounds yet" description="Sound endpoint returned no records." />
                            )}
                            {!errors.sounds && sounds.length > 0 && (
                                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.625rem' }}>
                                    {sounds.slice(0, 6).map((sound) => (
                                        <div key={sound.id} className="card" style={{ padding: '0.75rem' }}>
                                            <div style={{ fontWeight: 700, fontSize: '0.875rem' }}>{sound.title}</div>
                                            <div className="soft-text">{sound.platform} · {sound.velocity}</div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>

                    <div className="panel">
                        <div className="panel-header">
                            <div className="meta-row">
                                <Hash size={16} />
                                <h3 style={{ fontSize: '1rem' }}>Hashtag Matrix</h3>
                            </div>
                        </div>
                        <div className="panel-body">
                            {errors.hashtags && <ErrorState message={errors.hashtags} onRetry={() => loadData(false)} />}
                            {!errors.hashtags && hashtags.length === 0 && (
                                <EmptyState title="No hashtags yet" description="Hashtag endpoint returned no data." />
                            )}
                            {!errors.hashtags && hashtags.length > 0 && (
                                <div className="meta-row">
                                    {hashtags.slice(0, 16).map((tag) => (
                                        <span key={tag.id} className="status-pill">
                                            {tag.tag}
                                        </span>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>

                    <div className="panel">
                        <div className="panel-body">
                            <div className="meta-row">
                                <Globe size={16} />
                                <strong>Data health</strong>
                            </div>
                            <p className="soft-text" style={{ marginTop: '0.5rem' }}>
                                Trends: {trends.length} · Hooks: {hooks.length} · Hashtags: {hashtags.length}
                            </p>
                            <p className="soft-text" style={{ marginTop: '0.25rem' }}>
                                Configure API keys for richer platform coverage.
                            </p>
                        </div>
                    </div>
                </aside>
            </section>
        </div>
    );
};

export default TrendLabEnhanced;
