/**
 * API Client
 * 
 * Axios instance configured for the Viral Video Optimizer API.
 */

import axios from 'axios';

// Hardcoded to 127.0.0.1 to fix Windows connection issues
const API_BASE_URL = 'http://127.0.0.1:8000';
// const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

// Create axios instance
const api = axios.create({
    baseURL: `${API_BASE_URL}/api/v1`,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor - add auth token
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

// Response interceptor - handle token refresh
api.interceptors.response.use(
    (response) => response,
    async (error) => {
        const originalRequest = error.config;

        // Don't try to refresh token for login/register endpoints
        const isAuthEndpoint = originalRequest.url?.includes('/auth/login') ||
            originalRequest.url?.includes('/auth/register');

        // If 401 and not already retried, try to refresh token
        if (error.response?.status === 401 && !originalRequest._retry && !isAuthEndpoint) {
            originalRequest._retry = true;

            try {
                const refreshToken = localStorage.getItem('refresh_token');

                if (!refreshToken) {
                    throw new Error('No refresh token available');
                }

                const response = await axios.post(`${API_BASE_URL}/api/v1/auth/refresh`, {
                    refresh_token: refreshToken,
                });

                const { access_token, refresh_token } = response.data;
                localStorage.setItem('access_token', access_token);
                localStorage.setItem('refresh_token', refresh_token);

                originalRequest.headers.Authorization = `Bearer ${access_token}`;
                return api(originalRequest);
            } catch (refreshError) {
                // Refresh failed, logout user
                localStorage.removeItem('access_token');
                localStorage.removeItem('refresh_token');
                if (window.location.pathname !== '/login') {
                    window.location.href = '/login';
                }
                return Promise.reject(refreshError);
            }
        }

        return Promise.reject(error);
    }
);

// Auth API
export const authAPI = {
    register: (email, password) =>
        api.post('/auth/register', { email, password }),

    login: (email, password) =>
        api.post('/auth/login', { email, password }),

    getCurrentUser: () =>
        api.get('/auth/me'),
};

// Videos API
export const videosAPI = {
    upload: (file, onUploadProgress) => {
        const formData = new FormData();
        formData.append('file', file);

        return api.post('/videos/upload', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
            onUploadProgress,
        });
    },

    list: (skip = 0, limit = 100) =>
        api.get('/videos', { params: { skip, limit } }),

    get: (videoId) =>
        api.get(`/videos/${videoId}`),

    getAnalysis: (videoId) =>
        api.get(`/videos/${videoId}/analysis`),

    delete: (videoId) =>
        api.delete(`/videos/${videoId}`),

    reanalyze: (videoId) =>
        api.post(`/videos/${videoId}/reanalyze`),

    reportPerformance: (videoId, data) =>
        api.post(`/videos/${videoId}/report-performance`, null, { params: data }),

    getStreamUrl: (videoId) => {
        const token = localStorage.getItem('access_token');
        if (!token) return null;
        return `${API_BASE_URL}/api/v1/videos/${videoId}/stream?token=${token}`;
    },
};

// Analysis API
export const analysisAPI = {
    get: (analysisId) =>
        api.get(`/analysis/${analysisId}`),

    requestAI: (analysisId) =>
        api.post(`/analysis/${analysisId}/request-ai`),

    chat: (analysisId, question) =>
        api.post(`/analysis/${analysisId}/ai-chat`, { question }),
};


export default api;
