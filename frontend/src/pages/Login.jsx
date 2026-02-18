import React, { useState, useCallback } from 'react';
import { Sparkles, Mail, Lock, User, ArrowRight, Eye, EyeOff, AlertCircle } from 'lucide-react';

const Login = ({ onLogin }) => {
    const [isLogin, setIsLogin] = useState(true);
    const [showPassword, setShowPassword] = useState(false);
    const [formData, setFormData] = useState({
        name: '',
        email: '',
        password: ''
    });
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState(null);
    const [shakeForm, setShakeForm] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setIsLoading(true);
        setError(null);

        try {
            // Delegate to AuthContext via onLogin callback
            await onLogin({
                email: formData.email,
                password: formData.password,
                name: formData.name,
                isRegister: !isLogin
            });
        } catch (err) {
            console.error("Auth error:", err);
            const message = err.response?.data?.detail || err.message || 'Authentication failed';
            setError(typeof message === 'string' ? message : JSON.stringify(message));
            // Trigger shake animation
            setShakeForm(true);
            setTimeout(() => setShakeForm(false), 600);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div style={{
            minHeight: '100vh',
            display: 'grid',
            gridTemplateColumns: '1fr 1fr',
            background: 'var(--bg-primary)'
        }}>
            {/* Left Side - Branding */}
            <div style={{
                background: 'var(--gradient-multicolor)',
                padding: '4rem',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                alignItems: 'center',
                color: 'white',
                position: 'relative',
                overflow: 'hidden'
            }}>
                {/* Animated Background Elements */}
                <div style={{
                    position: 'absolute',
                    top: '10%',
                    left: '10%',
                    width: '200px',
                    height: '200px',
                    borderRadius: '50%',
                    background: 'rgba(255, 255, 255, 0.1)',
                    filter: 'blur(60px)',
                    animation: 'float 6s ease-in-out infinite'
                }}></div>
                <div style={{
                    position: 'absolute',
                    bottom: '20%',
                    right: '15%',
                    width: '150px',
                    height: '150px',
                    borderRadius: '50%',
                    background: 'rgba(255, 255, 255, 0.1)',
                    filter: 'blur(40px)',
                    animation: 'float 8s ease-in-out infinite reverse'
                }}></div>

                <div style={{ position: 'relative', zIndex: 1, textAlign: 'center' }}>
                    {/* Logo */}
                    <div style={{
                        width: '100px',
                        height: '100px',
                        margin: '0 auto 2rem',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        animation: 'pulse 3s infinite'
                    }}>
                        <Sparkles size={80} color="white" />
                    </div>

                    <h1 style={{
                        fontFamily: 'Space Grotesk, sans-serif',
                        fontSize: '4rem',
                        fontWeight: '700',
                        marginBottom: '1.5rem',
                        letterSpacing: '-0.02em'
                    }}>
                        VEYRAL
                    </h1>

                    <p style={{
                        fontSize: '1.5rem',
                        marginBottom: '3rem',
                        opacity: 0.95,
                        fontWeight: '500'
                    }}>
                        AI-Powered Viral Video Optimization
                    </p>

                    <div style={{
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '1.5rem',
                        marginTop: '4rem',
                        textAlign: 'left'
                    }}>
                        {[
                            { icon: '🎯', text: 'Analyze viral potential instantly' },
                            { icon: '🤖', text: 'Get AI-powered recommendations' },
                            { icon: '📈', text: 'Track trends before they peak' },
                            { icon: '💡', text: 'Optimize every video element' }
                        ].map((feature, idx) => (
                            <div key={idx} className="animate-fade-in" style={{
                                display: 'flex',
                                alignItems: 'center',
                                gap: '1rem',
                                animationDelay: `${idx * 0.1}s`
                            }}>
                                <div style={{
                                    fontSize: '2rem',
                                    width: '50px',
                                    height: '50px',
                                    borderRadius: 'var(--radius-md)',
                                    background: 'rgba(255, 255, 255, 0.15)',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center'
                                }}>
                                    {feature.icon}
                                </div>
                                <span style={{ fontSize: '1.125rem', fontWeight: '500' }}>
                                    {feature.text}
                                </span>
                            </div>
                        ))}
                    </div>
                </div>
            </div>

            {/* Right Side - Form */}
            <div style={{
                padding: '4rem',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                alignItems: 'center'
            }}>
                <div style={{ width: '100%', maxWidth: '450px' }}>
                    {/* Header */}
                    <div style={{ marginBottom: '3rem', textAlign: 'center' }}>
                        <h2 style={{
                            fontFamily: 'Space Grotesk, sans-serif',
                            fontSize: '2.5rem',
                            fontWeight: '700',
                            marginBottom: '0.75rem'
                        }}>
                            {isLogin ? 'Welcome Back!' : 'Get Started'}
                        </h2>
                        <p style={{
                            color: 'var(--text-secondary)',
                            fontSize: '1.125rem'
                        }}>
                            {isLogin ? 'Sign in to your account' : 'Create your account'}
                        </p>
                    </div>

                    {error && (
                        <div style={{
                            padding: '0.875rem 1.25rem',
                            borderRadius: 'var(--radius-md)',
                            background: 'var(--error-bg)',
                            border: '1px solid #FECACA',
                            color: '#DC2626',
                            fontSize: '0.9375rem',
                            fontWeight: 500,
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.75rem',
                            marginBottom: '1.5rem',
                            animation: 'loginSlideIn 0.3s ease-out',
                        }}>
                            <AlertCircle size={18} style={{ flexShrink: 0 }} />
                            {error}
                        </div>
                    )}

                    {/* Form */}
                    <form onSubmit={handleSubmit} style={{
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '1.5rem',
                        animation: shakeForm ? 'loginShake 0.5s ease' : 'none',
                    }}>
                        {!isLogin && (
                            <div>
                                <label style={{
                                    display: 'block',
                                    fontSize: '0.875rem',
                                    fontWeight: '600',
                                    marginBottom: '0.5rem',
                                    color: 'var(--text-primary)'
                                }}>
                                    Full Name
                                </label>
                                <div style={{ position: 'relative' }}>
                                    <User size={18} style={{
                                        position: 'absolute',
                                        left: '1rem',
                                        top: '50%',
                                        transform: 'translateY(-50%)',
                                        color: 'var(--text-tertiary)'
                                    }} />
                                    <input
                                        type="text"
                                        className="input"
                                        placeholder="John Doe"
                                        value={formData.name}
                                        onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                                        style={{
                                            paddingLeft: '3rem',
                                            height: '52px',
                                            fontSize: '1rem'
                                        }}
                                        required={!isLogin}
                                    />
                                </div>
                            </div>
                        )}

                        <div>
                            <label style={{
                                display: 'block',
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                marginBottom: '0.5rem',
                                color: 'var(--text-primary)'
                            }}>
                                Email Address
                            </label>
                            <div style={{ position: 'relative' }}>
                                <Mail size={18} style={{
                                    position: 'absolute',
                                    left: '1rem',
                                    top: '50%',
                                    transform: 'translateY(-50%)',
                                    color: 'var(--text-tertiary)'
                                }} />
                                <input
                                    type="email"
                                    className="input"
                                    placeholder="you@example.com"
                                    value={formData.email}
                                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                                    style={{
                                        paddingLeft: '3rem',
                                        height: '52px',
                                        fontSize: '1rem'
                                    }}
                                    required
                                />
                            </div>
                        </div>

                        <div>
                            <label style={{
                                display: 'block',
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                marginBottom: '0.5rem',
                                color: 'var(--text-primary)'
                            }}>
                                Password
                            </label>
                            <div style={{ position: 'relative' }}>
                                <Lock size={18} style={{
                                    position: 'absolute',
                                    left: '1rem',
                                    top: '50%',
                                    transform: 'translateY(-50%)',
                                    color: 'var(--text-tertiary)'
                                }} />
                                <input
                                    type={showPassword ? 'text' : 'password'}
                                    className="input"
                                    placeholder="••••••••"
                                    value={formData.password}
                                    onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                                    style={{
                                        paddingLeft: '3rem',
                                        paddingRight: '3rem',
                                        height: '52px',
                                        fontSize: '1rem'
                                    }}
                                    required
                                />
                                <button
                                    type="button"
                                    onClick={() => setShowPassword(!showPassword)}
                                    style={{
                                        position: 'absolute',
                                        right: '1rem',
                                        top: '50%',
                                        transform: 'translateY(-50%)',
                                        background: 'none',
                                        border: 'none',
                                        cursor: 'pointer',
                                        color: 'var(--text-tertiary)',
                                        padding: '0.5rem'
                                    }}
                                >
                                    {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                                </button>
                            </div>
                        </div>

                        {isLogin && (
                            <div style={{
                                display: 'flex',
                                justifyContent: 'space-between',
                                alignItems: 'center',
                                fontSize: '0.875rem'
                            }}>
                                <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer' }}>
                                    <input type="checkbox" style={{ cursor: 'pointer' }} />
                                    <span>Remember me</span>
                                </label>
                                <a href="#" style={{
                                    color: 'var(--accent-purple)',
                                    textDecoration: 'none',
                                    fontWeight: '600'
                                }}>
                                    Forgot password?
                                </a>
                            </div>
                        )}

                        <button
                            type="submit"
                            className="btn btn-primary"
                            disabled={isLoading}
                            style={{
                                height: '52px',
                                fontSize: '1.0625rem',
                                fontWeight: '600',
                                marginTop: '0.5rem'
                            }}
                        >
                            <span>{isLoading ? (isLogin ? 'Signing in...' : 'Creating account...') : (isLogin ? 'Sign In' : 'Create Account')}</span>
                            {!isLoading && <ArrowRight size={20} />}
                        </button>
                    </form>

                    {/* Divider */}
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '1rem',
                        margin: '2rem 0'
                    }}>
                        <div style={{ flex: 1, height: '1px', background: 'var(--border-color)' }}></div>
                        <span style={{ color: 'var(--text-tertiary)', fontSize: '0.875rem' }}>OR</span>
                        <div style={{ flex: 1, height: '1px', background: 'var(--border-color)' }}></div>
                    </div>

                    {/* Social Login */}
                    <div style={{ display: 'flex', gap: '1rem', marginBottom: '2rem' }}>
                        <button className="btn btn-secondary" style={{ flex: 1, height: '48px' }}>
                            <img src="https://www.google.com/favicon.ico" alt="Google" style={{ width: '18px', height: '18px' }} />
                            <span>Google</span>
                        </button>
                        <button className="btn btn-secondary" style={{ flex: 1, height: '48px' }}>
                            <img src="https://github.com/favicon.ico" alt="GitHub" style={{ width: '18px', height: '18px' }} />
                            <span>GitHub</span>
                        </button>
                    </div>

                    {/* Toggle */}
                    <p style={{
                        textAlign: 'center',
                        color: 'var(--text-secondary)',
                        fontSize: '0.9375rem'
                    }}>
                        {isLogin ? "Don't have an account? " : "Already have an account? "}
                        <button
                            type="button"
                            onClick={() => setIsLogin(!isLogin)}
                            style={{
                                background: 'none',
                                border: 'none',
                                color: 'var(--accent-purple)',
                                fontWeight: '600',
                                cursor: 'pointer',
                                fontSize: '0.9375rem'
                            }}
                        >
                            {isLogin ? 'Sign Up' : 'Sign In'}
                        </button>
                    </p>
                </div>
            </div>

            <style>{`
                @keyframes loginShake {
                    0%, 100% { transform: translateX(0); }
                    15%, 55%, 85% { transform: translateX(-5px); }
                    35%, 75% { transform: translateX(5px); }
                }
                @keyframes loginSlideIn {
                    from { opacity: 0; transform: translateY(-8px); }
                    to { opacity: 1; transform: translateY(0); }
                }
                @media (max-width: 768px) {
                    .login-container { grid-template-columns: 1fr !important; }
                }
            `}</style>
        </div>
    );
};

export default Login;

