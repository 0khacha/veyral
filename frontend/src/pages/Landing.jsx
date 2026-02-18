import { Link } from 'react-router-dom';
import {
    Video, TrendingUp, Zap, Sparkles, CheckCircle,
    Play, Shield, Globe, Award, MessageSquare, BarChart3, ChevronRight,
    Target, Brain, Rocket, Eye, Users, Clock, ArrowRight
} from 'lucide-react';
import React, { useState, useEffect, useRef } from 'react';

const Landing = () => {
    const [scrolled, setScrolled] = useState(false);
    const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });
    const [activeFeature, setActiveFeature] = useState(0);
    const heroRef = useRef(null);

    useEffect(() => {
        const handleScroll = () => setScrolled(window.scrollY > 20);
        window.addEventListener('scroll', handleScroll);
        return () => window.removeEventListener('scroll', handleScroll);
    }, []);

    useEffect(() => {
        const handleMouseMove = (e) => {
            setMousePosition({ x: e.clientX, y: e.clientY });
        };
        window.addEventListener('mousemove', handleMouseMove);
        return () => window.removeEventListener('mousemove', handleMouseMove);
    }, []);

    useEffect(() => {
        const interval = setInterval(() => {
            setActiveFeature((prev) => (prev + 1) % 3);
        }, 4000);
        return () => clearInterval(interval);
    }, []);

    const features = [
        {
            icon: Zap,
            title: "3-Second Hook Analysis",
            description: "Using computer vision to ensure your opening captures attention. We analyze face presence, motion, and text overlays.",
            color: "var(--accent-coral)",
            stat: "98% accuracy",
            benefit: "Never miss the hook again"
        },
        {
            icon: BarChart3,
            title: "Retention Forecasting",
            description: "Our AI predicts where viewers will drop off before you ever post, giving you the chance to fix pacing issues.",
            color: "var(--accent-blue)",
            stat: "94% precision",
            benefit: "Fix issues before posting"
        },
        {
            icon: TrendingUp,
            title: "Real-time Trend Lab",
            description: "Stay ahead of the curve with real-time tracking of exploding sounds, hashtags, and formats across all platforms.",
            color: "var(--accent-green)",
            stat: "Live updates",
            benefit: "Always stay ahead"
        }
    ];

    const advancedFeatures = [
        { icon: Brain, title: "AI Content Coach", desc: "Personalized optimization tips" },
        { icon: Target, title: "Viral Score", desc: "Predict success before posting" },
        { icon: Eye, title: "Attention Mapping", desc: "Heatmaps of viewer focus" },
        { icon: Rocket, title: "Trend Alerts", desc: "Be first to trending topics" },
    ];

    const testimonials = [
        {
            name: "Alex Rivera",
            handle: "@alexcreates",
            content: "Veyral took my average views from 2k to 500k in just two weeks. The hook analysis is a total game-changer.",
            avatar: "https://api.dicebear.com/9.x/avataaars/svg?seed=Alex&mouth=smile&top=shortFlat,shortRound,turban&skinColor=edb98a,ffdbac,f8d25c,d08b5b&backgroundType=gradientLinear&backgroundColor=b6e3f4,c0aede",
            verified: true,
            growth: "+24,900%"
        },
        {
            name: "Sarah Chen",
            handle: "@tech_bytes",
            content: "The AI Coach feels like having a professional producer in my pocket. Every recommendation is actionable and data-driven.",
            avatar: "https://api.dicebear.com/9.x/avataaars/svg?seed=Sarah&mouth=smile&top=longButNotTooLong,bob,curly,straight01&skinColor=edb98a,ffdbac,f8d25c,d08b5b&backgroundType=gradientLinear&backgroundColor=ffafbd,ffc3a0",
            verified: true,
            growth: "+1,200%"
        },
        {
            name: "Marcus Johnson",
            handle: "@fitness_marcus",
            content: "I was skeptical at first, but after seeing my engagement triple in a month, I'm a believer. This is the future.",
            avatar: "https://api.dicebear.com/9.x/avataaars/svg?seed=Marcus&mouth=smile&top=shortFlat,shortRound,shortWaved,turban&facialHairProbability=20&skinColor=edb98a,ffdbac,f8d25c,d08b5b&backgroundType=gradientLinear&backgroundColor=b6e3f4,c0aede",
            verified: true,
            growth: "+340%"
        }
    ];

    const pricingPlans = [
        {
            name: "Starter",
            price: "19",
            period: "month",
            description: "Perfect for emerging creators",
            features: [
                "10 video analyses/month",
                "Basic hook analysis",
                "Trend tracking",
                "Email support"
            ],
            cta: "Start Free Trial",
            popular: false
        },
        {
            name: "Pro",
            price: "49",
            period: "month",
            description: "For serious content creators",
            features: [
                "Unlimited analyses",
                "Advanced AI coaching",
                "Competitive benchmarking",
                "Priority support",
                "Team collaboration",
                "API access"
            ],
            cta: "Start Free Trial",
            popular: true
        },
        {
            name: "Agency",
            price: "199",
            period: "month",
            description: "For agencies & teams",
            features: [
                "Everything in Pro",
                "White-label reports",
                "Dedicated account manager",
                "Custom integrations",
                "Bulk processing",
                "Advanced analytics"
            ],
            cta: "Contact Sales",
            popular: false
        }
    ];

    const processSteps = [
        { number: "01", title: "Upload Your Video", desc: "Drag, drop, or paste a link" },
        { number: "02", title: "AI Analysis", desc: "Our engine scans every frame" },
        { number: "03", title: "Get Insights", desc: "Actionable recommendations" },
        { number: "04", title: "Optimize & Post", desc: "Watch your views explode" }
    ];

    return (
        <div className="landing-page" style={{
            background: 'linear-gradient(135deg, #FFFFFF 0%, #F8F7FF 40%, #EEEBFF 100%)',
            color: 'var(--text-primary)',
            overflowX: 'hidden',
            position: 'relative'
        }}>
            {/* Cursor Glow Effect */}
            <div className="cursor-glow" style={{
                position: 'fixed',
                top: mousePosition.y - 200,
                left: mousePosition.x - 200,
                width: '400px',
                height: '400px',
                background: 'radial-gradient(circle, rgba(139, 127, 244, 0.08) 0%, transparent 70%)',
                pointerEvents: 'none',
                zIndex: 9999,
                transition: 'all 0.1s ease'
            }}></div>

            {/* Navigation */}
            <nav style={{
                position: 'fixed',
                top: 0,
                left: 0,
                right: 0,
                zIndex: 1000,
                padding: '1.25rem 2rem',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                background: scrolled ? 'rgba(255, 255, 255, 0.95)' : 'transparent',
                backdropFilter: scrolled ? 'blur(20px)' : 'none',
                borderBottom: scrolled ? '1px solid var(--border-color)' : 'none',
                transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)'
            }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                    <div className="logo-icon" style={{
                        width: '48px',
                        height: '48px',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        position: 'relative'
                    }}>
                        <Sparkles size={40} color="#8B7FF4" />
                    </div>
                    <span style={{
                        fontSize: '1.5rem',
                        fontWeight: '800',
                        letterSpacing: '-0.02em',
                        fontFamily: 'Space Grotesk, sans-serif',
                        color: 'var(--accent-purple)'
                    }}>
                        VEYRAL
                    </span>
                </div>

                <div style={{ display: 'flex', gap: '2.5rem', alignItems: 'center' }} className="nav-links">
                    <a href="#features" style={{ color: 'var(--text-secondary)', fontWeight: '500', transition: 'color 0.2s' }}>Features</a>
                    <a href="#how-it-works" style={{ color: 'var(--text-secondary)', fontWeight: '500', transition: 'color 0.2s' }}>How It Works</a>
                    <a href="#pricing" style={{ color: 'var(--text-secondary)', fontWeight: '500', transition: 'color 0.2s' }}>Pricing</a>
                    <Link to="/login" style={{ color: 'var(--text-primary)', fontWeight: '600' }}>Login</Link>
                    <Link to="/register" className="btn btn-primary glow-button" style={{ padding: '0.625rem 1.5rem' }}>
                        Get Started Free
                    </Link>
                </div>
            </nav>

            {/* Hero Section */}
            <section ref={heroRef} style={{
                padding: '10rem 2rem 8rem',
                position: 'relative',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                textAlign: 'center',
                minHeight: '95vh',
                overflow: 'hidden'
            }}>
                {/* Animated Background Elements */}
                <div className="hero-bg-orb orb-1" style={{
                    position: 'absolute',
                    top: '10%',
                    left: '10%',
                    width: '500px',
                    height: '500px',
                    background: 'radial-gradient(circle, rgba(139, 127, 244, 0.2) 0%, transparent 70%)',
                    borderRadius: '50%',
                    filter: 'blur(80px)',
                    animation: 'float-orb 20s infinite ease-in-out',
                    zIndex: 0
                }}></div>

                <div className="hero-bg-orb orb-2" style={{
                    position: 'absolute',
                    top: '20%',
                    right: '10%',
                    width: '400px',
                    height: '400px',
                    background: 'radial-gradient(circle, rgba(74, 157, 255, 0.15) 0%, transparent 70%)',
                    borderRadius: '50%',
                    filter: 'blur(80px)',
                    animation: 'float-orb 25s infinite ease-in-out reverse',
                    zIndex: 0
                }}></div>

                <div className="hero-bg-orb orb-3" style={{
                    position: 'absolute',
                    bottom: '20%',
                    left: '50%',
                    transform: 'translateX(-50%)',
                    width: '600px',
                    height: '600px',
                    background: 'radial-gradient(circle, rgba(82, 217, 163, 0.12) 0%, transparent 70%)',
                    borderRadius: '50%',
                    filter: 'blur(80px)',
                    animation: 'float-orb 30s infinite ease-in-out',
                    zIndex: 0
                }}></div>

                <div style={{ position: 'relative', zIndex: 1 }}>
                    <div className="hero-badge animate-fade-in-up" style={{
                        background: 'rgba(139, 127, 244, 0.12)',
                        border: '1px solid rgba(139, 127, 244, 0.3)',
                        padding: '0.5rem 1.25rem',
                        borderRadius: '100px',
                        color: 'var(--accent-purple)',
                        fontSize: '0.875rem',
                        fontWeight: '600',
                        marginBottom: '2rem',
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '0.5rem',
                        backdropFilter: 'blur(10px)'
                    }}>
                        <Sparkles size={16} className="sparkle-icon" />
                        <span>Trusted by 50,000+ creators worldwide</span>
                        <div className="pulse-dot"></div>
                    </div>

                    <h1 className="animate-fade-in-up hero-title" style={{
                        fontSize: 'clamp(2.5rem, 8vw, 6rem)',
                        fontWeight: '900',
                        lineHeight: '1.05',
                        letterSpacing: '-0.05em',
                        marginBottom: '1.5rem',
                        maxWidth: '1100px',
                        fontFamily: 'Space Grotesk, sans-serif',
                        animationDelay: '0.1s'
                    }}>
                        Turn Every Video Into a
                        <br />
                        <span className="text-gradient-animated" style={{
                            background: 'linear-gradient(135deg, #8B7FF4 0%, #4A9DFF 30%, #52D9A3 60%, #FF6B9D 100%)',
                            backgroundSize: '200% 200%',
                            WebkitBackgroundClip: 'text',
                            WebkitTextFillColor: 'transparent',
                            backgroundClip: 'text',
                            animation: 'gradient-shift 4s ease infinite'
                        }}>Viral Masterpiece</span>
                    </h1>

                    <p className="animate-fade-in-up" style={{
                        fontSize: '1.375rem',
                        color: 'var(--text-secondary)',
                        maxWidth: '750px',
                        marginBottom: '3rem',
                        lineHeight: '1.7',
                        animationDelay: '0.2s'
                    }}>
                        The world's first <strong style={{ color: 'var(--text-primary)' }}>AI-powered platform</strong> that analyzes your videos against <strong style={{ color: 'var(--text-primary)' }}>2.4M+ viral patterns</strong> to guarantee maximum reach.
                    </p>

                    <div className="animate-fade-in-up cta-group" style={{
                        display: 'flex',
                        gap: '1rem',
                        justifyContent: 'center',
                        flexWrap: 'wrap',
                        animationDelay: '0.3s'
                    }}>
                        <Link to="/register" className="btn btn-primary btn-hero glow-button" style={{
                            padding: '1.25rem 3rem',
                            fontSize: '1.125rem',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.75rem'
                        }}>
                            Start Free Analysis
                            <ArrowRight size={20} />
                        </Link>

                    </div>

                    <div className="animate-fade-in-up" style={{
                        marginTop: '2rem',
                        display: 'flex',
                        gap: '2rem',
                        justifyContent: 'center',
                        alignItems: 'center',
                        color: 'var(--text-tertiary)',
                        fontSize: '0.875rem',
                        animationDelay: '0.4s'
                    }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <CheckCircle size={16} style={{ color: 'var(--accent-green)' }} />
                            No credit card required
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <CheckCircle size={16} style={{ color: 'var(--accent-green)' }} />
                            Cancel anytime
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <CheckCircle size={16} style={{ color: 'var(--accent-green)' }} />
                            3 free analyses
                        </div>
                    </div>
                </div>
            </section>

            {/* Trusted By */}
            <section style={{
                padding: '5rem 2rem',
                borderTop: '1px solid var(--border-subtle)',
                background: 'rgba(255, 255, 255, 0.6)',
                backdropFilter: 'blur(20px)'
            }}>
                <div style={{
                    textAlign: 'center',
                    color: 'var(--text-tertiary)',
                    fontSize: '0.875rem',
                    fontWeight: '600',
                    textTransform: 'uppercase',
                    letterSpacing: '0.15em',
                    marginBottom: '3rem'
                }}>
                    Trusted by industry leaders
                </div>
                <div className="logo-ticker" style={{
                    display: 'flex',
                    justifyContent: 'center',
                    gap: '4rem',
                    opacity: 0.6,
                    flexWrap: 'wrap',
                    alignItems: 'center'
                }}>
                    {['CREATORS AI', 'VIRAL PULSE', 'METRIC HUB', 'SOCIAL GURU', 'CONTENT LAB'].map((brand, i) => (
                        <div key={i} style={{
                            fontSize: '1.25rem',
                            fontWeight: 'bold',
                            color: 'var(--text-secondary)',
                            transition: 'all 0.3s ease'
                        }} className="brand-logo">
                            {brand}
                        </div>
                    ))}
                </div>
            </section>

            {/* Stats Section */}
            <section style={{ padding: '6rem 2rem', position: 'relative' }}>
                <div style={{
                    maxWidth: '1200px',
                    margin: '0 auto',
                    display: 'grid',
                    gridTemplateColumns: 'repeat(4, 1fr)',
                    gap: '3rem',
                    textAlign: 'center'
                }} className="mobile-stack">
                    {[
                        { value: '2.4M+', label: 'Videos Analyzed', color: 'var(--accent-purple)', icon: Video },
                        { value: '94%', label: 'Prediction Accuracy', color: 'var(--accent-blue)', icon: Target },
                        { value: '<2s', label: 'Analysis Time', color: 'var(--accent-green)', icon: Zap },
                        { value: '50K+', label: 'Active Creators', color: 'var(--accent-coral)', icon: Users },
                    ].map((stat, i) => (
                        <div key={i} className="stat-item animate-fade-in" style={{
                            animationDelay: `${i * 0.1}s`,
                            padding: '2.5rem',
                            borderRadius: 'var(--radius-xl)',
                            background: 'var(--bg-secondary)',
                            border: '1px solid var(--border-subtle)',
                            boxShadow: 'var(--shadow-md)',
                            transition: 'all 0.3s ease'
                        }}>
                            <stat.icon size={32} style={{ color: stat.color, marginBottom: '1rem', opacity: 0.8 }} />
                            <div style={{
                                fontFamily: 'Space Grotesk, sans-serif',
                                fontSize: '3.5rem',
                                fontWeight: '900',
                                color: stat.color,
                                lineHeight: 1,
                                marginBottom: '0.75rem',
                                letterSpacing: '-0.02em'
                            }}>{stat.value}</div>
                            <div style={{
                                fontSize: '1rem',
                                color: 'var(--text-secondary)',
                                fontWeight: '600'
                            }}>{stat.label}</div>
                        </div>
                    ))}
                </div>
            </section>

            {/* How It Works Section */}
            <section id="how-it-works" style={{
                padding: '8rem 2rem',
                background: 'linear-gradient(180deg, #F5F7FA 0%, #FFFFFF 100%)'
            }}>
                <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
                    <div style={{ textAlign: 'center', marginBottom: '5rem' }}>
                        <h2 style={{
                            fontSize: '3.5rem',
                            fontWeight: '900',
                            marginBottom: '1rem',
                            fontFamily: 'Space Grotesk, sans-serif',
                            letterSpacing: '-0.03em'
                        }}>
                            Go Viral in <span className="text-gradient-animated">4 Simple Steps</span>
                        </h2>
                        <p style={{
                            color: 'var(--text-secondary)',
                            fontSize: '1.25rem',
                            maxWidth: '600px',
                            margin: '0 auto'
                        }}>
                            From upload to optimization in under 2 seconds
                        </p>
                    </div>

                    <div style={{
                        display: 'grid',
                        gridTemplateColumns: 'repeat(4, 1fr)',
                        gap: '2rem',
                        position: 'relative'
                    }} className="mobile-stack">
                        {/* Connection Lines */}
                        <div className="step-connector" style={{
                            position: 'absolute',
                            top: '60px',
                            left: '25%',
                            right: '25%',
                            height: '2px',
                            background: 'linear-gradient(90deg, var(--accent-purple), var(--accent-blue), var(--accent-green), var(--accent-coral))',
                            opacity: 0.3,
                            zIndex: 0
                        }}></div>

                        {processSteps.map((step, i) => (
                            <div key={i} className="process-step animate-fade-in" style={{
                                padding: '2.5rem 2rem',
                                background: 'var(--bg-secondary)',
                                borderRadius: 'var(--radius-xl)',
                                border: '1px solid var(--border-subtle)',
                                boxShadow: 'var(--shadow-md)',
                                position: 'relative',
                                zIndex: 1,
                                animationDelay: `${i * 0.15}s`,
                                transition: 'all 0.3s ease'
                            }}>
                                <div style={{
                                    width: '60px',
                                    height: '60px',
                                    borderRadius: '50%',
                                    background: `linear-gradient(135deg, ${['var(--accent-purple)', 'var(--accent-blue)', 'var(--accent-green)', 'var(--accent-coral)'][i]}, transparent)`,
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    fontSize: '1.5rem',
                                    fontWeight: '800',
                                    marginBottom: '1.5rem',
                                    color: 'white',
                                    border: '2px solid rgba(255, 255, 255, 0.2)',
                                    boxShadow: '0 8px 20px rgba(0,0,0,0.1)'
                                }}>
                                    {step.number}
                                </div>
                                <h3 style={{
                                    fontSize: '1.5rem',
                                    fontWeight: '700',
                                    marginBottom: '0.75rem',
                                    color: 'var(--text-primary)'
                                }}>{step.title}</h3>
                                <p style={{
                                    color: 'var(--text-secondary)',
                                    lineHeight: '1.6',
                                    fontSize: '0.9375rem'
                                }}>{step.desc}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Features Section */}
            <section id="features" style={{ padding: '8rem 2rem' }}>
                <div style={{ textAlign: 'center', marginBottom: '5rem' }}>
                    <h2 style={{
                        fontSize: '3.5rem',
                        fontWeight: '900',
                        marginBottom: '1.5rem',
                        fontFamily: 'Space Grotesk, sans-serif',
                        letterSpacing: '-0.03em'
                    }}>
                        Powered by <span className="text-gradient-animated">Next-Gen AI</span>
                    </h2>
                    <p style={{
                        color: 'var(--text-secondary)',
                        fontSize: '1.25rem',
                        maxWidth: '700px',
                        margin: '0 auto',
                        lineHeight: '1.7'
                    }}>
                        Our multi-modal AI engine breaks down every frame, sound, and pixel to decode the science of virality
                    </p>
                </div>

                <div style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))',
                    gap: '2rem',
                    maxWidth: '1300px',
                    margin: '0 auto 5rem'
                }}>
                    {features.map((feature, i) => (
                        <div
                            key={i}
                            className="feature-card-premium"
                            style={{
                                padding: '3rem',
                                display: 'flex',
                                flexDirection: 'column',
                                gap: '1.5rem',
                                background: i === activeFeature ? 'var(--accent-purple-light)' : 'var(--bg-secondary)',
                                border: i === activeFeature ? '1px solid var(--accent-purple)' : '1px solid var(--border-subtle)',
                                borderRadius: 'var(--radius-xl)',
                                transition: 'all 0.5s ease',
                                transform: i === activeFeature ? 'translateY(-8px)' : 'translateY(0)',
                                cursor: 'pointer',
                                boxShadow: i === activeFeature ? 'var(--shadow-lg)' : 'var(--shadow-md)'
                            }}
                            onClick={() => setActiveFeature(i)}
                        >
                            <div style={{
                                width: '70px',
                                height: '70px',
                                borderRadius: 'var(--radius-lg)',
                                background: feature.color + '15',
                                color: feature.color,
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                position: 'relative',
                                boxShadow: i === activeFeature ? `0 0 30px ${feature.color}40` : 'none'
                            }}>
                                <feature.icon size={36} />
                            </div>
                            <div>
                                <div style={{
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    alignItems: 'flex-start',
                                    marginBottom: '0.5rem'
                                }}>
                                    <h3 style={{
                                        fontSize: '1.75rem',
                                        fontWeight: '700',
                                        color: 'var(--text-primary)'
                                    }}>{feature.title}</h3>
                                    <span style={{
                                        fontSize: '0.75rem',
                                        padding: '0.25rem 0.75rem',
                                        borderRadius: '100px',
                                        background: feature.color + '20',
                                        color: feature.color,
                                        fontWeight: '600'
                                    }}>{feature.stat}</span>
                                </div>
                                <p style={{
                                    color: 'var(--text-secondary)',
                                    lineHeight: '1.7',
                                    marginBottom: '1rem',
                                    fontSize: '1rem'
                                }}>{feature.description}</p>
                                <div style={{
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '0.5rem',
                                    color: feature.color,
                                    fontWeight: '600',
                                    fontSize: '0.9375rem'
                                }}>
                                    <CheckCircle size={18} />
                                    {feature.benefit}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>

                {/* Additional Features Grid */}
                <div style={{
                    maxWidth: '1200px',
                    margin: '0 auto',
                    display: 'grid',
                    gridTemplateColumns: 'repeat(4, 1fr)',
                    gap: '1.5rem'
                }} className="mobile-stack">
                    {advancedFeatures.map((item, i) => (
                        <div key={i} className="mini-feature-card" style={{
                            padding: '2rem 1.5rem',
                            background: 'var(--bg-tertiary)',
                            border: '1px solid var(--border-subtle)',
                            borderRadius: 'var(--radius-lg)',
                            textAlign: 'center',
                            transition: 'all 0.3s ease'
                        }}>
                            <item.icon size={32} style={{
                                color: 'var(--accent-purple)',
                                marginBottom: '1rem',
                                opacity: 0.8
                            }} />
                            <h4 style={{
                                fontWeight: '700',
                                marginBottom: '0.5rem',
                                fontSize: '1.125rem'
                            }}>{item.title}</h4>
                            <p style={{
                                color: 'var(--text-tertiary)',
                                fontSize: '0.875rem',
                                lineHeight: '1.5'
                            }}>{item.desc}</p>
                        </div>
                    ))}
                </div>
            </section>

            {/* Social Proof Section */}
            <section style={{
                padding: '8rem 2rem',
                background: 'linear-gradient(180deg, #FFFFFF 0%, #F5F7FA 100%)'
            }}>
                <div style={{ maxWidth: '1300px', margin: '0 auto' }}>
                    <div style={{ textAlign: 'center', marginBottom: '5rem' }}>
                        <h2 style={{
                            fontSize: '3.5rem',
                            fontWeight: '900',
                            marginBottom: '1rem',
                            fontFamily: 'Space Grotesk, sans-serif',
                            letterSpacing: '-0.03em'
                        }}>
                            Creators Love <span style={{ color: 'var(--accent-purple)' }}>Veyral</span>
                        </h2>
                        <p style={{
                            color: 'var(--text-secondary)',
                            fontSize: '1.25rem'
                        }}>
                            Join thousands seeing exponential growth
                        </p>
                    </div>

                    <div style={{
                        display: 'grid',
                        gridTemplateColumns: 'repeat(3, 1fr)',
                        gap: '2rem'
                    }} className="mobile-stack">
                        {testimonials.map((t, i) => (
                            <div key={i} className="testimonial-card animate-fade-in" style={{
                                padding: '2.5rem',
                                background: 'var(--bg-secondary)',
                                border: '1px solid var(--border-subtle)',
                                borderRadius: 'var(--radius-xl)',
                                boxShadow: 'var(--shadow-md)',
                                animationDelay: `${i * 0.15}s`,
                                transition: 'all 0.3s ease',
                                position: 'relative',
                                overflow: 'hidden'
                            }}>
                                <div style={{
                                    position: 'absolute',
                                    top: '1rem',
                                    right: '1rem',
                                    background: 'var(--accent-green)',
                                    color: 'white',
                                    padding: '0.375rem 0.75rem',
                                    borderRadius: '100px',
                                    fontSize: '0.75rem',
                                    fontWeight: '800'
                                }}>
                                    {t.growth}
                                </div>
                                <p style={{
                                    fontSize: '1.0625rem',
                                    lineHeight: '1.7',
                                    marginBottom: '2rem',
                                    color: 'var(--text-primary)'
                                }}>"{t.content}"</p>
                                <div style={{
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '1rem',
                                    paddingTop: '1.5rem',
                                    borderTop: '1px solid rgba(255, 255, 255, 0.05)'
                                }}>
                                    <img
                                        src={t.avatar}
                                        alt={t.name}
                                        style={{
                                            width: '56px',
                                            height: '56px',
                                            borderRadius: '50%',
                                            border: '2px solid rgba(139, 127, 244, 0.3)'
                                        }}
                                    />
                                    <div>
                                        <div style={{
                                            fontWeight: '700',
                                            display: 'flex',
                                            alignItems: 'center',
                                            gap: '0.5rem',
                                            fontSize: '1.0625rem'
                                        }}>
                                            {t.name}
                                            {t.verified && (
                                                <CheckCircle size={16} style={{ color: 'var(--accent-blue)' }} />
                                            )}
                                        </div>
                                        <div style={{
                                            color: 'var(--text-tertiary)',
                                            fontSize: '0.875rem',
                                            marginTop: '0.125rem'
                                        }}>{t.handle}</div>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Pricing Section */}
            <section id="pricing" style={{ padding: '8rem 2rem' }}>
                <div style={{ maxWidth: '1300px', margin: '0 auto' }}>
                    <div style={{ textAlign: 'center', marginBottom: '5rem' }}>
                        <h2 style={{
                            fontSize: '3.5rem',
                            fontWeight: '900',
                            marginBottom: '1.5rem',
                            fontFamily: 'Space Grotesk, sans-serif',
                            letterSpacing: '-0.03em'
                        }}>
                            Choose Your <span className="text-gradient-animated">Growth Plan</span>
                        </h2>
                        <p style={{
                            color: 'var(--text-secondary)',
                            fontSize: '1.25rem'
                        }}>
                            Start free, upgrade as you grow
                        </p>
                    </div>

                    <div style={{
                        display: 'grid',
                        gridTemplateColumns: 'repeat(3, 1fr)',
                        gap: '2rem',
                        alignItems: 'stretch'
                    }} className="mobile-stack">
                        {pricingPlans.map((plan, i) => (
                            <div key={i} className="pricing-card" style={{
                                padding: '3rem 2.5rem',
                                background: plan.popular ? 'linear-gradient(145deg, var(--accent-purple-light), var(--bg-secondary))' : 'var(--bg-secondary)',
                                border: plan.popular ? '2px solid var(--accent-purple)' : '1px solid var(--border-subtle)',
                                borderRadius: 'var(--radius-xl)',
                                boxShadow: plan.popular ? 'var(--shadow-lg)' : 'var(--shadow-md)',
                                position: 'relative',
                                transform: plan.popular ? 'scale(1.05)' : 'scale(1)',
                                transition: 'all 0.3s ease'
                            }}>
                                {plan.popular && (
                                    <div style={{
                                        position: 'absolute',
                                        top: '-12px',
                                        left: '50%',
                                        transform: 'translateX(-50%)',
                                        background: 'var(--gradient-purple)',
                                        color: 'white',
                                        padding: '0.375rem 1.5rem',
                                        borderRadius: '100px',
                                        fontSize: '0.75rem',
                                        fontWeight: '800',
                                        textTransform: 'uppercase',
                                        letterSpacing: '0.05em'
                                    }}>
                                        Most Popular
                                    </div>
                                )}

                                <div style={{ marginBottom: '2rem' }}>
                                    <h3 style={{
                                        fontSize: '1.75rem',
                                        fontWeight: '800',
                                        marginBottom: '0.5rem'
                                    }}>{plan.name}</h3>
                                    <p style={{
                                        color: 'var(--text-tertiary)',
                                        fontSize: '0.9375rem',
                                        marginBottom: '1.5rem'
                                    }}>{plan.description}</p>
                                    <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.5rem' }}>
                                        <span style={{
                                            fontSize: '4rem',
                                            fontWeight: '900',
                                            fontFamily: 'Space Grotesk, sans-serif',
                                            lineHeight: 1,
                                            color: plan.popular ? 'var(--accent-purple)' : 'var(--text-primary)'
                                        }}>${plan.price}</span>
                                        <span style={{
                                            color: 'var(--text-tertiary)',
                                            fontSize: '1.125rem'
                                        }}>/{plan.period}</span>
                                    </div>
                                </div>

                                <ul style={{
                                    listStyle: 'none',
                                    padding: 0,
                                    marginBottom: '2.5rem',
                                    display: 'flex',
                                    flexDirection: 'column',
                                    gap: '1rem'
                                }}>
                                    {plan.features.map((feature, j) => (
                                        <li key={j} style={{
                                            display: 'flex',
                                            alignItems: 'flex-start',
                                            gap: '0.75rem',
                                            color: 'var(--text-secondary)',
                                            fontSize: '0.9375rem',
                                            lineHeight: '1.6'
                                        }}>
                                            <CheckCircle size={20} style={{
                                                color: 'var(--accent-green)',
                                                flexShrink: 0,
                                                marginTop: '0.125rem'
                                            }} />
                                            {feature}
                                        </li>
                                    ))}
                                </ul>

                                <Link
                                    to="/register"
                                    className={plan.popular ? "btn btn-primary glow-button" : "btn btn-secondary"}
                                    style={{
                                        width: '100%',
                                        padding: '1rem',
                                        fontSize: '1.0625rem',
                                        fontWeight: '700',
                                        justifyContent: 'center'
                                    }}
                                >
                                    {plan.cta}
                                </Link>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Final CTA Section */}
            <section style={{
                padding: '10rem 2rem',
                textAlign: 'center',
                background: 'var(--gradient-purple)',
                color: 'white',
                position: 'relative',
                overflow: 'hidden'
            }}>
                <div style={{
                    position: 'absolute',
                    top: '50%',
                    left: '50%',
                    transform: 'translate(-50%, -50%)',
                    width: '800px',
                    height: '800px',
                    background: 'radial-gradient(circle, rgba(255, 255, 255, 0.1) 0%, transparent 70%)',
                    zIndex: 0
                }}></div>

                <div style={{ position: 'relative', zIndex: 1 }}>
                    <h2 style={{
                        fontSize: 'clamp(2.5rem, 6vw, 4.5rem)',
                        fontWeight: '900',
                        marginBottom: '1.5rem',
                        letterSpacing: '-0.03em',
                        fontFamily: 'Space Grotesk, sans-serif',
                        textShadow: '0 2px 20px rgba(0,0,0,0.2)'
                    }}>
                        Ready to Dominate Your Niche?
                    </h2>
                    <p style={{
                        fontSize: '1.5rem',
                        opacity: 0.95,
                        maxWidth: '750px',
                        margin: '0 auto 3rem',
                        lineHeight: '1.6'
                    }}>
                        Join 50,000+ creators who are using AI to master the algorithm and 10x their reach
                    </p>
                    <div style={{
                        display: 'flex',
                        gap: '1.5rem',
                        justifyContent: 'center',
                        flexWrap: 'wrap'
                    }}>
                        <Link to="/register" className="btn btn-primary" style={{
                            background: 'white',
                            color: 'var(--accent-purple)',
                            padding: '1.5rem 3.5rem',
                            fontSize: '1.25rem',
                            fontWeight: '800',
                            border: 'none',
                            boxShadow: '0 20px 60px rgba(0,0,0,0.3)',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.75rem'
                        }}>
                            Start Free Now
                            <ArrowRight size={24} />
                        </Link>

                    </div>

                    <div style={{
                        marginTop: '3rem',
                        display: 'flex',
                        gap: '3rem',
                        justifyContent: 'center',
                        alignItems: 'center',
                        fontSize: '0.9375rem',
                        opacity: 0.9,
                        flexWrap: 'wrap'
                    }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <Shield size={18} />
                            Secure & Private
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <Clock size={18} />
                            Setup in 60 seconds
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <Award size={18} />
                            Money-back guarantee
                        </div>
                    </div>
                </div>
            </section>

            {/* Footer */}
            <footer style={{
                padding: '5rem 2rem 3rem',
                borderTop: '1px solid var(--border-subtle)',
                background: 'var(--bg-primary)'
            }}>
                <div style={{
                    maxWidth: '1300px',
                    margin: '0 auto',
                    display: 'grid',
                    gridTemplateColumns: '2fr 1fr 1fr 1fr',
                    gap: '4rem',
                    marginBottom: '4rem'
                }} className="mobile-stack">
                    <div>
                        <div style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.75rem',
                            marginBottom: '1.5rem'
                        }}>
                            <div style={{
                                width: '48px',
                                height: '48px',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center'
                            }}>
                                <Sparkles size={40} color="#8B7FF4" />
                            </div>
                            <span style={{
                                fontSize: '1.5rem',
                                fontWeight: '800',
                                fontFamily: 'Space Grotesk, sans-serif',
                                color: 'var(--text-primary)'
                            }}>VEYRAL</span>
                        </div>
                        <p style={{
                            color: 'var(--text-secondary)',
                            lineHeight: '1.7',
                            maxWidth: '350px',
                            marginBottom: '1.5rem',
                            fontSize: '1rem'
                        }}>
                            Decoding the science of attention. Building the next generation of AI-powered content optimization tools for creators worldwide.
                        </p>
                        <div style={{
                            display: 'flex',
                            gap: '1rem'
                        }}>
                            {['Twitter', 'Instagram', 'YouTube', 'TikTok'].map((social) => (
                                <a key={social} href="#" style={{
                                    width: '40px',
                                    height: '40px',
                                    borderRadius: '50%',
                                    background: 'rgba(139, 127, 244, 0.1)',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    color: 'var(--accent-purple)',
                                    transition: 'all 0.3s ease',
                                    border: '1px solid rgba(139, 127, 244, 0.2)'
                                }} className="social-link">
                                    <MessageSquare size={18} />
                                </a>
                            ))}
                        </div>
                    </div>
                    <div>
                        <h4 style={{
                            fontWeight: '700',
                            marginBottom: '1.5rem',
                            fontSize: '1.0625rem'
                        }}>Product</h4>
                        <ul style={{
                            listStyle: 'none',
                            padding: 0,
                            display: 'grid',
                            gap: '0.875rem'
                        }}>
                            {['Features', 'Trend Lab', 'Pricing', 'Case Studies', 'Integrations', 'API'].map((item) => (
                                <li key={item}>
                                    <a href="#" style={{
                                        color: 'var(--text-tertiary)',
                                        transition: 'color 0.2s',
                                        fontSize: '0.9375rem'
                                    }} className="footer-link">{item}</a>
                                </li>
                            ))}
                        </ul>
                    </div>
                    <div>
                        <h4 style={{
                            fontWeight: '700',
                            marginBottom: '1.5rem',
                            fontSize: '1.0625rem'
                        }}>Resources</h4>
                        <ul style={{
                            listStyle: 'none',
                            padding: 0,
                            display: 'grid',
                            gap: '0.875rem'
                        }}>
                            {['Blog', 'Creator Academy', 'Help Center', 'API Docs', 'Community', 'Webinars'].map((item) => (
                                <li key={item}>
                                    <a href="#" style={{
                                        color: 'var(--text-tertiary)',
                                        transition: 'color 0.2s',
                                        fontSize: '0.9375rem'
                                    }} className="footer-link">{item}</a>
                                </li>
                            ))}
                        </ul>
                    </div>
                    <div>
                        <h4 style={{
                            fontWeight: '700',
                            marginBottom: '1.5rem',
                            fontSize: '1.0625rem'
                        }}>Company</h4>
                        <ul style={{
                            listStyle: 'none',
                            padding: 0,
                            display: 'grid',
                            gap: '0.875rem'
                        }}>
                            {['About Us', 'Careers', 'Press Kit', 'Privacy Policy', 'Terms of Service', 'Contact'].map((item) => (
                                <li key={item}>
                                    <a href="#" style={{
                                        color: 'var(--text-tertiary)',
                                        transition: 'color 0.2s',
                                        fontSize: '0.9375rem'
                                    }} className="footer-link">{item}</a>
                                </li>
                            ))}
                        </ul>
                    </div>
                </div>
                <div style={{
                    maxWidth: '1300px',
                    margin: '0 auto',
                    paddingTop: '3rem',
                    borderTop: '1px solid var(--border-subtle)',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    color: 'var(--text-tertiary)',
                    fontSize: '0.875rem',
                    flexWrap: 'wrap',
                    gap: '1rem'
                }}>
                    <div>© 2026 VEYRAL. All rights reserved.</div>
                    <div style={{ display: 'flex', gap: '2rem', alignItems: 'center' }}>
                        <Globe size={18} />
                        <span>English (US)</span>
                    </div>
                </div>
            </footer>

            <style>{`
                @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700;800;900&display=swap');

                .landing-page * {
                    box-sizing: border-box;
                }

                .landing-page .btn-hero {
                    border-radius: var(--radius-md);
                    font-weight: 700;
                    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
                }

                .landing-page .glow-button {
                    position: relative;
                    overflow: hidden;
                }

                .landing-page .glow-button::before {
                    content: '';
                    position: absolute;
                    top: 50%;
                    left: 50%;
                    width: 0;
                    height: 0;
                    border-radius: 50%;
                    background: rgba(255, 255, 255, 0.3);
                    transform: translate(-50%, -50%);
                    transition: width 0.6s, height 0.6s;
                }

                .landing-page .glow-button:hover::before {
                    width: 300px;
                    height: 300px;
                }

                .landing-page .glow-button:hover {
                    transform: translateY(-4px) scale(1.02);
                    box-shadow: 0 20px 40px rgba(139, 127, 244, 0.4);
                }

                .landing-page .glass-button {
                    backdrop-filter: blur(10px);
                    background: rgba(255, 255, 255, 0.05);
                    border: 1px solid rgba(255, 255, 255, 0.1);
                }

                .landing-page .glass-button:hover {
                    background: rgba(255, 255, 255, 0.1);
                    transform: translateY(-4px);
                    box-shadow: 0 12px 24px rgba(0, 0, 0, 0.2);
                }

                .text-gradient-animated {
                    background: linear-gradient(135deg, #8B7FF4 0%, #4A9DFF 30%, #52D9A3 60%, #FF6B9D 100%);
                    background-size: 200% 200%;
                    -webkit-background-clip: text;
                    -webkit-text-fill-color: transparent;
                    background-clip: text;
                    animation: gradient-shift 4s ease infinite;
                }

                @keyframes gradient-shift {
                    0% { background-position: 0% 50%; }
                    50% { background-position: 100% 50%; }
                    100% { background-position: 0% 50%; }
                }

                @keyframes float-orb {
                    0%, 100% { transform: translate(0, 0) scale(1); }
                    33% { transform: translate(30px, -30px) scale(1.1); }
                    66% { transform: translate(-30px, 30px) scale(0.9); }
                }

                @keyframes fade-in-up {
                    from {
                        opacity: 0;
                        transform: translateY(30px);
                    }
                    to {
                        opacity: 1;
                        transform: translateY(0);
                    }
                }

                .animate-fade-in-up {
                    animation: fade-in-up 0.8s cubic-bezier(0.4, 0, 0.2, 1) forwards;
                }

                .animate-fade-in {
                    animation: fade-in-up 0.8s cubic-bezier(0.4, 0, 0.2, 1) forwards;
                    opacity: 0;
                }

                .animate-scale-in {
                    animation: scale-in 1s cubic-bezier(0.4, 0, 0.2, 1) forwards;
                    opacity: 0;
                }

                @keyframes scale-in {
                    from {
                        opacity: 0;
                        transform: scale(0.9);
                    }
                    to {
                        opacity: 1;
                        transform: scale(1);
                    }
                }

                .pulse-dot {
                    width: 8px;
                    height: 8px;
                    border-radius: 50%;
                    background: var(--accent-green);
                    animation: pulse 2s ease-in-out infinite;
                }

                @keyframes pulse {
                    0%, 100% {
                        opacity: 1;
                        box-shadow: 0 0 0 0 rgba(82, 217, 163, 0.7);
                    }
                    50% {
                        opacity: 0.7;
                        box-shadow: 0 0 0 10px rgba(82, 217, 163, 0);
                    }
                }

                .sparkle-icon {
                    animation: sparkle 2s ease-in-out infinite;
                }

                @keyframes sparkle {
                    0%, 100% { transform: rotate(0deg) scale(1); }
                    50% { transform: rotate(180deg) scale(1.2); }
                }

                .nav-sparkle-1 {
                    animation: sparkle 3s ease-in-out infinite;
                    transform-origin: 390px 90px;
                }

                .nav-sparkle-2 {
                    animation: sparkle 4s ease-in-out infinite reverse;
                    transform-origin: 100px 250px;
                }

                .dashboard-preview {
                    transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
                }

                .dashboard-preview:hover {
                    transform: translateY(-10px);
                    box-shadow: 0 60px 120px -20px rgba(0,0,0,0.7), 0 0 80px rgba(139, 127, 244, 0.2);
                }

                .stat-item:hover {
                    transform: translateY(-8px);
                    background: #FFFFFF;
                    border-color: var(--accent-purple);
                    box-shadow: 0 20px 40px rgba(139, 127, 244, 0.15);
                }

                .process-step:hover {
                    transform: translateY(-8px);
                    background: #FFFFFF;
                    border-color: var(--accent-purple);
                    box-shadow: 0 20px 40px rgba(139, 127, 244, 0.15);
                }

                .feature-card-premium:hover {
                    transform: translateY(-8px);
                    box-shadow: 0 20px 40px rgba(139, 127, 244, 0.2);
                }

                .mini-feature-card:hover {
                    background: #FFFFFF;
                    border-color: var(--accent-purple);
                    transform: translateY(-4px);
                    box-shadow: 0 10px 25px rgba(139, 127, 244, 0.15);
                }

                .testimonial-card:hover {
                    transform: translateY(-8px);
                    border-color: var(--accent-purple);
                    background: var(--bg-hover);
                }

                .pricing-card:hover {
                    transform: scale(1.02) !important;
                    border-color: var(--accent-purple);
                    background: var(--bg-secondary);
                }

                .brand-logo:hover {
                    opacity: 0.8 !important;
                    transform: scale(1.05);
                }

                .social-link:hover {
                    background: rgba(139, 127, 244, 0.2);
                    transform: translateY(-2px);
                }

                .footer-link:hover {
                    color: var(--accent-purple) !important;
                }

                .nav-links a:hover {
                    color: var(--text-primary) !important;
                }

                @media (max-width: 768px) {
                    .mobile-stack {
                        grid-template-columns: 1fr !important;
                        gap: 2rem !important;
                    }
                    .nav-links {
                        display: none !important;
                    }
                    .cursor-glow {
                        display: none !important;
                    }
                    .hero-bg-orb {
                        display: none !important;
                    }
                    .step-connector {
                        display: none !important;
                    }
                }

                @media (max-width: 480px) {
                    .cta-group {
                        flex-direction: column !important;
                        width: 100%;
                    }
                    .cta-group .btn {
                        width: 100% !important;
                    }
                }
            `}</style>
        </div>
    );
};

export default Landing;