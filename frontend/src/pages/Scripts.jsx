import React, { useMemo, useState } from 'react';
import { Check, Copy, PenTool, RefreshCw, Sparkles } from 'lucide-react';
import { veyralAPI } from '../services/api';
import { EmptyState, ErrorState, LoadingState } from '../components/ui/AsyncStates';
import { SCRIPT_NICHES, SCRIPT_PLATFORMS } from '../constants/contentOptions';

const emptyForm = {
    topic: '',
    niche: SCRIPT_NICHES[0],
    platform: SCRIPT_PLATFORMS[0].id,
    tone: 'energetic',
    duration: 60
};

const Scripts = () => {
    const [form, setForm] = useState(emptyForm);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [script, setScript] = useState(null);
    const [copied, setCopied] = useState(false);

    const canGenerate = useMemo(() => form.topic.trim().length > 4 && !loading, [form.topic, loading]);

    const generateScript = async () => {
        if (!canGenerate) return;

        setLoading(true);
        setError('');
        setScript(null);

        try {
            const response = await veyralAPI.generateScript({
                ...form,
                topic: form.topic.trim()
            });
            setScript(response.data || null);
        } catch (err) {
            console.error('Script generation failed', err);
            const message =
                err?.response?.data?.detail ||
                'Unable to generate a script right now. Verify AI credits and service availability.';
            setError(message);
        } finally {
            setLoading(false);
        }
    };

    const handleGenerate = async (event) => {
        event.preventDefault();
        await generateScript();
    };

    const handleCopy = async () => {
        if (!script) return;
        const hooks = Array.isArray(script.hooks) ? script.hooks : [];
        const body = Array.isArray(script.body) ? script.body : [];
        const payload = [
            `Title: ${script.title || 'Untitled'}`,
            '',
            'Hooks:',
            ...hooks.map((hook) => `- ${hook.text || ''}`),
            '',
            'Body:',
            ...body.map((item) => `- ${item.time || ''} ${item.text || ''}`),
            '',
            `CTA: ${script.cta || ''}`
        ].join('\n');

        await navigator.clipboard.writeText(payload);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    return (
        <div className="page-shell">
            <header className="page-header">
                <div>
                    <h1>AI Script Generator</h1>
                    <p className="soft-text">Generate platform-specific scripts from live AI endpoint responses.</p>
                </div>
                <button
                    className="btn btn-secondary"
                    onClick={() => {
                        setForm(emptyForm);
                        setScript(null);
                        setError('');
                    }}
                    disabled={loading}
                >
                    <RefreshCw size={16} />
                    Reset
                </button>
            </header>

            <section className="app-grid">
                <div className="panel">
                    <div className="panel-header">
                        <h2 style={{ fontSize: '1.125rem' }}>Script Inputs</h2>
                    </div>
                    <div className="panel-body">
                        <form onSubmit={handleGenerate} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                            <div>
                                <label className="soft-text">Topic</label>
                                <textarea
                                    className="input"
                                    value={form.topic}
                                    onChange={(event) => setForm((prev) => ({ ...prev, topic: event.target.value }))}
                                    rows={5}
                                    placeholder="Describe the exact video angle you want to script."
                                    required
                                />
                            </div>

                            <div>
                                <label className="soft-text">Niche</label>
                                <select
                                    className="input"
                                    value={form.niche}
                                    onChange={(event) => setForm((prev) => ({ ...prev, niche: event.target.value }))}
                                >
                                    {SCRIPT_NICHES.map((niche) => (
                                        <option key={niche} value={niche}>{niche}</option>
                                    ))}
                                </select>
                            </div>

                            <div>
                                <label className="soft-text">Platform</label>
                                <div className="meta-row" style={{ marginTop: '0.5rem' }}>
                                    {SCRIPT_PLATFORMS.map((platform) => (
                                        <button
                                            key={platform.id}
                                            type="button"
                                            className={`btn ${form.platform === platform.id ? 'btn-primary' : 'btn-secondary'}`}
                                            onClick={() => setForm((prev) => ({ ...prev, platform: platform.id }))}
                                        >
                                            {platform.name}
                                        </button>
                                    ))}
                                </div>
                            </div>

                            <div className="meta-row">
                                <div style={{ flex: 1, minWidth: '180px' }}>
                                    <label className="soft-text">Tone</label>
                                    <input
                                        className="input"
                                        value={form.tone}
                                        onChange={(event) => setForm((prev) => ({ ...prev, tone: event.target.value }))}
                                    />
                                </div>
                                <div style={{ width: '150px', maxWidth: '100%' }}>
                                    <label className="soft-text">Duration</label>
                                    <input
                                        className="input"
                                        type="number"
                                        min={15}
                                        max={180}
                                        value={form.duration}
                                        onChange={(event) => setForm((prev) => ({ ...prev, duration: Number(event.target.value || 60) }))}
                                    />
                                </div>
                            </div>

                            <button type="submit" className="btn btn-primary" disabled={!canGenerate}>
                                {loading ? <RefreshCw size={16} className="animate-spin" /> : <Sparkles size={16} />}
                                {loading ? 'Generating...' : 'Generate Script'}
                            </button>
                        </form>
                    </div>
                </div>

                <div className="panel">
                    <div className="panel-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <h2 style={{ fontSize: '1.125rem' }}>Generated Output</h2>
                        {script && (
                            <button className="btn btn-secondary btn-sm" onClick={handleCopy}>
                                {copied ? <Check size={14} /> : <Copy size={14} />}
                                {copied ? 'Copied' : 'Copy'}
                            </button>
                        )}
                    </div>
                    <div className="panel-body">
                        {loading && <LoadingState label="Generating script with AI..." />}
                        {!loading && error && <ErrorState message={error} onRetry={generateScript} />}
                        {!loading && !error && !script && (
                            <EmptyState
                                title="No script generated yet"
                                description="Submit your topic and niche to generate a full hook/body/CTA sequence."
                                action={<PenTool size={18} />}
                            />
                        )}

                        {!loading && !error && script && (
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                <div className="card" style={{ padding: '1rem' }}>
                                    <div className="soft-text">Title</div>
                                    <h3 style={{ fontSize: '1.1rem' }}>{script.title || 'Untitled'}</h3>
                                </div>

                                <div className="card" style={{ padding: '1rem' }}>
                                    <div className="soft-text">Hooks</div>
                                    {(Array.isArray(script.hooks) ? script.hooks : []).map((hook, index) => (
                                        <div key={`${hook.text}-${index}`} style={{ marginTop: '0.625rem' }}>
                                            <strong>{hook.type || 'Hook'}</strong>: {hook.text || ''}
                                        </div>
                                    ))}
                                </div>

                                <div className="card" style={{ padding: '1rem' }}>
                                    <div className="soft-text">Body Sequence</div>
                                    {(Array.isArray(script.body) ? script.body : []).map((item, index) => (
                                        <div key={`${item.time}-${index}`} style={{ marginTop: '0.75rem' }}>
                                            <strong>{item.time || '-'}</strong> {item.text || ''}
                                        </div>
                                    ))}
                                </div>

                                <div className="card" style={{ padding: '1rem', border: '1px solid var(--accent-green)' }}>
                                    <div className="soft-text">Call To Action</div>
                                    <div style={{ fontWeight: 700 }}>{script.cta || 'No CTA returned.'}</div>
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            </section>
        </div>
    );
};

export default Scripts;
