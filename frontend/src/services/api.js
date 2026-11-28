import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor for attaching auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('insightai_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Interceptor for handling token expiration
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const refreshToken = localStorage.getItem('insightai_refresh_token');
      if (refreshToken) {
        try {
          const res = await axios.post(`${API_BASE_URL}/auth/refresh`, {
            refresh_token: refreshToken,
          });
          const newToken = res.data.access_token;
          localStorage.setItem('insightai_token', newToken);
          originalRequest.headers.Authorization = `Bearer ${newToken}`;
          return api(originalRequest);
        } catch (refreshErr) {
          localStorage.removeItem('insightai_token');
          localStorage.removeItem('insightai_refresh_token');
          localStorage.removeItem('insightai_user');
          if (window.location.pathname.startsWith('/admin')) {
            window.location.href = '/login';
          }
        }
      }
    }
    return Promise.reject(error);
  }
);

// API Endpoints
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  getMe: () => api.get('/auth/me'),
  updateProfile: (data) => api.put('/auth/profile', data),
};

export const feedbackAPI = {
  submit: (feedbackData) => api.post('/feedback', feedbackData),
  list: (params) => api.get('/feedback', { params }),
  getById: (id) => api.get(`/feedback/${id}`),
  getByTrackingId: (trackingId) => api.get(`/feedback/tracking/${trackingId}`),
  updateStatus: (id, data) => api.patch(`/feedback/${id}/status`, data),
  update: (id, data) => api.patch(`/feedback/${id}`, data),
  assignAgent: (id, data) => api.post(`/feedback/${id}/assign`, data),
  addNote: (id, data) => api.post(`/feedback/${id}/notes`, data),
  delete: (id) => api.delete(`/feedback/${id}`),
  getExportUrl: (params) => {
    const query = new URLSearchParams(params).toString();
    return `${API_BASE_URL}/feedback/export/csv?${query}`;
  },
};

export const mlAPI = {
  predictFull: (data) => api.post('/ml/predict', data),
  predictSentiment: (text) => api.post('/ml/sentiment', { text }),
  predictEmotion: (text) => api.post('/ml/emotion', { text }),
  classifyCategory: (text) => api.post('/ml/classify', { text }),
  predictPriority: (data) => api.post('/ml/priority', data),
  getInsights: () => api.get('/ml/insights'),
};

export const analyticsAPI = {
  getSummary: (days = 30) => api.get('/analytics/summary', { params: { days } }),
  getSentiment: () => api.get('/analytics/sentiment'),
  getCategories: () => api.get('/analytics/categories'),
  getTrends: () => api.get('/analytics/trends'),
  getRatings: () => api.get('/analytics/ratings'),
};

export const agentsAPI = {
  list: () => api.get('/agents'),
};

export default api;
