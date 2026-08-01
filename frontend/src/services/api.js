/**
 * API client service for NPA Prediction App.
 * Provides consistent request/response handling with JWT authentication.
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

// Get auth token from localStorage
const getAuthToken = () => {
  return localStorage.getItem('token');
};

// Set auth token in localStorage
const setAuthToken = (token) => {
  if (token) {
    localStorage.setItem('token', token);
  } else {
    localStorage.removeItem('token');
  }
};

// Create headers with optional auth token
const createHeaders = (includeAuth = true) => {
  const headers = {
    'Content-Type': 'application/json',
  };

  if (includeAuth) {
    const token = getAuthToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
  }

  return headers;
};

// Generic API request function
const apiRequest = async (endpoint, options = {}) => {
  const url = `${API_BASE_URL}${endpoint}`;
  const config = {
    headers: createHeaders(options.requireAuth !== false),
    ...options,
  };

  try {
    const response = await fetch(url, config);

    // Handle 401 Unauthorized - clear token and redirect
    if (response.status === 401) {
      setAuthToken(null);
      window.dispatchEvent(new Event('auth:logout'));
      throw new Error('Authentication required. Please log in.');
    }

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      const errorMessage = data?.detail || data?.message || response.statusText;
      throw new Error(errorMessage);
    }

    return data;
  } catch (error) {
    if (error.name === 'TypeError') {
      throw new Error('Network error. Please check your connection.');
    }
    throw error;
  }
};

// Auth API methods
export const authAPI = {
  signup: async (email, password, name) => {
    const data = await apiRequest('/auth/signup', {
      method: 'POST',
      requireAuth: false,
      body: JSON.stringify({ email, password, name }),
    });
    if (data.access_token) {
      setAuthToken(data.access_token);
    }
    return data;
  },

  login: async (email, password) => {
    const data = await apiRequest('/auth/login', {
      method: 'POST',
      requireAuth: false,
      body: JSON.stringify({ email, password }),
    });
    if (data.access_token) {
      setAuthToken(data.access_token);
    }
    return data;
  },

  logout: () => {
    setAuthToken(null);
    window.dispatchEvent(new Event('auth:logout'));
  },

  getCurrentUser: async () => {
    return apiRequest('/auth/me');
  },

  forgotPassword: async (email) => {
    return apiRequest('/auth/forgot-password', {
      method: 'POST',
      requireAuth: false,
      body: JSON.stringify({ email }),
    });
  },

  resetPassword: async (token, newPassword) => {
    return apiRequest('/auth/reset-password', {
      method: 'POST',
      requireAuth: false,
      body: JSON.stringify({ token, new_password: newPassword }),
    });
  },
};

// Prediction API methods
export const predictionAPI = {
  predict: async (inputData) => {
    return apiRequest('/predict', {
      method: 'POST',
      body: JSON.stringify(inputData),
    });
  },

  getModelMetrics: async () => {
    return apiRequest('/model-metrics');
  },

  getFeatureImportance: async () => {
    return apiRequest('/feature-importance');
  },
};

// Health check
export const healthAPI = {
  check: async () => {
    return apiRequest('/api/health');
  },
};

export { getAuthToken, setAuthToken };
export default apiRequest;
