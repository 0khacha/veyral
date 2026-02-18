import React, { useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertCircle, CheckCircle, RefreshCw, Sparkles, Upload, Video } from 'lucide-react';
import ActionableIntelligencePanel from '../components/ActionableIntelligencePanel';
import { EmptyState, ErrorState, LoadingState } from '../components/ui/AsyncStates';
import { veyralAPI, videoAPI } from '../services/api';
import { UPLOAD_GOALS, UPLOAD_NICHES, UPLOAD_PLATFORMS } from '../constants/contentOptions';

const initialConfig = {
    platform: '',
    niche: '',
    goal: ''
};

const toPlatformForVeyral = (platform) => {
    if (platform === 'youtube') return 'youtube_shorts';
    return platform || 'tiktok';
};

const UploadAnalyze = () => {
    const navigate = useNavigate();
    const fileInputRef = useRef(null);

    const [step, setStep] = useState('upload');
    const [dragging, setDragging] = useState(false);
    const [file, setFile] = useState(null);
    const [config, setConfig] = useState(initialConfig);
    const [progress, setProgress] = useState(0);
    const [status, setStatus] = useState('');
    const [error, setError] = useState('');
    const [analysisData, setAnalysisData] = useState(null);
    const [videoId, setVideoId] = useState(null);

    const canStart = useMemo(() => Boolean(file && config.platform && config.niche && config.goal), [config, file]);

    const resetFlow = () => {
        setStep('upload');
        setDragging(false);
        setFile(null);
        setConfig(initialConfig);
        setProgress(0);
        setStatus('');
        setError('');
        setAnalysisData(null);
        setVideoId(null);
    };

    const handleFile = (candidate) => {
        if (!candidate) return;
        if (!candidate.type?.startsWith('video/')) {
            setError('Please select a valid video file.');
            return;
        }
        setError('');
        setFile(candidate);
        setStep('config');
    };

    const handleDrop = (event) => {
        event.preventDefault();
        event.stopPropagation();
        setDragging(false);
        handleFile(event.dataTransfer?.files?.[0]);
    };

    const handleDrag = (event) => {
        event.preventDefault();
        event.stopPropagation();
        if (event.type === 'dragenter' || event.type === 'dragover') setDragging(true);
        if (event.type === 'dragleave') setDragging(false);
    };

    const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

    const buildAnalysisPayload = (analysis, veyralData) => {
        if (veyralData?.analysis_data) return veyralData.analysis_data;
        if (!analysis) return null;

        if (analysis.analysis_metadata && Object.keys(analysis.analysis_metadata).length > 0) {
            return {
                ...analysis.analysis_metadata,
                transcript: analysis.transcript || analysis.analysis_metadata.transcript || null
            };
        }

        return {
            overall_score: analysis.overall_score || 0,
            hook_score: analysis.hook_score || 0,
            pacing_score: analysis.pacing_score || 0,
            caption_score: analysis.caption_score || 0,
            trend_alignment_score: analysis.trend_alignment_score || 0,
            audio_score: analysis.audio_score || 0,
            recommendations: analysis.recommendations || [],
            transcript: analysis.transcript || null
        };
    };

    const startAnalysis = async () => {
        if (!canStart) return;

        setError('');
        setStep('processing');
        setProgress(0);
        setStatus('Uploading video...');

        try {
            const formData = new FormData();
            formData.append('file', file);

            const uploadResponse = await videoAPI.upload(formData, (value) => {
                setProgress(Math.max(5, Math.min(45, Math.round(value * 0.45))));
            });

            const createdVideoId = uploadResponse.data?.id;
            if (!createdVideoId) {
                throw new Error('Upload succeeded but video ID was not returned.');
            }

            setVideoId(createdVideoId);
            localStorage.setItem('veyral_lastAnalyzedVideoId', String(createdVideoId));
            setStatus('Running analysis...');
            setProgress(50);

            let lastStatus = null;
            for (let attempt = 0; attempt < 90; attempt += 1) {
                const statusResponse = await videoAPI.getStatus(createdVideoId);
                const state = statusResponse.data?.status;
                lastStatus = state;

                if (state === 'completed') break;
                if (state === 'failed') {
                    const reason = statusResponse.data?.error_message || 'Video analysis failed.';
                    throw new Error(reason);
                }

                if (state === 'processing') setStatus('AI is analyzing retention and hook quality...');
                if (state === 'analyzing_ai') setStatus('Generating deep AI intelligence...');

                setProgress((previous) => Math.min(90, previous + 1));
                await sleep(2000);
            }

            if (lastStatus !== 'completed') {
                throw new Error('Analysis timed out. Please retry.');
            }

            const analysisResponse = await videoAPI.getAnalysis(createdVideoId);
            setProgress(94);
            setStatus('Preparing final intelligence report...');

            let veyralResponseData = null;
            try {
                const veyralResponse = await veyralAPI.completeAnalysis({
                    video_id: createdVideoId,
                    niche: config.niche.toLowerCase(),
                    platform: toPlatformForVeyral(config.platform),
                    caption: '',
                    hashtags: []
                });
                veyralResponseData = veyralResponse.data;
            } catch (veyralErr) {
                console.warn('Complete VEYRAL analysis unavailable, using base analysis', veyralErr);
            }

            const payload = buildAnalysisPayload(analysisResponse.data, veyralResponseData);
            if (!payload) throw new Error('Analysis completed but no data payload was returned.');

            setAnalysisData(payload);
            setProgress(100);
            setStatus('Analysis complete.');
            setStep('results');
        } catch (err) {
            console.error('Upload/analysis flow failed', err);
            setError(err?.message || 'Upload and analysis failed.');
            setStep('config');
        }
    };

    if (step === 'upload') {
        return (
            <div className="page-shell">
                <header className="page-header">
                    <div>
                        <h1>Upload and Analyze</h1>
                        <p className="soft-text">Upload one short-form video and run full AI analysis.</p>
                    </div>
                </header>

                {error && <ErrorState message={error} onRetry={() => setError('')} retryLabel="Dismiss" />}

                <section
                    className="panel"
                    onDragEnter={handleDrag}
                    onDragLeave={handleDrag}
                    onDragOver={handleDrag}
                    onDrop={handleDrop}
                    style={{
                        border: dragging ? '2px dashed var(--accent-purple)' : '2px dashed var(--border-color)',
                        background: dragging ? 'var(--accent-purple-light)' : 'var(--bg-secondary)',
                        cursor: 'pointer'
                    }}
                    onClick={() => fileInputRef.current?.click()}
                >
                    <div className="panel-body" style={{ padding: '3.5rem 1rem', textAlign: 'center' }}>
                        <input
                            ref={fileInputRef}
                            type="file"
                            accept="video/*"
                            onChange={(event) => handleFile(event.target.files?.[0])}
                            style={{ display: 'none' }}
                        />
                        <div style={{
                            width: '86px',
                            height: '86px',
                            borderRadius: '50%',
                            background: 'var(--gradient-purple)',
                            display: 'inline-flex',
                            alignItems: 'center',
                            justifyContent: 'center'
                        }}>
                            <Upload size={34} color="white" />
                        </div>
                        <h2 style={{ fontSize: '1.375rem', marginTop: '1rem' }}>
                            {dragging ? 'Drop video to continue' : 'Drag a video here or click to choose'}
                        </h2>
                        <p className="soft-text" style={{ marginTop: '0.5rem' }}>
                            Supported formats: MP4, MOV, AVI, MKV, WEBM.
                        </p>
                    </div>
                </section>
            </div>
        );
    }

    if (step === 'config') {
        return (
            <div className="page-shell">
                <header className="page-header">
                    <div>
                        <h1>Configure Analysis</h1>
                        <p className="soft-text">Select platform, niche, and goal before running AI analysis.</p>
                    </div>
                    <button className="btn btn-secondary" onClick={resetFlow}>Start Over</button>
                </header>

                {error && <ErrorState message={error} onRetry={() => setError('')} retryLabel="Dismiss" />}

                <section className="panel">
                    <div className="panel-body" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                        <div className="card" style={{ padding: '1rem' }}>
                            <div className="meta-row">
                                <Video size={16} />
                                <strong>{file?.name}</strong>
                            </div>
                            <p className="soft-text" style={{ marginTop: '0.25rem' }}>
                                Size: {file ? (file.size / (1024 * 1024)).toFixed(2) : '0.00'} MB
                            </p>
                        </div>

                        <div>
                            <label className="soft-text">Platform</label>
                            <div className="meta-row" style={{ marginTop: '0.5rem' }}>
                                {UPLOAD_PLATFORMS.map((platform) => (
                                    <button
                                        key={platform.id}
                                        className={`btn ${config.platform === platform.id ? 'btn-primary' : 'btn-secondary'}`}
                                        onClick={() => setConfig((prev) => ({ ...prev, platform: platform.id }))}
                                    >
                                        {platform.name}
                                    </button>
                                ))}
                            </div>
                        </div>

                        <div>
                            <label className="soft-text">Niche</label>
                            <select
                                className="input"
                                value={config.niche}
                                onChange={(event) => setConfig((prev) => ({ ...prev, niche: event.target.value }))}
                            >
                                <option value="">Choose your niche</option>
                                {UPLOAD_NICHES.map((niche) => (
                                    <option key={niche} value={niche}>{niche}</option>
                                ))}
                            </select>
                        </div>

                        <div>
                            <label className="soft-text">Goal</label>
                            <div className="data-list">
                                {UPLOAD_GOALS.map((goal) => (
                                    <button
                                        key={goal.id}
                                        className="card"
                                        onClick={() => setConfig((prev) => ({ ...prev, goal: goal.id }))}
                                        style={{
                                            padding: '0.875rem',
                                            textAlign: 'left',
                                            border: config.goal === goal.id ? '1px solid var(--accent-purple)' : '1px solid var(--border-subtle)',
                                            background: config.goal === goal.id ? 'var(--accent-purple-light)' : 'var(--bg-secondary)'
                                        }}
                                    >
                                        <strong>{goal.name}</strong>
                                        <p className="soft-text" style={{ marginTop: '0.25rem' }}>{goal.description}</p>
                                    </button>
                                ))}
                            </div>
                        </div>

                        <button className="btn btn-primary" onClick={startAnalysis} disabled={!canStart}>
                            <Sparkles size={16} />
                            Start Analysis
                        </button>
                    </div>
                </section>
            </div>
        );
    }

    if (step === 'processing') {
        return (
            <div className="page-shell">
                <header className="page-header">
                    <div>
                        <h1>Analyzing Video</h1>
                        <p className="soft-text">{status || 'Processing...'}</p>
                    </div>
                </header>

                <section className="panel">
                    <div className="panel-body">
                        <LoadingState label={status || 'Processing...'} />
                        <div style={{ marginTop: '1rem' }}>
                            <div className="progress-bar">
                                <div className="progress-fill progress-purple" style={{ width: `${progress}%` }} />
                            </div>
                            <p className="soft-text" style={{ marginTop: '0.5rem' }}>{Math.round(progress)}%</p>
                        </div>
                    </div>
                </section>
            </div>
        );
    }

    const score = Math.round(
        analysisData?.overall_score ||
        analysisData?.vrs?.overall ||
        analysisData?.overall ||
        0
    );
    const recommendationList = Array.isArray(analysisData?.recommendations)
        ? analysisData.recommendations
        : (analysisData?.retention_engineering?.re_edit_suggestions || []);

    return (
        <div className="page-shell">
            <header className="page-header">
                <div>
                    <h1>Analysis Complete</h1>
                    <p className="soft-text">Your video has been processed and scored.</p>
                </div>
                <div className="page-toolbar">
                    <button className="btn btn-secondary" onClick={resetFlow}>Analyze Another</button>
                    <button className="btn btn-primary" onClick={() => navigate(videoId ? `/analytics?id=${videoId}` : '/analytics')}>
                        Open Analytics
                    </button>
                </div>
            </header>

            <section className="metrics-grid">
                <div className="stat-card">
                    <div className="meta-row"><CheckCircle size={16} /><span className="stat-label">Overall Score</span></div>
                    <div className="stat-value">{score}</div>
                </div>
                <div className="stat-card">
                    <div className="meta-row"><RefreshCw size={16} /><span className="stat-label">Status</span></div>
                    <div style={{ fontWeight: 700, marginTop: '0.5rem' }}>{status || 'Completed'}</div>
                </div>
                <div className="stat-card">
                    <div className="meta-row"><Sparkles size={16} /><span className="stat-label">Platform</span></div>
                    <div style={{ fontWeight: 700, marginTop: '0.5rem' }}>{config.platform || '-'}</div>
                </div>
                <div className="stat-card">
                    <div className="meta-row"><AlertCircle size={16} /><span className="stat-label">Goal</span></div>
                    <div style={{ fontWeight: 700, marginTop: '0.5rem' }}>{config.goal || '-'}</div>
                </div>
            </section>

            {analysisData ? (
                <ActionableIntelligencePanel aiInsights={analysisData} />
            ) : (
                <EmptyState title="No analysis payload" description="The backend completed processing but returned no displayable report." />
            )}

            {recommendationList.length > 0 && (
                <section className="panel">
                    <div className="panel-header">
                        <h2 style={{ fontSize: '1.125rem' }}>Top Recommendations</h2>
                    </div>
                    <div className="panel-body">
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.625rem' }}>
                            {recommendationList.slice(0, 6).map((item, index) => (
                                <div key={index} className="card" style={{ padding: '0.875rem' }}>
                                    {typeof item === 'string' ? item : (item.suggestion || item.action || JSON.stringify(item))}
                                </div>
                            ))}
                        </div>
                    </div>
                </section>
            )}
        </div>
    );
};

export default UploadAnalyze;
