/**
 * API service for communicating with the backend.
 * All HTTP requests to the backend are handled here.
 */

import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Create axios instance with default config
const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Unauthorized - clear token and redirect to login
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Authentication
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  getCurrentUser: () => api.get('/auth/me'),
}

// Documents
export const documentsAPI = {
  getAll: (params = {}) => api.get('/documents/', { params }),
  getById: (id) => api.get(`/documents/${id}`),
  create: (data) => api.post('/documents/', data),
  update: (id, data) => api.put(`/documents/${id}`, data),
  delete: (id) => api.delete(`/documents/${id}`),
  upload: (formData) => api.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
  analyze: (id) => api.post(`/documents/${id}/analyze`),
  getStats: () => api.get('/documents/stats'),
}

// Entities
export const entitiesAPI = {
  getAll: (params = {}) => api.get('/entities/', { params }),
  search: (query) => api.get('/entities/search', { params: { query } }),
  getStats: () => api.get('/entities/stats'),
}

// Chat
export const chatAPI = {
  sendMessage: (message) => api.post('/chat/', message),
  getTimeline: (limit = 50) => api.get('/chat/timeline', { params: { limit } }),
}

export default api
