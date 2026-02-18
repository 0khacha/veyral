import React from 'react';
import {
    LayoutDashboard, Sparkles, TrendingUp, BarChart3,
    Music, FileText, Settings, Upload, LogOut, User,
    ChevronLeft, ChevronRight, Brain
} from 'lucide-react';
import { Link, useLocation } from 'react-router-dom';

const Sidebar = ({ user, onLogout, state = 'closed', onStateChange, isDesktop = true }) => {
    const location = useLocation();

    const getWidth = () => {
        if (!isDesktop) return state === 'closed' ? '0px' : '280px';
        if (state === 'open') return '280px';
        if (state === 'collapsed') return '80px';
        return '0px';
    };

    const isCollapsed = isDesktop && state === 'collapsed';
    const isClosed = state === 'closed';

    const toggleState = () => {
        if (!isDesktop) {
            onStateChange(isClosed ? 'open' : 'closed');
            return;
        }
        if (state === 'closed') onStateChange('collapsed');
        else if (state === 'collapsed') onStateChange('open');
        else onStateChange('closed');
    };

    const userInitials = user?.email ? user.email.substring(0, 2).toUpperCase() : 'VU';
    const rawName = user?.full_name || user?.email?.split('@')[0] || 'Creator';
    const userName = rawName.charAt(0).toUpperCase() + rawName.slice(1);
    const userEmail = user?.email || 'creator@veyral.ai';

    const navItems = [
        {
            path: '/dashboard',
            icon: LayoutDashboard,
            label: 'Dashboard',
            description: 'Overview & metrics'
        },
        {
            path: '/upload',
            icon: Upload,
            label: 'Upload & Analyze',
            description: 'Analyze new videos',
            highlight: true
        },
        {
            path: '/ai-coach',
            icon: Sparkles,
            label: 'AI Coach',
            description: 'Get AI insights'
        },
        {
            path: '/analytics',
            icon: BarChart3,
            label: 'Analytics',
            description: 'Detailed stats'
        },
        {
            path: '/intelligence',
            icon: Brain,
            label: 'Intelligence',
            description: 'Strategic OS',
            highlight: true
        },
        {
            path: '/trends',
            icon: TrendingUp,
            label: 'Trends',
            description: 'Discover trends'
        },
        {
            path: '/sounds',
            icon: Music,
            label: 'Sounds',
            description: 'Trending audio'
        },
        {
            path: '/scripts',
            icon: FileText,
            label: 'Scripts',
            description: 'Viral scripts'
        }
    ];

    const isActive = (path) => location.pathname === path;

    return (
        <>
            {!isDesktop && !isClosed && (
                <button
                    onClick={() => onStateChange('closed')}
                    aria-label="Close navigation"
                    style={{
                        position: 'fixed',
                        inset: 0,
                        background: 'rgba(15, 20, 25, 0.35)',
                        border: 'none',
                        zIndex: 'calc(var(--z-sticky) - 1)'
                    }}
                />
            )}
        <div
            style={{
                width: getWidth(),
                height: '100dvh',
                background: 'var(--bg-secondary)',
                borderRight: isClosed ? 'none' : '1px solid var(--border-color)',
                display: 'flex',
                flexDirection: 'column',
                transition: 'width var(--transition-base)',
                position: 'fixed',
                left: 0,
                top: 0,
                zIndex: 'var(--z-sticky)',
                boxShadow: isClosed ? 'none' : 'var(--shadow-md)',
                overflow: isClosed ? 'visible' : 'hidden'
            }}
        >
            {/* Header */}
            <div style={{
                padding: isCollapsed ? '1.5rem 1rem' : '1.5rem',
                borderBottom: isClosed ? 'none' : '1px solid var(--border-color)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                position: 'relative',
                opacity: isClosed ? 0 : 1,
                pointerEvents: isClosed ? 'none' : 'auto',
                transition: 'opacity var(--transition-base)'
            }}>
                {!isCollapsed && !isClosed && (
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.75rem'
                    }}>
                        <div style={{
                            width: '40px',
                            height: '40px',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center'
                        }}>
                            <Sparkles size={32} color="#8B7FF4" />
                        </div>
                        <h1 style={{
                            fontFamily: 'Space Grotesk, sans-serif',
                            fontSize: '1.5rem',
                            fontWeight: '700',
                            background: 'var(--gradient-purple)',
                            WebkitBackgroundClip: 'text',
                            WebkitTextFillColor: 'transparent',
                            backgroundClip: 'text'
                        }}>
                            VEYRAL
                        </h1>
                    </div>
                )}

                {isCollapsed && (
                    <div style={{
                        width: '40px',
                        height: '40px',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        margin: '0 auto'
                    }}>
                        <Sparkles size={32} color="#8B7FF4" />
                    </div>
                )}
            </div>

            <button
                onClick={toggleState}
                aria-label={isClosed ? 'Open navigation' : 'Change navigation width'}
                style={{
                    position: 'fixed',
                    left: isClosed ? '12px' : (isDesktop ? (isCollapsed ? '68px' : '268px') : '268px'),
                    right: 'auto',
                    top: '20px',
                    width: '32px',
                    height: '32px',
                    borderRadius: '50%',
                    background: 'var(--bg-secondary)',
                    border: '1.5px solid var(--border-color)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    cursor: 'pointer',
                    transition: 'all var(--transition-base)',
                    color: 'var(--text-secondary)',
                    zIndex: 10,
                    boxShadow: 'var(--shadow-md)',
                    opacity: 1,
                    pointerEvents: 'auto'
                }}
                onMouseEnter={(e) => {
                    e.currentTarget.style.background = 'var(--accent-purple)';
                    e.currentTarget.style.borderColor = 'var(--accent-purple)';
                    e.currentTarget.style.color = 'white';
                }}
                onMouseLeave={(e) => {
                    e.currentTarget.style.background = 'var(--bg-secondary)';
                    e.currentTarget.style.borderColor = 'var(--border-color)';
                    e.currentTarget.style.color = 'var(--text-secondary)';
                }}
            >
                {isClosed || isCollapsed ? <ChevronRight size={18} /> : <ChevronLeft size={18} />}
            </button>

            {/* User Profile */}
            {!isCollapsed && !isClosed && (
                <div style={{
                    padding: '1.5rem',
                    borderBottom: '1px solid var(--border-color)',
                    opacity: isClosed ? 0 : 1,
                    transition: 'opacity var(--transition-base)'
                }}>
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.75rem',
                        padding: '0.75rem',
                        background: 'var(--bg-tertiary)',
                        borderRadius: 'var(--radius-md)',
                        cursor: 'pointer',
                        transition: 'all var(--transition-base)'
                    }}
                        onMouseEnter={(e) => {
                            e.currentTarget.style.background = 'var(--accent-purple-light)';
                        }}
                        onMouseLeave={(e) => {
                            e.currentTarget.style.background = 'var(--bg-tertiary)';
                        }}
                    >
                        <div style={{
                            width: '40px',
                            height: '40px',
                            borderRadius: '50%',
                            overflow: 'hidden',
                            background: 'var(--bg-tertiary)',
                            border: '1.5px solid var(--border-color)',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center'
                        }}>
                            <img
                                src={`https://api.dicebear.com/9.x/avataaars/svg?seed=${userEmail}&mouth=smile&skinColor=edb98a,ffdbac,f8d25c,d08b5b&backgroundType=gradientLinear&backgroundColor=b6e3f4,c0aede${user?.gender === 'male' ? '&top=shortFlat,shortRound,turban&facialHairProbability=20' :
                                    user?.gender === 'female' ? '&top=longButNotTooLong,bob,curly,straight01&facialHairProbability=0' : ''
                                    }`}
                                alt={userName}
                                style={{
                                    width: '100%',
                                    height: '100%',
                                    objectFit: 'cover'
                                }}
                            />
                        </div>
                        <div style={{ flex: 1, minWidth: 0 }}>
                            <p style={{
                                fontWeight: '600',
                                fontSize: '0.9375rem',
                                marginBottom: '0.125rem',
                                overflow: 'hidden',
                                textOverflow: 'ellipsis',
                                whiteSpace: 'nowrap'
                            }}>
                                {userName}
                            </p>
                            <p style={{
                                fontSize: '0.8125rem',
                                color: 'var(--text-tertiary)',
                                overflow: 'hidden',
                                textOverflow: 'ellipsis',
                                whiteSpace: 'nowrap'
                            }}>
                                {userEmail}
                            </p>
                        </div>
                    </div>
                </div>
            )}

            {/* Navigation */}
            <nav style={{
                flex: 1,
                overflowY: isClosed ? 'hidden' : 'auto',
                padding: isCollapsed ? '1rem 0.5rem' : '1rem',
                opacity: isClosed ? 0 : 1,
                transition: 'opacity var(--transition-base)',
                pointerEvents: isClosed ? 'none' : 'auto'
            }}>
                <div style={{
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.375rem'
                }}>
                    {navItems.map((item) => {
                        const Icon = item.icon;
                        const active = isActive(item.path);

                        return (
                            <Link
                                key={item.path}
                                to={item.path}
                                style={{
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '0.75rem',
                                    padding: isCollapsed ? '0.875rem' : '0.875rem 1rem',
                                    borderRadius: 'var(--radius-md)',
                                    textDecoration: 'none',
                                    color: active ? 'var(--accent-purple)' : 'var(--text-secondary)',
                                    background: active
                                        ? 'var(--accent-purple-light)'
                                        : item.highlight
                                            ? 'linear-gradient(135deg, rgba(139, 127, 244, 0.05), rgba(74, 157, 255, 0.05))'
                                            : 'transparent',
                                    fontWeight: active ? '600' : '500',
                                    fontSize: '0.9375rem',
                                    transition: 'all var(--transition-base)',
                                    position: 'relative',
                                    justifyContent: isCollapsed ? 'center' : 'flex-start'
                                }}
                                onMouseEnter={(e) => {
                                    if (!active) {
                                        e.currentTarget.style.background = 'var(--bg-hover)';
                                        e.currentTarget.style.color = 'var(--text-primary)';
                                    }
                                }}
                                onMouseLeave={(e) => {
                                    if (!active) {
                                        e.currentTarget.style.background = item.highlight
                                            ? 'linear-gradient(135deg, rgba(139, 127, 244, 0.05), rgba(74, 157, 255, 0.05))'
                                            : 'transparent';
                                        e.currentTarget.style.color = 'var(--text-secondary)';
                                    }
                                }}
                            >
                                {active && (
                                    <div style={{
                                        position: 'absolute',
                                        left: 0,
                                        top: '50%',
                                        transform: 'translateY(-50%)',
                                        width: '3px',
                                        height: '60%',
                                        background: 'var(--accent-purple)',
                                        borderRadius: '0 2px 2px 0'
                                    }}></div>
                                )}

                                <Icon size={20} style={{ flexShrink: 0 }} />

                                {!isCollapsed && (
                                    <div style={{ flex: 1 }}>
                                        <div style={{ lineHeight: '1.2' }}>
                                            {item.label}
                                        </div>
                                        {item.description && (
                                            <div style={{
                                                fontSize: '0.75rem',
                                                color: 'var(--text-tertiary)',
                                                marginTop: '0.125rem',
                                                fontWeight: '400'
                                            }}>
                                                {item.description}
                                            </div>
                                        )}
                                    </div>
                                )}

                                {item.highlight && !isCollapsed && (
                                    <span style={{
                                        padding: '0.25rem 0.5rem',
                                        background: 'var(--gradient-coral)',
                                        color: 'white',
                                        fontSize: '0.625rem',
                                        fontWeight: '700',
                                        borderRadius: 'var(--radius-sm)',
                                        textTransform: 'uppercase',
                                        letterSpacing: '0.05em'
                                    }}>
                                        New
                                    </span>
                                )}
                            </Link>
                        );
                    })}
                </div>
            </nav>

            {/* Bottom Actions */}
            <div style={{
                padding: isCollapsed ? '1rem 0.5rem' : '1rem',
                borderTop: isClosed ? 'none' : '1px solid var(--border-color)',
                opacity: isClosed ? 0 : 1,
                transition: 'opacity var(--transition-base)',
                pointerEvents: isClosed ? 'none' : 'auto'
            }}>
                <Link
                    to="/settings"
                    style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.75rem',
                        padding: isCollapsed ? '0.875rem' : '0.875rem 1rem',
                        borderRadius: 'var(--radius-md)',
                        textDecoration: 'none',
                        color: 'var(--text-secondary)',
                        background: 'transparent',
                        fontWeight: '500',
                        fontSize: '0.9375rem',
                        transition: 'all var(--transition-base)',
                        marginBottom: '0.5rem',
                        justifyContent: isCollapsed ? 'center' : 'flex-start'
                    }}
                    onMouseEnter={(e) => {
                        e.currentTarget.style.background = 'var(--bg-hover)';
                        e.currentTarget.style.color = 'var(--text-primary)';
                    }}
                    onMouseLeave={(e) => {
                        e.currentTarget.style.background = 'transparent';
                        e.currentTarget.style.color = 'var(--text-secondary)';
                    }}
                >
                    <Settings size={20} />
                    {!isCollapsed && <span>Settings</span>}
                </Link>

                <button
                    onClick={onLogout}
                    style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.75rem',
                        padding: isCollapsed ? '0.875rem' : '0.875rem 1rem',
                        borderRadius: 'var(--radius-md)',
                        background: 'transparent',
                        border: 'none',
                        color: 'var(--text-secondary)',
                        fontWeight: '500',
                        fontSize: '0.9375rem',
                        width: '100%',
                        cursor: 'pointer',
                        transition: 'all var(--transition-base)',
                        justifyContent: isCollapsed ? 'center' : 'flex-start'
                    }}
                    onMouseEnter={(e) => {
                        e.currentTarget.style.background = 'var(--error-bg)';
                        e.currentTarget.style.color = 'var(--error)';
                    }}
                    onMouseLeave={(e) => {
                        e.currentTarget.style.background = 'transparent';
                        e.currentTarget.style.color = 'var(--text-secondary)';
                    }}
                >
                    <LogOut size={20} />
                    {!isCollapsed && <span>Logout</span>}
                </button>
            </div>
        </div>
        </>
    );
};

export default Sidebar;
