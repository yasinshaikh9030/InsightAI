// Centralized API configuration for local and cloud deployments (e.g. Vercel -> Render)
export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
export const API_URL = `${API_BASE_URL}/api`;
