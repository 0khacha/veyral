/**
 * Authentication Context
 * 
 * Enterprise-grade auth state management with JWT tokens,
 * automatic refresh, and secure session handling.
 */

import { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { authAPI } from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    // Check for existing auth on mount
    useEffect(() => {
        const token = localStorage.getItem('access_token');
        if (token) {
            fetchCurrentUser().catch(() => {
                // Token expired or invalid — clear and show login
                logout();
            });
        } else {
            setLoading(false);
        }
    }, []);

    const fetchCurrentUser = useCallback(async () => {
        try {
            const response = await authAPI.getCurrentUser();
            const userData = response.data;
            setUser(userData);
            // Persist user data for quick rehydration
            localStorage.setItem('user', JSON.stringify(userData));
            return userData;
        } catch (error) {
            console.error('Failed to fetch user:', error);
            throw error;
        } finally {
            setLoading(false);
        }
    }, []);

    const login = useCallback(async (email, password) => {
        const response = await authAPI.login(email, password);
        const { access_token, refresh_token } = response.data;

        localStorage.setItem('access_token', access_token);
        localStorage.setItem('refresh_token', refresh_token);

        // Fetch full user profile
        const userData = await fetchCurrentUser();
        return userData;
    }, [fetchCurrentUser]);

    const register = useCallback(async (email, password, name) => {
        await authAPI.register(email, password, name);
        // Auto-login after registration
        return await login(email, password);
    }, [login]);

    const updateProfile = useCallback(async (data) => {
        const response = await authAPI.updateProfile(data);
        const userData = response.data;
        setUser(userData);
        localStorage.setItem('user', JSON.stringify(userData));
        return userData;
    }, []);

    const logout = useCallback(() => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        setUser(null);
        setLoading(false);
    }, []);

    const value = {
        user,
        loading,
        login,
        register,
        logout,
        updateProfile,
        isAuthenticated: !!user,
        fetchCurrentUser,
    };

    return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within AuthProvider');
    }
    return context;
};
