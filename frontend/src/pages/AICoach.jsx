/**
 * VEYRAL AI Growth Consultant
 * 
 * Evolved AI Coach with strategic memory, roadmap generation, 
 * and Creator DNA-aware consulting.
 */

import React, { useState, useRef, useEffect, useCallback } from 'react';
import {
    Sparkles, Send, TrendingUp, Clock, MessageSquare, Zap, Target, RefreshCw,
    Calendar, ArrowRight, Loader2, Brain, History, Map, ShieldCheck,
    ChevronRight, TrendingDown, Award, Layout
} from 'lucide-react';
import { coachAPI, intelligenceAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const AICoach = () => {
    const { user } = useAuth();

    // Context & State
    const [messages, setMessages] = useState([]);
    const [inputText, setInputText] = useState('');
    const [isTyping, setIsTyping] = useState(false);
    const [error, setError] = useState(null);
    const [activeTab, setActiveTab] = useState('chat');

    // Consultant Specific State
    const [memory, setMemory] = useState(null);
    const [roadmap, setRoadmap] = useState(null);
    const [intelligence, setIntelligence] = useState(null);
    const [loadingContext, setLoadingContext] = useState(true);
    const [consultantPersonality, setConsultantPersonality] = useState('Strategic Mentor');
    const [generatingRoadmap, setGeneratingRoadmap] = useState(false);
    const [roadmapGoal, setRoadmapGoal] = useState('');

    const messagesEndRef = useRef(null);
    const scrollToBottom = () => messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    // Initial Load
    useEffect(() => {
        loadConsultantData();
    }, []);

    const loadConsultantData = async () => {
        setLoadingContext(true);
        try {
            const [historyRes, memoryRes, roadmapRes, intelRes] = await Promise.allSettled([
                coachAPI.getHistory(),
                coachAPI.getMemory(),
                coachAPI.getRoadmap(),
                intelligenceAPI.getEverything()
            ]);

            if (historyRes.status === 'fulfilled') {
                const historyData = historyRes.value.data.map(m => ({
                    type: m.role === 'user' ? 'user' : 'ai',
                    content: m.content,
                    timestamp: new Date(m.created_at)
                }));

                if (historyData.length > 0) {
                    setMessages(historyData);
                } else {
                    setMessages([{
                        type: 'ai',
                        content: `👋 Welcome back! I've been analyzing your recent performance—your creator health is currently at ${intelRes.status === 'fulfilled' ? Math.round(intelRes.value.data.health_score) : '...'}%. I'm ready to help you level up. What should we focus on?`,
                        timestamp: new Date()
                    }]);
                }
            } else {
                setError('Failed to load strategic history. Session is being recorded locally.');
                setMessages([{
                    type: 'ai',
                    content: `Strategic link partially offline. I'm ready to consult, but I can't access our past dialogues right now.`,
                    timestamp: new Date()
                }]);
            }

            if (memoryRes.status === 'fulfilled') setMemory(memoryRes.value.data);
            if (roadmapRes.status === 'fulfilled') setRoadmap(roadmapRes.value.data);
            if (intelRes.status === 'fulfilled') setIntelligence(intelRes.value.data);

        } catch (err) {
            console.error('Failed to load consultant data:', err);
        } finally {
            setLoadingContext(false);
        }
    };

    const handleSendMessage = useCallback(async (messageText = null) => {
        const text = messageText || inputText.trim();
        if (!text) return;

        setMessages(prev => [...prev, {
            type: 'user',
            content: text,
            timestamp: new Date()
        }]);

        setInputText('');
        setIsTyping(true);
        setError(null);

        try {
            const response = await coachAPI.consult(text);

            setMessages(prev => [...prev, {
                type: 'ai',
                content: response.data.content,
                timestamp: new Date(),
                consultantName: response.data.consultant_name
            }]);

            // If memory was updated, refresh it silently
            if (response.data.memory_updated) {
                const memRes = await coachAPI.getMemory();
                setMemory(memRes.data);
            }
        } catch (err) {
            console.error('Consultant chat error:', err);
            setError('Strategic engine temporarily offline. Re-establishing link...');
        } finally {
            setIsTyping(false);
        }
    }, [inputText]);

    const handleGenerateRoadmap = async (goal) => {
        if (!goal) return;
        setGeneratingRoadmap(true);
        try {
            await coachAPI.generateRoadmap(goal);
            const roadmapRes = await coachAPI.getRoadmap();
            setRoadmap(roadmapRes.data);
            setActiveTab('roadmap');
        } catch (err) {
            console.error('Roadmap generation failed:', err);
        } finally {
            setGeneratingRoadmap(false);
        }
    };

    const handleResetConversation = async () => {
        if (!window.confirm('Reset this strategic session? This will clear all current messages and reload the page.')) return;

        try {
            await coachAPI.clearHistory();
            // Reload the page to ensure a complete reset
            window.location.reload();
        } catch (err) {
            console.error('Failed to reset conversation:', err);
            // Even if API fails, clear local state
            setMessages([{
                type: 'ai',
                content: `Consultation cycle reset. Strategic link re-established. What's our next objective?`,
                timestamp: new Date()
            }]);
        }
    };

    return (
        <div style={{
            display: 'grid',
            gridTemplateColumns: '1fr minmax(300px, 380px)',
            gap: '1rem',
            padding: '1rem',
            height: '100vh',
            overflow: 'hidden',
            color: 'var(--text-primary)',
            background: 'var(--bg-primary)',
            transition: 'all 0.3s ease',
            boxSizing: 'border-box'
        }}>
            {/* Main Content Area */}
            <div style={{
                display: 'flex',
                flexDirection: 'column',
                height: '100%',
                minWidth: 0,
                overflow: 'hidden'
            }}>
                {/* Header Navigation */}
                <div style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    marginBottom: '1rem',
                    background: 'var(--bg-secondary)',
                    padding: '0.75rem 1.5rem',
                    borderRadius: 'var(--radius-xl)',
                    border: '1px solid var(--border-subtle)',
                    boxShadow: 'var(--shadow-sm)',
                    backdropFilter: 'blur(10px)',
                    zIndex: 10
                }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                        <div style={{
                            width: '44px', height: '44px', background: 'var(--gradient-purple)',
                            borderRadius: '14px', display: 'flex', alignItems: 'center', justifyContent: 'center',
                            boxShadow: '0 8px 20px rgba(139, 127, 244, 0.3)',
                            position: 'relative'
                        }}>
                            <Sparkles size={22} color="white" />
                            <div style={{
                                position: 'absolute', top: '-4px', right: '-4px',
                                width: '12px', height: '12px', background: 'var(--accent-green)',
                                borderRadius: '50%', border: '2px solid white'
                            }} />
                        </div>
                        <div>
                            <h2 style={{ fontSize: '1.125rem', fontWeight: '800', letterSpacing: '-0.01em' }}>Strategic Advisor</h2>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                                <span style={{ fontSize: '0.65rem', fontWeight: '800', color: 'var(--text-tertiary)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>AI Growth Consultant • Active</span>
                            </div>
                        </div>
                    </div>

                    <div style={{
                        display: 'flex',
                        background: 'var(--bg-tertiary)',
                        padding: '0.35rem',
                        borderRadius: 'var(--radius-lg)',
                        border: '1px solid var(--border-subtle)'
                    }}>
                        {[
                            { id: 'chat', label: 'Consult', icon: MessageSquare },
                            { id: 'roadmap', label: 'Strategy', icon: Map },
                            { id: 'memory', label: 'DNA', icon: History }
                        ].map(tab => (
                            <button
                                key={tab.id}
                                onClick={() => setActiveTab(tab.id)}
                                style={{
                                    padding: '0.6rem 1.25rem',
                                    borderRadius: 'var(--radius-md)',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '0.6rem',
                                    fontSize: '0.85rem',
                                    fontWeight: '700',
                                    transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                                    background: activeTab === tab.id ? 'white' : 'transparent',
                                    color: activeTab === tab.id ? 'var(--accent-purple)' : 'var(--text-secondary)',
                                    border: 'none',
                                    boxShadow: activeTab === tab.id ? 'var(--shadow-md)' : 'none',
                                    cursor: 'pointer'
                                }}
                            >
                                <tab.icon size={16} />
                                {tab.label}
                            </button>
                        ))}

                        <div style={{ width: '1px', background: 'var(--border-subtle)', margin: '0 0.5rem' }} />

                        <button
                            onClick={handleResetConversation}
                            title="Reset Conversation"
                            style={{
                                padding: '0.6rem',
                                borderRadius: 'var(--radius-md)',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                background: 'transparent',
                                color: 'var(--text-tertiary)',
                                border: 'none',
                                transition: 'all 0.2s',
                                cursor: 'pointer'
                            }}
                            onMouseEnter={(e) => {
                                e.currentTarget.style.color = 'var(--accent-coral)';
                                e.currentTarget.style.background = 'rgba(255, 107, 107, 0.1)';
                            }}
                            onMouseLeave={(e) => {
                                e.currentTarget.style.color = 'var(--text-tertiary)';
                                e.currentTarget.style.background = 'transparent';
                            }}
                        >
                            <RefreshCw size={16} />
                        </button>
                    </div>
                </div>

                <div className="card" style={{
                    flex: 1,
                    padding: 0,
                    overflow: 'hidden',
                    display: 'flex',
                    flexDirection: 'column',
                    minHeight: 0
                }}>
                    {/* CHAT INTERFACE */}
                    {activeTab === 'chat' && (
                        <>
                            <div style={{
                                flex: 1,
                                overflowY: 'auto',
                                padding: '2rem 2.5rem',
                                display: 'flex',
                                flexDirection: 'column',
                                background: 'linear-gradient(180deg, var(--bg-primary) 0%, var(--bg-secondary) 100%)',
                                minHeight: 0
                            }}>
                                <div style={{
                                    maxWidth: '720px',
                                    margin: '0 auto',
                                    width: '100%',
                                    display: 'flex',
                                    flexDirection: 'column',
                                    gap: '1.5rem'
                                }}>
                                    {messages.map((message, index) => (
                                        <div
                                            key={index}
                                            className={`animate-fade-in`}
                                            style={{
                                                display: 'flex',
                                                flexDirection: 'column',
                                                alignItems: message.type === 'user' ? 'flex-end' : 'flex-start',
                                                maxWidth: '75%',
                                                alignSelf: message.type === 'user' ? 'flex-end' : 'flex-start'
                                            }}
                                        >
                                            <div style={{
                                                display: 'flex',
                                                flexDirection: message.type === 'user' ? 'row-reverse' : 'row',
                                                gap: '0.75rem',
                                                alignItems: 'flex-start',
                                                width: '100%'
                                            }}>
                                                {message.type === 'ai' && (
                                                    <div style={{
                                                        width: '32px', height: '32px', background: 'var(--gradient-purple)',
                                                        borderRadius: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center',
                                                        flexShrink: 0, boxShadow: '0 4px 10px rgba(139, 127, 244, 0.2)',
                                                        marginTop: '0.25rem'
                                                    }}>
                                                        <Sparkles size={16} color="white" />
                                                    </div>
                                                )}
                                                <div style={{
                                                    padding: '1.25rem',
                                                    borderRadius: message.type === 'user' ? '20px 20px 4px 20px' : '20px 20px 20px 4px',
                                                    background: message.type === 'user' ? 'var(--gradient-purple)' : 'white',
                                                    color: message.type === 'user' ? 'white' : 'var(--text-primary)',
                                                    boxShadow: message.type === 'user' ? '0 10px 25px rgba(139, 127, 244, 0.2)' : 'var(--shadow-sm)',
                                                    fontSize: '0.95rem',
                                                    lineHeight: '1.6',
                                                    border: message.type === 'user' ? 'none' : '1px solid var(--border-subtle)',
                                                    maxWidth: '100%',
                                                    wordBreak: 'break-word',
                                                    overflowX: 'hidden',
                                                    flex: 1
                                                }}>
                                                    {message.content.split('\n').map((line, i) => (
                                                        <p key={i} style={{
                                                            marginBottom: line.trim() === '' ? '1rem' : '0.5rem',
                                                            display: line.trim() === '' ? 'block' : 'inline-block',
                                                            width: '100%'
                                                        }}>
                                                            {line}
                                                        </p>
                                                    ))}
                                                </div>
                                            </div>
                                            <div style={{
                                                marginTop: '0.5rem',
                                                fontSize: '0.7rem',
                                                fontWeight: '700',
                                                color: 'var(--text-tertiary)',
                                                textTransform: 'uppercase',
                                                display: 'flex',
                                                alignItems: 'center',
                                                gap: '0.5rem',
                                                padding: message.type === 'user' ? '0 0.5rem 0 0' : '0 0 0 3rem'
                                            }}>
                                                {message.type === 'ai' ? (message.consultantName || consultantPersonality) : 'You'}
                                                <span>•</span>
                                                {message.timestamp?.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                            </div>
                                        </div>
                                    ))}

                                    {isTyping && (
                                        <div style={{ alignSelf: 'flex-start', display: 'flex', gap: '0.5rem', padding: '1rem', background: 'var(--bg-tertiary)', borderRadius: '12px' }}>
                                            <div className="typing-dot" />
                                            <div className="typing-dot" style={{ animationDelay: '0.2s' }} />
                                            <div className="typing-dot" style={{ animationDelay: '0.4s' }} />
                                        </div>
                                    )}

                                    {messages.length <= 1 && !isTyping && intelligence?.strategic_recommendations?.immediate_actions && (
                                        <div style={{ marginTop: 'auto', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                                            <p style={{ fontSize: '0.8125rem', fontWeight: '700', color: 'var(--text-tertiary)', textTransform: 'uppercase' }}>Recommended Actions</p>
                                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
                                                {intelligence.strategic_recommendations.immediate_actions.map((action, i) => (
                                                    <button
                                                        key={i}
                                                        onClick={() => handleSendMessage(action)}
                                                        style={{
                                                            padding: '0.8rem 1.5rem',
                                                            background: 'white',
                                                            border: '1px solid var(--border-color)',
                                                            borderRadius: 'var(--radius-full)',
                                                            fontSize: '0.8125rem',
                                                            color: 'var(--text-primary)',
                                                            fontWeight: '700',
                                                            display: 'flex',
                                                            alignItems: 'center',
                                                            gap: '0.75rem',
                                                            transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                                                            cursor: 'pointer',
                                                            boxShadow: 'var(--shadow-sm)'
                                                        }}
                                                        onMouseEnter={(e) => {
                                                            e.currentTarget.style.borderColor = 'var(--accent-purple)';
                                                            e.currentTarget.style.color = 'var(--accent-purple)';
                                                            e.currentTarget.style.transform = 'translateY(-2px) scale(1.02)';
                                                            e.currentTarget.style.boxShadow = 'var(--shadow-md)';
                                                        }}
                                                        onMouseLeave={(e) => {
                                                            e.currentTarget.style.borderColor = 'var(--border-color)';
                                                            e.currentTarget.style.color = 'var(--text-primary)';
                                                            e.currentTarget.style.transform = 'translateY(0) scale(1)';
                                                            e.currentTarget.style.boxShadow = 'var(--shadow-sm)';
                                                        }}
                                                    >
                                                        <Zap size={14} style={{ color: 'var(--accent-purple)' }} />
                                                        {action.length > 50 ? action.substring(0, 50) + '...' : action}
                                                    </button>
                                                ))}
                                            </div>
                                        </div>
                                    )}
                                    <div ref={messagesEndRef} />
                                </div>
                            </div>

                            {/* Chat Input Area */}
                            <div style={{ padding: '1.5rem', borderTop: '1px solid var(--border-subtle)', background: 'var(--bg-primary)' }}>
                                <div style={{ maxWidth: '720px', margin: '0 auto', width: '100%', display: 'flex', gap: '1rem', alignItems: 'center' }}>
                                    <div style={{ flex: 1, position: 'relative' }}>
                                        <input
                                            type="text"
                                            placeholder="Discuss strategy, ask for script repairs, or request a new roadmap..."
                                            value={inputText}
                                            onChange={(e) => setInputText(e.target.value)}
                                            onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
                                            className="input"
                                            style={{ height: '56px', borderRadius: '28px', paddingLeft: '1.5rem', paddingRight: '4rem' }}
                                        />
                                        <button
                                            onClick={() => handleSendMessage()}
                                            disabled={isTyping || !inputText.trim()}
                                            style={{
                                                position: 'absolute', right: '8px', top: '8px',
                                                width: '40px', height: '40px', borderRadius: '50%',
                                                background: 'var(--gradient-purple)', color: 'white',
                                                border: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center',
                                                cursor: (isTyping || !inputText.trim()) ? 'default' : 'pointer',
                                                transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                                                opacity: (isTyping || !inputText.trim()) ? 0.6 : 1,
                                                boxShadow: (isTyping || !inputText.trim()) ? 'none' : '0 4px 10px rgba(139, 127, 244, 0.3)'
                                            }}
                                            onMouseEnter={(e) => {
                                                if (!isTyping && inputText.trim()) {
                                                    e.currentTarget.style.transform = 'scale(1.1) rotate(5deg)';
                                                }
                                            }}
                                            onMouseLeave={(e) => {
                                                e.currentTarget.style.transform = 'scale(1) rotate(0deg)';
                                            }}
                                        >
                                            <Send size={18} />
                                        </button>
                                    </div>
                                </div>
                            </div>
                        </>
                    )}

                    {/* ROADMAP TAB */}
                    {activeTab === 'roadmap' && (
                        <div style={{
                            flex: 1,
                            padding: '2rem',
                            overflowY: 'auto',
                            minHeight: 0
                        }}>
                            <div style={{ maxWidth: '900px', margin: '0 auto' }}>
                                {!roadmap ? (
                                    <div style={{ textAlign: 'center', padding: '4rem 2rem' }}>
                                        <div style={{
                                            width: '120px', height: '120px', background: 'var(--bg-tertiary)', borderRadius: '50%',
                                            margin: '0 auto 2rem', display: 'flex', alignItems: 'center', justifyContent: 'center'
                                        }}>
                                            <Map size={60} style={{ color: 'var(--accent-purple)', opacity: 0.3 }} />
                                        </div>
                                        <h2 style={{ fontSize: '1.75rem', fontWeight: '800', marginBottom: '1rem' }}>Initiate Strategic Roadmap</h2>
                                        <p style={{ color: 'var(--text-tertiary)', marginBottom: '2.5rem', maxWidth: '500px', margin: '0 auto 2.5rem' }}>
                                            Tell me your primary objective for the next 90 days, and I'll architect a phased execution plan based on your current DNA and channel stats.
                                        </p>
                                        <div style={{ maxWidth: '600px', margin: '0 auto', display: 'flex', gap: '0.5rem', background: 'white', padding: '0.5rem', borderRadius: '40px', border: '1px solid var(--border-color)', boxShadow: 'var(--shadow-lg)' }}>
                                            <input
                                                value={roadmapGoal}
                                                onChange={(e) => setRoadmapGoal(e.target.value)}
                                                style={{ flex: 1, border: 'none', background: 'transparent', paddingLeft: '1.5rem', outline: 'none', color: 'var(--text-primary)', fontWeight: '600' }}
                                                placeholder="e.g., Scale to 100k views per video"
                                            />
                                            <button
                                                onClick={() => handleGenerateRoadmap(roadmapGoal)}
                                                className="btn btn-primary"
                                                disabled={generatingRoadmap}
                                                style={{ borderRadius: '30px', padding: '0 2rem' }}
                                            >
                                                {generatingRoadmap ? <Loader2 className="animate-spin" /> : 'Engineer Plan'}
                                            </button>
                                        </div>
                                    </div>
                                ) : (
                                    <div className="animate-fade-in">
                                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '3rem' }}>
                                            <div>
                                                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--accent-purple)', fontWeight: '800', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: '0.5rem' }}>
                                                    <Target size={14} /> Global Priority
                                                </div>
                                                <h2 style={{ fontSize: '2.25rem', fontWeight: '800' }}>{roadmap.title}</h2>
                                            </div>
                                            <button className="btn btn-secondary">Export PDF</button>
                                        </div>

                                        {/* Phases Grid */}
                                        <div style={{ display: 'flex', flexDirection: 'column', gap: '2.5rem' }}>
                                            {/* Current Phase */}
                                            <div style={{
                                                padding: '2.5rem',
                                                background: 'var(--bg-tertiary)',
                                                borderRadius: '24px',
                                                border: '1px solid var(--accent-purple-light)',
                                                boxShadow: '0 20px 40px rgba(0,0,0,0.05)',
                                                position: 'relative',
                                                overflow: 'hidden'
                                            }}>
                                                <div style={{ position: 'absolute', top: 0, right: 0, padding: '0.75rem 1.5rem', background: 'var(--accent-purple)', color: 'white', fontWeight: '800', fontSize: '0.75rem', borderRadius: '0 0 0 16px' }}>
                                                    ACTIVE PHASE
                                                </div>
                                                <div style={{ marginBottom: '2rem' }}>
                                                    <h3 style={{ fontSize: '1.5rem', fontWeight: '800', marginBottom: '0.5rem' }}>Phase 01: {roadmap.current_phase.name}</h3>
                                                    <div className="progress-bar" style={{ height: '8px', background: 'var(--border-subtle)', maxWidth: '400px' }}>
                                                        <div className="progress-fill" style={{ width: '35%', background: 'var(--accent-purple)' }} />
                                                    </div>
                                                </div>

                                                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '3rem' }}>
                                                    <div>
                                                        <h4 style={{ fontSize: '0.75rem', fontWeight: '800', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: '1.25rem', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.5rem' }}>Strategic Milestones</h4>
                                                        <ul style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                                            {roadmap.current_phase.goals.map((g, i) => (
                                                                <li key={i} style={{ display: 'flex', gap: '1rem', fontSize: '1rem', fontWeight: '600' }}>
                                                                    <ShieldCheck size={20} style={{ color: 'var(--accent-green)', flexShrink: 0 }} />
                                                                    {g}
                                                                </li>
                                                            ))}
                                                        </ul>
                                                    </div>
                                                    <div>
                                                        <h4 style={{ fontSize: '0.75rem', fontWeight: '800', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: '1.25rem', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.5rem' }}>Action Protocol</h4>
                                                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                                                            {roadmap.current_phase.tasks.map((t, i) => (
                                                                <div key={i} style={{ padding: '0.75rem 1rem', background: 'var(--bg-primary)', borderRadius: '12px', fontSize: '0.875rem', fontWeight: '600', display: 'flex', alignItems: 'center', gap: '0.75rem', border: '1px solid var(--border-subtle)' }}>
                                                                    <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'var(--accent-purple-light)' }} />
                                                                    {t}
                                                                </div>
                                                            ))}
                                                        </div>
                                                    </div>
                                                </div>
                                            </div>

                                            {/* Upcoming Phases */}
                                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.5rem' }}>
                                                {roadmap.upcoming_phases.map((phase, i) => (
                                                    <div key={i} style={{
                                                        padding: '2rem', background: 'var(--bg-secondary)', borderRadius: '20px',
                                                        border: '1px dashed var(--border-color)', opacity: 0.8,
                                                        transition: 'all 0.3s'
                                                    }}>
                                                        <div style={{ fontWeight: '800', color: 'var(--text-tertiary)', fontSize: '0.75rem', textTransform: 'uppercase', marginBottom: '1rem' }}>Phase 0{i + 2}</div>
                                                        <h4 style={{ fontWeight: '800', fontSize: '1.25rem', marginBottom: '1rem' }}>{phase.name}</h4>
                                                        <ul style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                                                            {phase.goals.slice(0, 2).map((g, j) => (
                                                                <li key={j} style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                                                    <ChevronRight size={14} /> {g}
                                                                </li>
                                                            ))}
                                                        </ul>
                                                    </div>
                                                ))}
                                            </div>
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    )}

                    {/* MEMORY / DNA TAB */}
                    {activeTab === 'memory' && (
                        <div style={{
                            flex: 1,
                            padding: '2.5rem',
                            overflowY: 'auto',
                            minHeight: 0
                        }}>
                            <div style={{ maxWidth: '900px', margin: '0 auto' }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '3rem' }}>
                                    <div>
                                        <h2 style={{ fontSize: '2rem', fontWeight: '800', marginBottom: '0.5rem' }}>Creator Intelligence DNA</h2>
                                        <p style={{ color: 'var(--text-secondary)', fontSize: '1.125rem' }}>Your unique voice profile synthesized from {memory?.total_interactions || 0} interactions.</p>
                                    </div>
                                    <div style={{ textAlign: 'right', display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '0.5rem' }}>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                                            <button
                                                onClick={async () => {
                                                    if (window.confirm('Wipe your Creator DNA? This will reset all personalization and analysis based on your history.')) {
                                                        try {
                                                            await coachAPI.clearMemory();
                                                            await intelligenceAPI.reset();
                                                            window.location.reload();
                                                        } catch (err) {
                                                            console.error('Reset failed:', err);
                                                        }
                                                    }
                                                }}
                                                style={{
                                                    padding: '0.4rem 0.8rem',
                                                    fontSize: '0.65rem',
                                                    fontWeight: '800',
                                                    color: 'var(--text-tertiary)',
                                                    border: '1px solid var(--border-subtle)',
                                                    borderRadius: '8px',
                                                    background: 'transparent',
                                                    cursor: 'pointer',
                                                    textTransform: 'uppercase'
                                                }}
                                            >
                                                Reset DNA
                                            </button>
                                            <div style={{ textAlign: 'right' }}>
                                                <div style={{ fontSize: '2.5rem', fontWeight: '800', color: 'var(--accent-purple)', lineHeight: 1 }}>{Math.min(5, Math.floor((memory?.total_interactions || 0) / 10) + 1)}</div>
                                                <div style={{ fontSize: '0.75rem', fontWeight: '800', color: 'var(--text-tertiary)', textTransform: 'uppercase' }}>Strategic Rank</div>
                                            </div>
                                        </div>
                                    </div>
                                </div>

                                {loadingContext ? (
                                    <div style={{ display: 'flex', height: '200px', alignItems: 'center', justifyContent: 'center' }}>
                                        <RefreshCw className="animate-spin" size={32} style={{ color: 'var(--accent-purple)' }} />
                                    </div>
                                ) : !memory || memory.dna_status === 'empty' ? (
                                    <div style={{ padding: '4rem', background: 'var(--bg-tertiary)', borderRadius: '24px', textAlign: 'center', border: '1px dashed var(--border-color)' }}>
                                        <Brain size={48} style={{ color: 'var(--accent-purple)', opacity: 0.3, marginBottom: '1.5rem' }} />
                                        <p style={{ fontWeight: '600', color: 'var(--text-secondary)' }}>I'm still mapping your creative signature. Continue the strategic dialogue to build your profile.</p>
                                    </div>
                                ) : (
                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '1.5rem' }}>
                                        {/* Voice Box */}
                                        <div className="card glass" style={{ padding: '2rem', border: '1px solid var(--border-subtle)', background: 'linear-gradient(135deg, white 0%, var(--bg-tertiary) 100%)' }}>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.5rem' }}>
                                                <div style={{ width: '44px', height: '44px', background: 'var(--accent-yellow-light)', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                                    <Zap size={22} style={{ color: 'var(--accent-yellow)' }} />
                                                </div>
                                                <h3 style={{ fontWeight: '800', fontSize: '1.125rem' }}>Linguistic DNA</h3>
                                            </div>
                                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.75rem' }}>
                                                {Object.entries(memory.voice_profile || {}).length === 0 && (
                                                    <div style={{ gridColumn: '1 / -1', padding: '1rem', borderRadius: '12px', background: 'var(--bg-secondary)', border: '1px dashed var(--border-color)', color: 'var(--text-secondary)' }}>
                                                        No linguistic profile signals collected yet.
                                                    </div>
                                                )}
                                                {Object.entries(memory.voice_profile || {}).map(([k, v]) => (
                                                    <div key={k} style={{ padding: '1rem', background: 'white', borderRadius: '12px', border: '1px solid var(--border-subtle)', boxShadow: 'var(--shadow-sm)' }}>
                                                        <span style={{ fontSize: '0.65rem', fontWeight: '800', color: 'var(--text-tertiary)', textTransform: 'uppercase', display: 'block', marginBottom: '0.25rem' }}>{k}</span>
                                                        <span style={{ fontWeight: '700', fontSize: '0.9375rem' }}>{String(v)}</span>
                                                    </div>
                                                ))}
                                            </div>
                                        </div>

                                        {/* Content Pillars */}
                                        <div className="card" style={{ padding: '2rem', border: '1px solid var(--border-subtle)' }}>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.5rem' }}>
                                                <div style={{ width: '40px', height: '40px', background: 'var(--accent-purple-light)', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                                    <Layout size={20} style={{ color: 'var(--accent-purple)' }} />
                                                </div>
                                                <h3 style={{ fontWeight: '800', fontSize: '1.125rem' }}>Brand Pillars</h3>
                                            </div>
                                            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                                                {(!memory.content_pillars || memory.content_pillars.length === 0) && (
                                                    <div style={{ padding: '0.875rem 1rem', background: 'var(--bg-secondary)', borderRadius: '12px', border: '1px dashed var(--border-color)', color: 'var(--text-secondary)' }}>
                                                        Pillars will populate as you continue consultations.
                                                    </div>
                                                )}
                                                {(memory.content_pillars || []).map((p, i) => (
                                                    <div key={i} style={{ padding: '0.75rem 1rem', background: 'var(--bg-secondary)', borderRadius: '12px', fontSize: '0.9375rem', fontWeight: '600', borderLeft: '4px solid var(--accent-purple)' }}>
                                                        {p}
                                                    </div>
                                                ))}
                                            </div>
                                        </div>

                                        {/* Strengths Radar */}
                                        <div className="card" style={{ padding: '2rem', border: '1px solid var(--border-subtle)' }}>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.5rem' }}>
                                                <div style={{ width: '40px', height: '40px', background: 'var(--accent-green-light)', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                                    <ShieldCheck size={20} style={{ color: 'var(--accent-green)' }} />
                                                </div>
                                                <h3 style={{ fontWeight: '800', fontSize: '1.125rem' }}>Battle-Tested Strengths</h3>
                                            </div>
                                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
                                                {Object.keys(memory.strengths || {}).length === 0 && (
                                                    <div style={{ padding: '0.875rem 1rem', borderRadius: '12px', border: '1px dashed var(--border-color)', color: 'var(--text-secondary)' }}>
                                                        Strengths will appear after enough analyzed interactions.
                                                    </div>
                                                )}
                                                {Object.keys(memory.strengths || {}).map((s, i) => (
                                                    <div key={i} style={{ padding: '0.5rem 1rem', background: 'rgba(72, 199, 142, 0.1)', borderRadius: '30px', color: 'var(--accent-green-dark)', fontWeight: '700', fontSize: '0.8125rem', border: '1px solid rgba(72, 199, 142, 0.2)' }}>
                                                        {s}
                                                    </div>
                                                ))}
                                            </div>
                                        </div>

                                        {/* IQ Score */}
                                        <div className="card" style={{
                                            padding: '2rem',
                                            background: 'var(--gradient-purple)',
                                            color: 'white',
                                            border: 'none',
                                            position: 'relative',
                                            overflow: 'hidden',
                                            gridColumn: 'span 2'
                                        }}>
                                            <div style={{ position: 'absolute', top: '-20px', right: '-20px', width: '150px', height: '150px', background: 'rgba(255,255,255,0.1)', borderRadius: '50%' }}></div>
                                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem', position: 'relative' }}>
                                                <div style={{ width: '50px', height: '50px', background: 'rgba(255,255,255,0.2)', borderRadius: '14px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                                    <Brain size={24} />
                                                </div>
                                                <span style={{ fontSize: '0.7rem', fontWeight: '800', opacity: 0.9, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Memory Confidence</span>
                                            </div>
                                            <div style={{ fontSize: '3.5rem', fontWeight: '900', letterSpacing: '-0.04em', lineHeight: 1, marginBottom: '0.5rem' }}>{Math.min(100, (memory.total_interactions || 0) * 5 + 20)}%</div>
                                            <p style={{ fontWeight: '700', fontSize: '1rem', opacity: 0.9 }}>Intelligence Sync Status</p>
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    )}
                </div>
            </div>

            {/* Right Panel: Side Intelligence Dashboard */}
            <div style={{
                display: 'flex',
                flexDirection: 'column',
                gap: '1rem',
                height: '100%',
                overflowY: 'auto',
                paddingRight: '4px'
            }}>
                {/* Consultant Profile */}
                <div className="card glass" style={{ padding: '2rem', textAlign: 'center', position: 'relative', overflow: 'hidden', border: '1px solid var(--accent-purple-light)' }}>
                    <div className="logo-glow" style={{ position: 'absolute', top: '-50px', left: '50%', transform: 'translateX(-50%)', opacity: 0.15 }}></div>
                    <div style={{
                        width: '100px', height: '100px', borderRadius: '24px', background: 'var(--bg-tertiary)',
                        margin: '0 auto 1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'center',
                        position: 'relative', border: '1px solid var(--border-color)',
                        padding: '8px', transform: 'rotate(-5deg)'
                    }}>
                        <div style={{
                            width: '100%', height: '100%', borderRadius: '18px',
                            background: 'var(--gradient-purple)', display: 'flex',
                            alignItems: 'center', justifyContent: 'center',
                            boxShadow: '0 10px 20px rgba(139, 127, 244, 0.3)'
                        }}>
                            <Sparkles size={48} color="white" />
                        </div>
                        <div style={{
                            position: 'absolute', bottom: '-8px', right: '-8px',
                            width: '32px', height: '32px', background: 'var(--accent-green)',
                            borderRadius: '50%', border: '4px solid white',
                            display: 'flex', alignItems: 'center', justifyContent: 'center',
                            boxShadow: 'var(--shadow-sm)'
                        }}>
                            <ShieldCheck size={16} color="white" />
                        </div>
                    </div>
                    <h3 style={{ fontSize: '1.25rem', fontWeight: '800', marginBottom: '0.25rem' }}>{consultantPersonality}</h3>
                    <div style={{ display: 'inline-flex', padding: '0.25rem 0.75rem', background: 'var(--accent-purple-light)', borderRadius: '20px', color: 'var(--accent-purple)', fontSize: '0.65rem', fontWeight: '800', textTransform: 'uppercase', letterSpacing: '0.1em' }}>
                        Strategic Neural Link Active
                    </div>
                </div>

                {/* Growth Intelligence Score */}
                {intelligence && (
                    <div className="card" style={{ padding: '1.5rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.5rem' }}>
                            <div style={{ width: '32px', height: '32px', background: 'var(--bg-tertiary)', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                <Award size={18} style={{ color: 'var(--accent-purple)' }} />
                            </div>
                            <h4 style={{ fontSize: '0.875rem', fontWeight: '800', textTransform: 'uppercase' }}>Creator Intelligence</h4>
                        </div>

                        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                            <div style={{ padding: '1.25rem', background: 'var(--bg-tertiary)', borderRadius: 'var(--radius-lg)', border: '1px solid var(--border-subtle)' }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.75rem', alignItems: 'flex-end' }}>
                                    <span style={{ fontSize: '0.75rem', fontWeight: '800', color: 'var(--text-tertiary)', textTransform: 'uppercase' }}>Channel Health</span>
                                    <span style={{ fontSize: '1.5rem', fontWeight: '900', color: 'var(--text-primary)', lineHeight: 1 }}>{Math.round(intelligence.health_score)}%</span>
                                </div>
                                <div className="progress-bar" style={{ height: '8px', background: 'rgba(0,0,0,0.05)' }}>
                                    <div className="progress-fill" style={{
                                        width: `${intelligence.health_score}%`,
                                        background: intelligence.health_score > 70 ? 'var(--accent-green)' : 'var(--accent-yellow)',
                                        boxShadow: '0 0 10px rgba(82, 217, 163, 0.3)'
                                    }} />
                                </div>
                            </div>

                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                                <div style={{ padding: '1rem', background: 'var(--bg-tertiary)', borderRadius: '12px', border: '1px solid var(--border-subtle)' }}>
                                    <div style={{ fontSize: '0.65rem', fontWeight: '800', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: '0.25rem' }}>Growth Velocity</div>
                                    <div style={{ fontSize: '1.125rem', fontWeight: '800', color: intelligence.growth_forecasting?.velocity >= 0 ? 'var(--accent-green)' : 'var(--accent-coral)', display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                                        {intelligence.growth_forecasting?.velocity >= 0 ? <TrendingUp size={16} /> : <TrendingDown size={16} />}
                                        {Math.abs(Math.round(intelligence.growth_forecasting?.velocity || 0))}%
                                    </div>
                                </div>
                                <div style={{ padding: '1rem', background: 'var(--bg-tertiary)', borderRadius: '12px', border: '1px solid var(--border-subtle)' }}>
                                    <div style={{ fontSize: '0.65rem', fontWeight: '800', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: '0.25rem' }}>Monetization</div>
                                    <div style={{ fontSize: '1.125rem', fontWeight: '800', color: 'var(--accent-purple)' }}>
                                        {Math.round(intelligence.revenue_intelligence?.monetization_readiness || 0)}%
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                )}

                {/* Optimal Windows */}
                {intelligence?.posting_optimization && (
                    <div className="card" style={{ padding: '1.5rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.5rem' }}>
                            <div style={{ width: '32px', height: '32px', background: 'var(--bg-tertiary)', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                <Clock size={18} style={{ color: 'var(--accent-blue)' }} />
                            </div>
                            <h4 style={{ fontSize: '0.875rem', fontWeight: '800', textTransform: 'uppercase' }}>Posting Windows</h4>
                        </div>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                            {intelligence.posting_optimization.optimal_times.slice(0, 3).map((win, i) => (
                                <div key={i} style={{
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    alignItems: 'center',
                                    padding: '1rem',
                                    background: 'white',
                                    borderRadius: '16px',
                                    border: '1px solid var(--border-subtle)',
                                    transition: 'transform 0.2s',
                                    cursor: 'default'
                                }}
                                    onMouseEnter={(e) => e.currentTarget.style.transform = 'translateX(4px)'}
                                    onMouseLeave={(e) => e.currentTarget.style.transform = 'translateX(0)'}
                                >
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                                        <div style={{ width: '32px', height: '32px', borderRadius: '8px', background: 'var(--bg-tertiary)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                            <Calendar size={14} style={{ color: 'var(--accent-purple)' }} />
                                        </div>
                                        <span style={{ fontSize: '0.875rem', fontWeight: '700' }}>{win.day}</span>
                                    </div>
                                    <span style={{ fontSize: '0.85rem', fontWeight: '800', color: 'var(--accent-purple)' }}>
                                        {win.hour}:00
                                    </span>
                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {/* Biggest Opportunity */}
                {intelligence?.strategic_recommendations?.biggest_opportunity && (
                    <div className="card" style={{ padding: '1.5rem', background: 'var(--bg-tertiary)', border: '1px solid var(--accent-purple-light)' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
                            <div style={{ width: '32px', height: '32px', background: 'var(--accent-purple)', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                <Target size={18} color="white" />
                            </div>
                            <h4 style={{ fontSize: '0.875rem', fontWeight: '800', textTransform: 'uppercase' }}>Focus Priority</h4>
                        </div>
                        <div style={{ padding: '1.25rem', background: 'white', borderRadius: '14px', border: '1px solid var(--accent-purple-light)', marginBottom: '1rem', boxShadow: 'var(--shadow-sm)' }}>
                            <p style={{ fontSize: '0.95rem', fontWeight: '800', color: 'var(--text-primary)', lineHeight: 1.4 }}>{intelligence.strategic_recommendations.biggest_opportunity}</p>
                        </div>
                        <button
                            onClick={() => handleSendMessage(`Analyze strategy for: ${intelligence.strategic_recommendations.biggest_opportunity}`)}
                            className="btn btn-primary"
                            style={{ width: '100%', borderRadius: '12px', height: '48px' }}
                        >
                            Engineer Protocol <ArrowRight size={16} />
                        </button>
                    </div>
                )}
            </div>

            <style>{`
                .typing-dot {
                    width: 6px;
                    height: 6px;
                    background: var(--text-tertiary);
                    border-radius: 50%;
                    animation: typing-blink 1.4s infinite ease-in-out;
                }
                @keyframes typing-blink {
                    0%, 100% { opacity: 0.2; transform: scale(1); }
                    50% { opacity: 1; transform: scale(1.2); }
                }
                .btn-ghost:hover {
                    background: transparent !important;
                    text-decoration: underline;
                }
                * {
                    scroll-behavior: smooth;
                }
                ::-webkit-scrollbar {
                    width: 8px;
                    height: 8px;
                }
                ::-webkit-scrollbar-track {
                    background: var(--bg-tertiary);
                    border-radius: 10px;
                }
                ::-webkit-scrollbar-thumb {
                    background: var(--border-color);
                    border-radius: 10px;
                    transition: background 0.2s;
                }
                ::-webkit-scrollbar-thumb:hover {
                    background: var(--accent-purple);
                }
            `}</style>
        </div>
    );
};

export default AICoach;
