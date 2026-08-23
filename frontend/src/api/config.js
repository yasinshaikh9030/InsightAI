// Centralized API configuration for local and cloud deployments
const isLocalhost = typeof window !== 'undefined' && 
  (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1');

// On localhost, connect to local backend on port 8000 (or VITE_LOCAL_API_URL)
// On cloud deployment (e.g. Vercel), connect to Railway deployment URL
export const API_BASE_URL = (isLocalhost
  ? (import.meta.env.VITE_LOCAL_API_URL || 'http://localhost:8000')
  : (import.meta.env.VITE_API_URL || 'https://insightai-backend-production-b726.up.railway.app')
).replace(/\/+$/, '');

export const API_URL = `${API_BASE_URL}/api`;


