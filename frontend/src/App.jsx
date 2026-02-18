/**
 * VEYRAL App — Main Application Component
 * 
 * Uses AuthContext for enterprise-grade authentication.
 * All routes are protected — no mock auth allowed.
 */

import React from 'react';
import { Sparkles } from 'lucide-react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import Sidebar from './components/Sidebar';

import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import AICoach from './pages/AICoach';
import TrendLabEnhanced from './pages/TrendLabEnhanced';
import Analytics from './pages/Analytics';
import IntelligenceDashboard from './pages/IntelligenceDashboard';
import UploadAnalyze from './pages/UploadAnalyze';
import Scripts from './pages/Scripts';
import Sounds from './pages/Sounds';
import Settings from './pages/Settings';
import Landing from './pages/Landing';


// Protected Route wrapper
const ProtectedRoute = ({ children }) => {
    const { isAuthenticated, loading } = useAuth();

    if (loading) {
        return (
            <div className="premium-loading-overlay">
                <div className="premium-logo-container">
                    <div className="logo-glow"></div>
                    <div className="premium-logo-inner">
                        <Sparkles size={80} color="#8B7FF4" />
                    </div>
                </div>
            </div>
        );
    }


    if (!isAuthenticated) {
        return <Navigate to="/login" replace />;
    }

    return children;
};

// Main App Layout (authenticated)
const AppLayout = () => {
    const { user, logout } = useAuth();
    const getIsDesktop = () => (typeof window !== 'undefined' ? window.innerWidth >= 1024 : true);
    const getInitialSidebar = () => (getIsDesktop() ? 'collapsed' : 'closed');

    const [isDesktop, setIsDesktop] = React.useState(getIsDesktop);
    // states: open, collapsed, closed
    const [sidebarState, setSidebarState] = React.useState(getInitialSidebar);

    React.useEffect(() => {
        const onResize = () => {
            setIsDesktop(getIsDesktop());
        };
        window.addEventListener('resize', onResize);
        return () => window.removeEventListener('resize', onResize);
    }, []);

    React.useEffect(() => {
        if (!isDesktop && sidebarState === 'collapsed') {
            setSidebarState('closed');
        }
        if (isDesktop && sidebarState === 'closed') {
            setSidebarState('collapsed');
        }
    }, [isDesktop, sidebarState]);

    const getPaddingLeft = () => {
        if (!isDesktop) return '0px';
        if (sidebarState === 'open') return '280px';
        if (sidebarState === 'collapsed') return '80px';
        return '0px';
    };

    return (
        <div style={{
            display: 'flex',
            minHeight: '100vh',
            background: 'var(--bg-primary)',
            overflowX: 'hidden'
        }}>
            <Sidebar
                user={user}
                onLogout={logout}
                state={sidebarState}
                onStateChange={setSidebarState}
                isDesktop={isDesktop}
            />
            <main style={{
                paddingLeft: getPaddingLeft(),
                width: '100%',
                minHeight: '100vh',
                transition: 'padding-left var(--transition-base)',
                background: 'var(--bg-primary)',
                overflowX: 'hidden'
            }}>
                <Routes>
                    <Route path="/dashboard" element={<Dashboard />} />
                    <Route path="/upload" element={<UploadAnalyze />} />
                    <Route path="/ai-coach" element={<AICoach />} />
                    <Route path="/analytics" element={<Analytics />} />
                    <Route path="/intelligence" element={<IntelligenceDashboard />} />
                    <Route path="/trends" element={<TrendLabEnhanced />} />
                    <Route path="/sounds" element={<Sounds />} />
                    <Route path="/scripts" element={<Scripts />} />
                    <Route path="/settings" element={<Settings />} />
                    <Route path="*" element={<Navigate to="/dashboard" replace />} />
                </Routes>
            </main>
        </div>
    );
};

// Wrapper to handle global loading and redirects for public pages
const PublicRoute = ({ children, redirectTo = "/dashboard" }) => {
    const { isAuthenticated, loading } = useAuth();

    if (loading) {
        return (
            <div className="premium-loading-overlay">
                <div className="premium-logo-container">
                    <div className="logo-glow"></div>
                    <div className="premium-logo-inner">
                        <Sparkles size={100} color="#8B7FF4" />
                    </div>
                </div>
            </div>
        );
    }

    if (isAuthenticated) {
        return <Navigate to={redirectTo} replace />;
    }

    return children;
};

// Login Page wrapper
const LoginPage = () => {
    const { login, register } = useAuth();

    const handleLogin = async ({ email, password, isRegister, name }) => {
        if (isRegister) {
            await register(email, password, name);
        } else {
            await login(email, password);
        }
    };

    return <Login onLogin={handleLogin} />;
};

function App() {
    return (
        <AuthProvider>
            <Router>
                <Routes>
                    <Route
                        path="/"
                        element={
                            <PublicRoute>
                                <Landing />
                            </PublicRoute>
                        }
                    />
                    <Route
                        path="/login"
                        element={
                            <PublicRoute>
                                <LoginPage />
                            </PublicRoute>
                        }
                    />
                    <Route path="/*" element={
                        <ProtectedRoute>
                            <AppLayout />
                        </ProtectedRoute>
                    } />
                </Routes>
            </Router>
        </AuthProvider>
    );
}

export default App;
