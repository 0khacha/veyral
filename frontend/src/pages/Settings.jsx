/**
 * VEYRAL Settings Page
 * 
 * Account management, API usage, plan limits,
 * billing readiness, and feature toggles.
 */

import React, { useState, useEffect } from 'react';
import {
    Settings as SettingsIcon, User, CreditCard, Key, Shield,
    Bell, Zap, BarChart3, Globe, LogOut, ChevronRight,
    Check, AlertCircle, Star, Crown, RefreshCw
} from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

const Settings = () => {
    const { user, logout, updateProfile } = useAuth();
    const [activeTab, setActiveTab] = useState('account');
    const [saving, setSaving] = useState(false);
    const [saved, setSaved] = useState(false);
    const [formData, setFormData] = useState({
        full_name: user?.full_name || '',
        gender: user?.gender || 'neutral'
    });

    useEffect(() => {
        if (user) {
            setFormData({
                full_name: user.full_name || '',
                gender: user.gender || 'neutral'
            });
        }
    }, [user]);

    const creditsUsed = user?.ai_credits_used_total || 0;
    const creditsRemaining = user?.ai_credits || 50;
    const totalCredits = creditsUsed + creditsRemaining;

    const tabs = [
        { id: 'account', label: 'Account', icon: User },
        { id: 'usage', label: 'API Usage', icon: BarChart3 },
        { id: 'billing', label: 'Plan & Billing', icon: CreditCard },
        { id: 'integrations', label: 'Integrations', icon: Globe },
        { id: 'notifications', label: 'Notifications', icon: Bell },
        { id: 'security', label: 'Security', icon: Shield },
    ];

    const handleSave = async () => {
        setSaving(true);
        try {
            await updateProfile(formData);
            setSaved(true);
            setTimeout(() => setSaved(false), 2000);
        } catch (error) {
            console.error("Failed to update profile:", error);
        } finally {
            setSaving(false);
        }
    };

    const getAvatarUrl = (email, gender) => {
        let params = `seed=${email || 'VU'}&mouth=smile&skinColor=edb98a,ffdbac,f8d25c,d08b5b&backgroundType=gradientLinear&backgroundColor=b6e3f4,c0aede`;
        if (gender === 'male') {
            params += '&top=shortFlat,shortRound,turban&facialHairProbability=20';
        } else if (gender === 'female') {
            params += '&top=longButNotTooLong,bob,curly,straight01&facialHairProbability=0';
        }
        return `https://api.dicebear.com/9.x/avataaars/svg?${params}`;
    };

    const renderAccountTab = () => (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            {/* Profile Section */}
            <div className="card" style={{ padding: '2rem' }}>
                <h3 style={{ fontSize: '1.125rem', fontWeight: '700', marginBottom: '1.5rem' }}>Profile</h3>
                <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem', marginBottom: '2rem' }}>
                    <div style={{
                        width: '72px', height: '72px', borderRadius: '50%',
                        overflow: 'hidden',
                        background: 'var(--bg-tertiary)',
                        border: '2px solid var(--border-color)',
                        display: 'flex', alignItems: 'center', justifyContent: 'center'
                    }}>
                        <img
                            src={getAvatarUrl(user?.email, formData.gender)}
                            alt="Profile"
                            style={{
                                width: '100%',
                                height: '100%',
                                objectFit: 'cover'
                            }}
                        />
                    </div>
                    <div>
                        <h4 style={{ fontWeight: '700', fontSize: '1.125rem' }}>
                            {(user?.full_name || user?.email?.split('@')[0] || 'Creator').charAt(0).toUpperCase() + (user?.full_name || user?.email?.split('@')[0] || 'Creator').slice(1)}
                        </h4>
                        <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
                            {user?.email || 'creator@veyral.ai'}
                        </p>
                        <span className="badge badge-purple" style={{ marginTop: '0.5rem' }}>
                            <Star size={10} /> Pro Creator
                        </span>
                    </div>
                </div>

                <div style={{ display: 'grid', gap: '1rem' }}>
                    <div>
                        <label style={{ display: 'block', fontSize: '0.8125rem', fontWeight: '600', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                            Email Address
                        </label>
                        <input className="input" value={user?.email || ''} disabled style={{ opacity: 0.7 }} />
                    </div>
                    <div>
                        <label style={{ display: 'block', fontSize: '0.8125rem', fontWeight: '600', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                            Display Name
                        </label>
                        <input
                            className="input"
                            value={formData.full_name}
                            onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                            placeholder="Your display name"
                        />
                    </div>
                    <div>
                        <label style={{ display: 'block', fontSize: '0.8125rem', fontWeight: '600', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                            Character Preference (Gender/Style)
                        </label>
                        <div style={{ display: 'flex', gap: '0.5rem' }}>
                            {['neutral', 'male', 'female'].map((g) => (
                                <button
                                    key={g}
                                    type="button"
                                    onClick={() => setFormData({ ...formData, gender: g })}
                                    style={{
                                        flex: 1,
                                        padding: '0.625rem',
                                        borderRadius: 'var(--radius-md)',
                                        border: '1.5px solid',
                                        borderColor: formData.gender === g ? 'var(--accent-purple)' : 'var(--border-color)',
                                        background: formData.gender === g ? 'var(--accent-purple-light)' : 'transparent',
                                        color: formData.gender === g ? 'var(--accent-purple)' : 'var(--text-secondary)',
                                        fontWeight: '600',
                                        fontSize: '0.875rem',
                                        cursor: 'pointer',
                                        textTransform: 'capitalize',
                                        transition: 'all 0.2s'
                                    }}
                                >
                                    {g}
                                </button>
                            ))}
                        </div>
                        <p style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)', marginTop: '0.5rem' }}>
                            This customizes your default avatar look.
                        </p>
                    </div>
                    <div>
                        <label style={{ display: 'block', fontSize: '0.8125rem', fontWeight: '600', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                            Content Niche
                        </label>
                        <select className="input">
                            <option>General</option>
                            <option>Technology</option>
                            <option>Fashion</option>
                            <option>Gaming</option>
                            <option>Fitness</option>
                            <option>Education</option>
                            <option>Comedy</option>
                            <option>Music</option>
                        </select>
                    </div>
                </div>
            </div>

            <button className="btn btn-primary" onClick={handleSave} style={{ alignSelf: 'flex-end' }}>
                {saving ? <RefreshCw size={16} className="animate-spin" /> : saved ? <><Check size={16} /> Saved!</> : 'Save Changes'}
            </button>
        </div>
    );

    const renderUsageTab = () => (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            {/* Credits Overview */}
            <div className="card" style={{ padding: '2rem' }}>
                <h3 style={{ fontSize: '1.125rem', fontWeight: '700', marginBottom: '1.5rem' }}>AI Credits Usage</h3>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1.5rem', marginBottom: '2rem' }}>
                    <div className="stat-card" style={{ textAlign: 'center' }}>
                        <div style={{
                            fontFamily: 'Space Grotesk', fontSize: '2rem', fontWeight: '700',
                            color: 'var(--accent-purple)'
                        }}>
                            {creditsRemaining}
                        </div>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)', fontWeight: '600', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                            Credits Left
                        </div>
                    </div>
                    <div className="stat-card" style={{ textAlign: 'center' }}>
                        <div style={{
                            fontFamily: 'Space Grotesk', fontSize: '2rem', fontWeight: '700',
                            color: 'var(--accent-blue)'
                        }}>
                            {creditsUsed}
                        </div>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)', fontWeight: '600', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                            Total Used
                        </div>
                    </div>
                    <div className="stat-card" style={{ textAlign: 'center' }}>
                        <div style={{
                            fontFamily: 'Space Grotesk', fontSize: '2rem', fontWeight: '700',
                            color: 'var(--accent-green)'
                        }}>
                            {totalCredits}
                        </div>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)', fontWeight: '600', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                            Total Allocated
                        </div>
                    </div>
                </div>

                {/* Credits Progress */}
                <div style={{ marginBottom: '1rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                        <span style={{ fontSize: '0.8125rem', fontWeight: '600' }}>Monthly Usage</span>
                        <span style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)' }}>
                            {creditsUsed} / {totalCredits} credits
                        </span>
                    </div>
                    <div className="progress-bar">
                        <div className="progress-fill progress-purple"
                            style={{ width: totalCredits > 0 ? `${(creditsUsed / totalCredits) * 100}%` : '0%' }}
                        />
                    </div>
                </div>

                <p style={{ fontSize: '0.8125rem', color: 'var(--text-tertiary)' }}>
                    Credits reset on the 1st of each month. Share viral videos to earn bonus credits!
                </p>
            </div>

            {/* API Usage Breakdown */}
            <div className="card" style={{ padding: '2rem' }}>
                <h3 style={{ fontSize: '1.125rem', fontWeight: '700', marginBottom: '1.5rem' }}>Feature Usage</h3>
                {[
                    { name: 'Video Analysis', cost: '1 credit each', icon: BarChart3, color: 'var(--accent-purple)' },
                    { name: 'AI Coach Chat', cost: 'Free', icon: Zap, color: 'var(--accent-green)' },
                    { name: 'Trend Intelligence', cost: 'Free', icon: Globe, color: 'var(--accent-blue)' },
                    { name: 'Script Generation', cost: '1 credit each', icon: Key, color: 'var(--accent-coral)' },
                ].map((feature, i) => (
                    <div key={i} style={{
                        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                        padding: '1rem 0', borderBottom: i < 3 ? '1px solid var(--border-subtle)' : 'none'
                    }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                            <div style={{
                                width: '36px', height: '36px', borderRadius: 'var(--radius-sm)',
                                background: feature.color + '15', color: feature.color,
                                display: 'flex', alignItems: 'center', justifyContent: 'center'
                            }}>
                                <feature.icon size={18} />
                            </div>
                            <span style={{ fontWeight: '600', fontSize: '0.9375rem' }}>{feature.name}</span>
                        </div>
                        <span style={{
                            fontSize: '0.8125rem', fontWeight: '600',
                            color: feature.cost === 'Free' ? 'var(--accent-green)' : 'var(--text-secondary)'
                        }}>
                            {feature.cost}
                        </span>
                    </div>
                ))}
            </div>
        </div>
    );

    const renderBillingTab = () => (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            {/* Current Plan */}
            <div className="card" style={{
                padding: '2rem',
                background: 'linear-gradient(135deg, rgba(139, 127, 244, 0.05), rgba(74, 157, 255, 0.05))',
                border: '1px solid var(--accent-purple-light)'
            }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                    <div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
                            <Crown size={20} style={{ color: 'var(--accent-purple)' }} />
                            <h3 style={{ fontSize: '1.25rem', fontWeight: '700' }}>Free Plan</h3>
                        </div>
                        <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginBottom: '1rem' }}>
                            You're on the free tier. Upgrade to unlock unlimited analyses and premium features.
                        </p>
                        <ul style={{ listStyle: 'none', padding: 0, display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                            {['50 AI credits/month', 'Basic video analysis', 'Trend intelligence', 'AI Coach access'].map((f, i) => (
                                <li key={i} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                                    <Check size={14} style={{ color: 'var(--accent-green)' }} /> {f}
                                </li>
                            ))}
                        </ul>
                    </div>
                    <div style={{ fontFamily: 'Space Grotesk', fontWeight: '700', textAlign: 'right' }}>
                        <div style={{ fontSize: '2rem', color: 'var(--accent-purple)' }}>$0</div>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)' }}>/month</div>
                    </div>
                </div>
            </div>

            {/* Pro Plan */}
            <div className="card" style={{ padding: '2rem', position: 'relative', overflow: 'hidden' }}>
                <div style={{
                    position: 'absolute', top: '12px', right: '-30px',
                    background: 'var(--gradient-coral)', color: 'white',
                    padding: '0.25rem 2.5rem', fontSize: '0.625rem', fontWeight: '700',
                    transform: 'rotate(45deg)', textTransform: 'uppercase', letterSpacing: '0.05em'
                }}>
                    Coming Soon
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                    <div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
                            <Star size={20} style={{ color: 'var(--accent-coral)' }} />
                            <h3 style={{ fontSize: '1.25rem', fontWeight: '700' }}>Pro Plan</h3>
                        </div>
                        <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginBottom: '1rem' }}>
                            Unlimited analyses, priority processing, and advanced AI coaching.
                        </p>
                        <ul style={{ listStyle: 'none', padding: 0, display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                            {[
                                'Unlimited AI credits', 'VEYRAL Premium Analysis (5 frameworks)',
                                'Priority processing queue', 'Advanced coaching & strategy',
                                'Export reports', 'API access'
                            ].map((f, i) => (
                                <li key={i} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                                    <Check size={14} style={{ color: 'var(--accent-green)' }} /> {f}
                                </li>
                            ))}
                        </ul>
                    </div>
                    <div style={{ fontFamily: 'Space Grotesk', fontWeight: '700', textAlign: 'right' }}>
                        <div style={{ fontSize: '2rem', color: 'var(--text-primary)' }}>$29</div>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)' }}>/month</div>
                    </div>
                </div>

                <button className="btn btn-primary" style={{ marginTop: '1.5rem', width: '100%', opacity: 0.7, cursor: 'not-allowed' }}>
                    <Bell size={16} /> Get Notified When Available
                </button>
            </div>
        </div>
    );

    const renderIntegrationsTab = () => (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div className="card" style={{ padding: '2rem' }}>
                <h3 style={{ fontSize: '1.125rem', fontWeight: '700', marginBottom: '1.5rem' }}>Connected Services</h3>
                {[
                    { name: 'YouTube Data API', status: 'connected', desc: 'Real-time trending data from YouTube Shorts', icon: '▶' },
                    { name: 'VEYRAL Intelligence', status: 'connected', desc: 'Proprietary AI video analysis and coaching', icon: '🧠' },
                    { name: 'TikTok Research API', status: 'coming_soon', desc: 'TikTok trend data (requires approval)', icon: '♪' },
                    { name: 'Instagram Graph API', status: 'coming_soon', desc: 'Instagram Reels performance data', icon: '◎' },
                ].map((integration, i) => (
                    <div key={i} style={{
                        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                        padding: '1.25rem 0',
                        borderBottom: i < 3 ? '1px solid var(--border-subtle)' : 'none'
                    }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                            <span style={{ fontSize: '1.5rem' }}>{integration.icon}</span>
                            <div>
                                <div style={{ fontWeight: '600', fontSize: '0.9375rem' }}>{integration.name}</div>
                                <div style={{ fontSize: '0.8125rem', color: 'var(--text-tertiary)' }}>{integration.desc}</div>
                            </div>
                        </div>
                        <span className={`badge ${integration.status === 'connected' ? 'badge-success' : 'badge-warning'}`}>
                            {integration.status === 'connected' ? '● Connected' : '◌ Coming Soon'}
                        </span>
                    </div>
                ))}
            </div>
        </div>
    );

    const renderNotificationsTab = () => (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <div className="card" style={{ padding: '2rem' }}>
                <h3 style={{ fontSize: '1.125rem', fontWeight: '700', marginBottom: '1.5rem' }}>Notification Preferences</h3>
                {[
                    { label: 'Analysis Complete', desc: 'Get notified when video analysis finishes', enabled: true },
                    { label: 'Trending Alerts', desc: 'Alerts when new trends match your niche', enabled: true },
                    { label: 'Weekly Performance', desc: 'Weekly summary of your content performance', enabled: false },
                    { label: 'Credit Alerts', desc: 'Notify when credits are running low', enabled: true },
                    { label: 'Product Updates', desc: 'New features and improvements', enabled: false },
                ].map((notif, i) => (
                    <div key={i} style={{
                        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                        padding: '1rem 0',
                        borderBottom: i < 4 ? '1px solid var(--border-subtle)' : 'none'
                    }}>
                        <div>
                            <div style={{ fontWeight: '600', fontSize: '0.9375rem' }}>{notif.label}</div>
                            <div style={{ fontSize: '0.8125rem', color: 'var(--text-tertiary)' }}>{notif.desc}</div>
                        </div>
                        <div
                            onClick={() => { }}
                            style={{
                                width: '44px', height: '24px', borderRadius: '12px',
                                background: notif.enabled ? 'var(--accent-purple)' : 'var(--bg-tertiary)',
                                cursor: 'pointer', position: 'relative', transition: 'all 0.2s',
                                border: notif.enabled ? 'none' : '1px solid var(--border-color)'
                            }}
                        >
                            <div style={{
                                width: '20px', height: '20px', borderRadius: '50%',
                                background: 'white', position: 'absolute', top: '2px',
                                left: notif.enabled ? '22px' : '2px', transition: 'left 0.2s',
                                boxShadow: '0 1px 3px rgba(0,0,0,0.15)'
                            }} />
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );

    const renderSecurityTab = () => (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <div className="card" style={{ padding: '2rem' }}>
                <h3 style={{ fontSize: '1.125rem', fontWeight: '700', marginBottom: '1.5rem' }}>Security Settings</h3>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <div>
                        <label style={{ display: 'block', fontSize: '0.8125rem', fontWeight: '600', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                            Current Password
                        </label>
                        <input className="input" type="password" placeholder="Enter current password" />
                    </div>
                    <div>
                        <label style={{ display: 'block', fontSize: '0.8125rem', fontWeight: '600', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                            New Password
                        </label>
                        <input className="input" type="password" placeholder="Enter new password" />
                    </div>
                    <div>
                        <label style={{ display: 'block', fontSize: '0.8125rem', fontWeight: '600', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                            Confirm New Password
                        </label>
                        <input className="input" type="password" placeholder="Confirm new password" />
                    </div>
                </div>

                <button className="btn btn-primary" style={{ marginTop: '1.5rem' }} onClick={handleSave}>
                    Update Password
                </button>
            </div>

            <div className="card" style={{ padding: '2rem' }}>
                <h3 style={{ fontSize: '1.125rem', fontWeight: '700', marginBottom: '1rem', color: 'var(--error)' }}>
                    Danger Zone
                </h3>
                <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '1rem' }}>
                    These actions are permanent and cannot be undone.
                </p>
                <div style={{ display: 'flex', gap: '1rem' }}>
                    <button className="btn btn-secondary" onClick={logout} style={{
                        borderColor: 'var(--error)', color: 'var(--error)'
                    }}>
                        <LogOut size={16} /> Sign Out
                    </button>
                </div>
            </div>
        </div>
    );

    const renderContent = () => {
        switch (activeTab) {
            case 'account': return renderAccountTab();
            case 'usage': return renderUsageTab();
            case 'billing': return renderBillingTab();
            case 'integrations': return renderIntegrationsTab();
            case 'notifications': return renderNotificationsTab();
            case 'security': return renderSecurityTab();
            default: return renderAccountTab();
        }
    };

    return (
        <div style={{ padding: '2rem', width: '100%', margin: '0 auto' }}>
            {/* Header */}
            <div className="animate-fade-in" style={{ marginBottom: '2rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem' }}>
                    <div style={{
                        width: '48px', height: '48px', borderRadius: 'var(--radius-md)',
                        background: 'var(--gradient-blue)', display: 'flex',
                        alignItems: 'center', justifyContent: 'center'
                    }}>
                        <SettingsIcon size={24} style={{ color: 'white' }} />
                    </div>
                    <div>
                        <h1 style={{ fontFamily: 'Space Grotesk, sans-serif', fontSize: '1.75rem', fontWeight: '700' }}>Settings</h1>
                        <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
                            Manage your account, usage, and preferences.
                        </p>
                    </div>
                </div>
            </div>

            {/* Layout */}
            <div style={{ display: 'grid', gridTemplateColumns: '240px 1fr', gap: '2rem' }}>
                {/* Sidebar Tabs */}
                <div className="animate-fade-in">
                    <nav style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                        {tabs.map(tab => {
                            const Icon = tab.icon;
                            const active = activeTab === tab.id;
                            return (
                                <button
                                    key={tab.id}
                                    onClick={() => setActiveTab(tab.id)}
                                    style={{
                                        display: 'flex', alignItems: 'center', gap: '0.75rem',
                                        padding: '0.75rem 1rem', borderRadius: 'var(--radius-md)',
                                        background: active ? 'var(--accent-purple-light)' : 'transparent',
                                        color: active ? 'var(--accent-purple)' : 'var(--text-secondary)',
                                        fontWeight: active ? '600' : '500',
                                        fontSize: '0.9375rem', border: 'none', cursor: 'pointer',
                                        textAlign: 'left', width: '100%',
                                        transition: 'all 0.2s'
                                    }}
                                >
                                    <Icon size={18} />
                                    {tab.label}
                                </button>
                            );
                        })}
                    </nav>
                </div>

                {/* Content */}
                <div>
                    {renderContent()}
                </div>
            </div>
        </div>
    );
};

export default Settings;
