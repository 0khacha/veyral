import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
    AlertCircle,
    BarChart3,
    Clock,
    ExternalLink,
    Music,
    RefreshCw,
    Search,
    Target,
    TrendingUp,
    Volume2,
    Zap
} from 'lucide-react';
import { trendsAPI } from '../services/api';
import { EmptyState, ErrorState, LoadingState } from '../components/ui/AsyncStates';

const PLATFORM_OPTIONS = ['all', 'tiktok', 'instagram', 'youtube'];

const parsePercent = (value) => {
    if (typeof value === 'number') return value;
    if (typeof value === 'string') {
        const parsed = Number.parseFloat(value.replace(/[^0-9.-]/g, ''));
        return Number.isFinite(parsed) ? parsed : 0;
    }
    return 0;
};

const parseNumber = (value) => {
    if (typeof value === 'number') return value;
    if (typeof value === 'string') {
        const parsed = Number.parseFloat(value.replace(/[^0-9.-]/g, ''));
        return Number.isFinite(parsed) ? parsed : 0;
    }
    return 0;
};

const normalizePlatform = (platform = '') => {
    const lower = String(platform).toLowerCase();
    if (lower.includes('tik')) return 'tiktok';
    if (lower.includes('insta')) return 'instagram';
    if (lower.includes('you')) return 'youtube';
    return lower || 'all';
};

const inferStage = (sound) => {
    if (sound.trendStage) return sound.trendStage;
    if (sound.opportunityScore >= 80 && sound.saturationScore <= 30) return 'early';
    if (sound.velocityValue >= 200) return 'rising';
    if (sound.saturationScore >= 80) return 'saturated';
    return 'peak';
};

const formatVelocity = (value) => {
    const numeric = parsePercent(value);
    if (!numeric) return '0%';
    return `${numeric > 0 ? '+' : ''}${Math.round(numeric)}%`;
};

const normalizeSound = (item, index) => {
    const velocityValue = parsePercent(item.velocity);
    const opportunityScore = Math.max(0, Math.min(100, Math.round(parseNumber(item.opportunity_score))));
    const saturationScore = Math.max(0, Math.min(100, Math.round(parseNumber(item.saturation_score))));
    const platform = normalizePlatform(item.platform);

    return {
        id: item.id ?? `sound-${index}`,
        title: item.title || 'Untitled sound',
        artist: item.artist || 'Unknown artist',
        genre: item.genre || '',
        bpm: item.bpm || null,
        usageCount: item.usage_count || item.usage || 'N/A',
        velocity: formatVelocity(item.velocity),
        velocityValue,
        opportunityScore,
        saturationScore,
        platform,
        trendStage: item.trend_stage || '',
        daysTrending: Number.isFinite(item.days_trending) ? item.days_trending : null,
        audioUrl: item.audio_url || '',
        youtubeUrl: item.youtube_url || ''
    };
};

const stageMeta = (stage) => {
    if (stage === 'early') return { label: 'Early', className: 'good' };
    if (stage === 'rising') return { label: 'Rising', className: 'good' };
    if (stage === 'peak') return { label: 'Peak', className: 'warn' };
    if (stage === 'saturated') return { label: 'Saturated', className: 'bad' };
    return { label: 'Unknown', className: '' };
};

const platformLabel = (platform) => {
    if (platform === 'tiktok') return 'TikTok';
    if (platform === 'instagram') return 'Instagram';
    if (platform === 'youtube') return 'YouTube';
    return 'All';
};

const Sounds = () => {
    const [sounds, setSounds] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [query, setQuery] = useState('');
    const [platformFilter, setPlatformFilter] = useState('all');
    const [sortBy, setSortBy] = useState('opportunity');
    const [lastUpdated, setLastUpdated] = useState(null);
    const [fetching, setFetching] = useState(false);

    const loadSounds = useCallback(async (initial = false) => {
        if (initial) setLoading(true);
        setFetching(true);
        setError('');

        try {
            const response = await trendsAPI.getSounds(platformFilter);
            const payload = Array.isArray(response.data) ? response.data : [];
            setSounds(payload.map(normalizeSound));
            setLastUpdated(new Date());
        } catch (err) {
            console.error('Failed to load sounds', err);
            setError('Unable to load real-time sounds from the API right now.');
            setSounds([]);
        } finally {
            setLoading(false);
            setFetching(false);
        }
    }, [platformFilter]);

    useEffect(() => {
        loadSounds(true);
    }, [loadSounds]);

    // Open YouTube link for a sound
    const openYouTube = (sound) => {
        const url = sound.youtubeUrl || `https://www.youtube.com/results?search_query=${encodeURIComponent(sound.title + ' ' + sound.artist)}`;
        window.open(url, '_blank', 'noopener,noreferrer');
    };

    const filteredSounds = useMemo(() => {
        return sounds
            .filter((sound) => {
                if (platformFilter !== 'all' && sound.platform !== platformFilter) return false;
                if (!query) return true;
                const q = query.toLowerCase();
                return (
                    sound.title.toLowerCase().includes(q) ||
                    sound.artist.toLowerCase().includes(q) ||
                    sound.genre.toLowerCase().includes(q)
                );
            })
            .sort((a, b) => {
                if (sortBy === 'opportunity') return b.opportunityScore - a.opportunityScore;
                if (sortBy === 'velocity') return b.velocityValue - a.velocityValue;
                if (sortBy === 'saturation') return a.saturationScore - b.saturationScore;
                return 0;
            });
    }, [platformFilter, query, sortBy, sounds]);

    const stats = useMemo(() => {
        return {
            total: sounds.length,
            early: sounds.filter((sound) => inferStage(sound) === 'early').length,
            rising: sounds.filter((sound) => inferStage(sound) === 'rising').length,
            saturated: sounds.filter((sound) => inferStage(sound) === 'saturated').length
        };
    }, [sounds]);

    return (
        <div className="page-shell">
            <header className="page-header">
                <div>
                    <div className="page-header-title">
                        <div style={{
                            width: '44px',
                            height: '44px',
                            borderRadius: '12px',
                            background: 'var(--gradient-coral)',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center'
                        }}>
                            <Music size={22} color="white" />
                        </div>
                        <div>
                            <h1>Sounds Intelligence</h1>
                            <p className="soft-text">Track real audio momentum from live trend endpoints.</p>
                        </div>
                    </div>
                    <div className="meta-row" style={{ marginTop: '0.5rem' }}>
                        <span className="status-pill good">Live data</span>
                        {lastUpdated && (
                            <span className="soft-text">
                                Last sync: {lastUpdated.toLocaleTimeString()}
                            </span>
                        )}
                    </div>
                </div>

                <div className="page-toolbar">
                    <button className="btn btn-secondary" onClick={() => loadSounds(false)} disabled={fetching}>
                        <RefreshCw size={16} className={fetching ? 'animate-spin' : ''} />
                        Refresh
                    </button>
                </div>
            </header>

            <section className="metrics-grid">
                <div className="stat-card">
                    <div className="meta-row"><Music size={16} /><span className="stat-label">Total Sounds</span></div>
                    <div className="stat-value">{stats.total}</div>
                </div>
                <div className="stat-card">
                    <div className="meta-row"><Zap size={16} /><span className="stat-label">Early Stage</span></div>
                    <div className="stat-value" style={{ color: 'var(--accent-green)' }}>{stats.early}</div>
                </div>
                <div className="stat-card">
                    <div className="meta-row"><TrendingUp size={16} /><span className="stat-label">Rising</span></div>
                    <div className="stat-value" style={{ color: 'var(--accent-blue)' }}>{stats.rising}</div>
                </div>
                <div className="stat-card">
                    <div className="meta-row"><AlertCircle size={16} /><span className="stat-label">Saturated</span></div>
                    <div className="stat-value" style={{ color: 'var(--accent-coral)' }}>{stats.saturated}</div>
                </div>
            </section>

            <section className="panel">
                <div className="panel-header">
                    <div className="page-toolbar">
                        <div style={{ position: 'relative', flex: 1, minWidth: '220px' }}>
                            <Search size={16} style={{ position: 'absolute', left: '0.75rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-tertiary)' }} />
                            <input
                                className="input"
                                value={query}
                                onChange={(event) => setQuery(event.target.value)}
                                placeholder="Search sounds, artist, genre"
                                style={{ paddingLeft: '2.25rem' }}
                                aria-label="Search sounds"
                            />
                        </div>

                        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                            {PLATFORM_OPTIONS.map((platform) => (
                                <button
                                    key={platform}
                                    onClick={() => setPlatformFilter(platform)}
                                    className={`btn ${platformFilter === platform ? 'btn-primary' : 'btn-secondary'}`}
                                >
                                    {platformLabel(platform)}
                                </button>
                            ))}
                        </div>

                        <select
                            className="input"
                            value={sortBy}
                            onChange={(event) => setSortBy(event.target.value)}
                            aria-label="Sort sounds"
                            style={{ width: '220px', maxWidth: '100%' }}
                        >
                            <option value="opportunity">Sort by opportunity</option>
                            <option value="velocity">Sort by velocity</option>
                            <option value="saturation">Sort by saturation</option>
                        </select>
                    </div>
                </div>

                <div className="panel-body">
                    {loading && <LoadingState label="Loading real-time sounds..." />}
                    {!loading && error && <ErrorState message={error} onRetry={() => loadSounds(false)} />}
                    {!loading && !error && filteredSounds.length === 0 && (
                        <EmptyState
                            title="No sounds found"
                            description="No records matched your filters from the API response."
                            action={<button className="btn btn-secondary" onClick={() => loadSounds(false)}>Reload</button>}
                        />
                    )}

                    {!loading && !error && filteredSounds.length > 0 && (
                        <div className="data-list-wide">
                            {filteredSounds.map((sound) => {
                                const stage = stageMeta(inferStage(sound));
                                return (
                                    <article key={sound.id} className="card" style={{ padding: '1rem' }}>
                                        <div style={{ display: 'flex', justifyContent: 'space-between', gap: '0.75rem' }}>
                                            <span className="status-pill">{platformLabel(sound.platform)}</span>
                                            <span className={`status-pill ${stage.className}`}>{stage.label}</span>
                                        </div>

                                        <div style={{ display: 'flex', gap: '0.875rem', marginTop: '0.875rem' }}>
                                            <button
                                                className="btn btn-primary"
                                                style={{ width: '44px', height: '44px', padding: 0, borderRadius: '50%', flexShrink: 0 }}
                                                onClick={() => openYouTube(sound)}
                                                aria-label="Open on YouTube"
                                                title="Listen on YouTube"
                                            >
                                                <ExternalLink size={18} />
                                            </button>
                                            <div style={{ minWidth: 0 }}>
                                                <h3 style={{ fontSize: '1rem' }}>{sound.title}</h3>
                                                <p className="soft-text">
                                                    {sound.artist}
                                                    {sound.bpm ? ` · ${sound.bpm} BPM` : ''}
                                                    {sound.genre ? ` · ${sound.genre}` : ''}
                                                </p>
                                            </div>
                                        </div>

                                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.875rem', marginTop: '1rem' }}>
                                            <div>
                                                <div className="soft-text"><TrendingUp size={12} style={{ display: 'inline', marginRight: 4 }} />Velocity</div>
                                                <div style={{ fontWeight: 800 }}>{sound.velocity}</div>
                                            </div>
                                            <div>
                                                <div className="soft-text"><Volume2 size={12} style={{ display: 'inline', marginRight: 4 }} />Usage</div>
                                                <div style={{ fontWeight: 800 }}>{sound.usageCount}</div>
                                            </div>
                                        </div>

                                        <div style={{ marginTop: '0.875rem' }}>
                                            <div className="meta-row" style={{ justifyContent: 'space-between' }}>
                                                <span className="soft-text"><Target size={12} style={{ display: 'inline', marginRight: 4 }} />Opportunity</span>
                                                <span style={{ fontWeight: 700 }}>{sound.opportunityScore}%</span>
                                            </div>
                                            <div className="progress-bar" style={{ marginTop: '0.375rem' }}>
                                                <div className="progress-fill progress-green" style={{ width: `${sound.opportunityScore}%` }} />
                                            </div>
                                        </div>

                                        <div style={{ marginTop: '0.75rem' }}>
                                            <div className="meta-row" style={{ justifyContent: 'space-between' }}>
                                                <span className="soft-text"><BarChart3 size={12} style={{ display: 'inline', marginRight: 4 }} />Saturation</span>
                                                <span style={{ fontWeight: 700 }}>{sound.saturationScore}%</span>
                                            </div>
                                            <div className="progress-bar" style={{ marginTop: '0.375rem' }}>
                                                <div
                                                    className="progress-fill"
                                                    style={{
                                                        width: `${sound.saturationScore}%`,
                                                        background: sound.saturationScore > 70 ? 'var(--gradient-coral)' : 'var(--gradient-blue)'
                                                    }}
                                                />
                                            </div>
                                        </div>

                                        {sound.daysTrending !== null && (
                                            <div className="soft-text" style={{ marginTop: '0.875rem' }}>
                                                <Clock size={12} style={{ display: 'inline', marginRight: 4 }} />
                                                Trending for {sound.daysTrending} day{sound.daysTrending === 1 ? '' : 's'}
                                            </div>
                                        )}
                                    </article>
                                );
                            })}
                        </div>
                    )}
                </div>
            </section>
        </div>
    );
};

export default Sounds;
