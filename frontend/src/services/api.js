/**
 * VEYRAL API Service
 * 
 * Centralized API client with JWT auth, refresh token handling,
 * and proper error management.
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const API_V1 = `${API_BASE_URL}/api/v1`;

// Debug: Log the API URL being used
console.log('🔧 VEYRAL API configured:', API_V1);

// Create axios instance
const api = axios.create({
    baseURL: API_V1,
    headers: {
        'Content-Type': 'application/json',
    },
    timeout: 180000, // 3 minutes (for long AI analyses)
});

// ─── Request Interceptor: Attach JWT token ───
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
}, (error) => Promise.reject(error));

// ─── Response Interceptor: Handle 401 + Token Refresh ───
let isRefreshing = false;
let failedQueue = [];

const processQueue = (error, token = null) => {
    failedQueue.forEach(prom => {
        if (error) {
            prom.reject(error);
        } else {
            prom.resolve(token);
        }
    });
    failedQueue = [];
};

api.interceptors.response.use(
    (response) => response,
    async (error) => {
        const originalRequest = error.config;

        // If 401 and not already retrying
        if (error.response?.status === 401 && !originalRequest._retry) {
            if (isRefreshing) {
                return new Promise((resolve, reject) => {
                    failedQueue.push({ resolve, reject });
                }).then(token => {
                    originalRequest.headers.Authorization = `Bearer ${token}`;
                    return api(originalRequest);
                }).catch(err => Promise.reject(err));
            }

            originalRequest._retry = true;
            isRefreshing = true;

            const refreshToken = localStorage.getItem('refresh_token');
            if (!refreshToken) {
                // No refresh token — force logout
                localStorage.removeItem('access_token');
                localStorage.removeItem('refresh_token');
                localStorage.removeItem('user');
                window.location.href = '/';
                return Promise.reject(error);
            }

            try {
                const response = await axios.post(`${API_V1}/auth/refresh`, {
                    refresh_token: refreshToken,
                });

                const { access_token, refresh_token: newRefreshToken } = response.data;
                localStorage.setItem('access_token', access_token);
                if (newRefreshToken) {
                    localStorage.setItem('refresh_token', newRefreshToken);
                }

                api.defaults.headers.Authorization = `Bearer ${access_token}`;
                processQueue(null, access_token);

                originalRequest.headers.Authorization = `Bearer ${access_token}`;
                return api(originalRequest);
            } catch (refreshError) {
                processQueue(refreshError, null);
                localStorage.removeItem('access_token');
                localStorage.removeItem('refresh_token');
                localStorage.removeItem('user');
                window.location.href = '/';
                return Promise.reject(refreshError);
            } finally {
                isRefreshing = false;
            }
        }

        return Promise.reject(error);
    }
);

// ═══════════════════════════════════════════════════════════
// AUTH API
// ═══════════════════════════════════════════════════════════
export const authAPI = {
    login: (email, password) =>
        api.post('/auth/login', { email, password }),

    register: (email, password, full_name) =>
        api.post('/auth/register', { email, password, full_name }),

    getCurrentUser: () =>
        api.get('/auth/me'),

    updateProfile: (data) =>
        api.put('/auth/me', data),

    refreshToken: (refreshToken) =>
        api.post('/auth/refresh', { refresh_token: refreshToken }),
};

// ═══════════════════════════════════════════════════════════
// VIDEO API
// ═══════════════════════════════════════════════════════════
export const videoAPI = {
    getAll: () => api.get('/videos'),

    getById: (id) => api.get(`/videos/${id}`),

    getStatus: (id) => api.get(`/videos/${id}/status`),

    upload: (formData, onProgress) =>
        api.post('/videos/upload', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
            timeout: 300000, // 5 min for uploads
            onUploadProgress: (progressEvent) => {
                const total = progressEvent.total || 0;
                const pct = total > 0
                    ? Math.round((progressEvent.loaded * 100) / total)
                    : 0;
                onProgress?.(pct);
            },
        }),

    analyze: (videoId, config) =>
        api.post(`/videos/${videoId}/analyze`, config),

    getAnalysis: (videoId) => api.get(`/videos/${videoId}/analysis`),

    download: (videoId) =>
        api.get(`/videos/${videoId}/download`, { responseType: 'blob' }),

    delete: (id) => api.delete(`/videos/${id}`),

    getVideoStreamUrl: (videoId) => {
        const token = localStorage.getItem('access_token');
        return `${API_V1}/videos/${videoId}/stream?token=${token}`;
    }
};

// ═══════════════════════════════════════════════════════════
// ANALYSIS API
// ═══════════════════════════════════════════════════════════
export const analysisAPI = {
    getById: (analysisId) => api.get(`/analysis/${analysisId}`),

    requestAI: (analysisId) => api.post(`/analysis/${analysisId}/request-ai`),
    transcribe: (analysisId) => api.post(`/analysis/${analysisId}/transcribe`),

    aiChat: (analysisId, question) =>
        api.post(`/analysis/${analysisId}/ai-chat`, { question }),
};

// ═══════════════════════════════════════════════════════════
// VEYRAL PREMIUM API
// ═══════════════════════════════════════════════════════════
export const veyralAPI = {
    completeAnalysis: (data) => api.post('/veyral/analyze/complete', data),

    quickAnalysis: (data) => api.post('/veyral/analyze/quick', data),

    getInsights: (videoId) => api.get(`/veyral/insights/${videoId}`),

    getSubscription: () => api.get('/veyral/subscription'),

    getDashboard: () => api.get('/veyral/dashboard'),

    getROI: () => api.get('/veyral/analytics/roi'),
    generateScript: (data) => api.post('/scripts/generate', data),
};

// ═══════════════════════════════════════════════════════════
// AI COACH API (Consultant Evolution)
// ═══════════════════════════════════════════════════════════
export const coachAPI = {
    consult: (message) =>
        api.post('/ai-coach/consult', { message }),

    getHistory: () =>
        api.get('/ai-coach/history'),

    getMemory: () =>
        api.get('/ai-coach/memory'),

    getRoadmap: () =>
        api.get('/ai-coach/roadmap'),

    generateRoadmap: (goal) =>
        api.post('/ai-coach/roadmap/generate', { goal }),

    repairScript: (script, style = "viral") =>
        api.post('/ai-coach/script-repair', { script, style }),

    clearHistory: () =>
        api.delete('/ai-coach/history/clear'),

    clearMemory: () =>
        api.delete('/ai-coach/memory/clear'),

    // Legacy (kept for fallback)
    getWeeklyReview: () => api.get('/veyral/coach/weekly-review'),
    getCreatorProfile: () => api.get('/veyral/coach/profile'),
    getDailyTasks: () => api.get('/veyral/coach/daily-tasks'),
    getPerformanceHistory: () => api.get('/veyral/coach/performance-history'),
};

// ═══════════════════════════════════════════════════════════
// INTELLIGENCE API
// ═══════════════════════════════════════════════════════════
export const intelligenceAPI = {
    getEverything: () => api.get('/intelligence'),
    getGrowthForecast: () => api.get('/intelligence/growth-forecast'),
    getPostingOptimization: () => api.get('/intelligence/posting-optimization'),
    getRevenueProjection: () => api.get('/intelligence/revenue-projection'),
    getRiskAssessment: () => api.get('/intelligence/risk-assessment'),
    refresh: () => api.post('/intelligence/refresh'),
    reset: () => api.delete('/intelligence/reset'),
};

// ═══════════════════════════════════════════════════════════
// TRENDS API (Market Intelligence Evolution)
// ═══════════════════════════════════════════════════════════
export const trendsAPI = {
    getTrends: (filters = {}) => {
        // Build query string from filters object (niche, platform, category, etc.)
        const cleanFilters = Object.fromEntries(
            Object.entries(filters).filter(([, v]) => v !== undefined && v !== null && v !== '')
        );
        const params = new URLSearchParams(cleanFilters).toString();
        return api.get(params ? `/trends?${params}` : '/trends');
    },

    getSounds: (platform = 'all') =>
        api.get(`/trends/sounds?platform=${encodeURIComponent(platform)}`),

    getHashtags: (platform = 'all') =>
        api.get(`/trends/hashtags?platform=${encodeURIComponent(platform)}`),

    triggerDiscovery: (category = 'general') =>
        api.post(`/trends/discovery?category=${encodeURIComponent(category)}`),

    getArbitrage: () =>
        api.get('/trends/arbitrage'),

    getViralHooks: (niche = 'all') =>
        api.get(`/trends/hooks?niche=${encodeURIComponent(niche)}`),
};

// Legacy export for backward compatibility
export const apiService = {
    login: authAPI.login,
    register: authAPI.register,
    getVideos: videoAPI.getAll,
    getVideoAnalysis: videoAPI.getAnalysis,
    uploadVideo: videoAPI.upload,
    analyzeVideo: videoAPI.analyze,
    sendMessage: coachAPI.sendMessage,

    // Trends Intelligence
    getTrends: (filters) => trendsAPI.getTrends(filters),
    getTrendingSounds: (platform) => trendsAPI.getSounds(platform),
    getTrendingHashtags: (platform) => trendsAPI.getHashtags(platform),
    generateScript: (data) => veyralAPI.generateScript(data),
};

export default api;
