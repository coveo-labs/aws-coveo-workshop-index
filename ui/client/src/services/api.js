import axios from 'axios';

const API_BASE = process.env.NODE_ENV === 'production' ? '' : 'http://localhost:3003';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`🚀 API Request: ${config.method?.toUpperCase()} ${config.url}`);
    console.log('📤 Request data:', config.data);
    return config;
  },
  (error) => {
    console.error('❌ API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for logging
api.interceptors.response.use(
  (response) => {
    console.log(`✅ API Response: ${response.config.url}`);
    console.log('📥 Response status:', response.status);
    console.log('📊 Response data:', response.data);
    return response;
  },
  (error) => {
    console.error('❌ API Response Error:', error.response?.status, error.response?.statusText);
    console.error('❌ Error data:', error.response?.data);
    console.error('❌ Error message:', error.message);
    return Promise.reject(error);
  }
);

export const searchAPI = async (query, facets = {}, backendMode = 'coveo', numberOfResults = 12, firstResult = 0) => {
  try {
    const response = await api.post('/api/search', {
      query,
      facets,
      backendMode,
      numberOfResults,
      firstResult
    });
    return response.data;
  } catch (error) {
    throw new Error(`Search failed: ${error.response?.data?.error || error.message}`);
  }
};

export const passageAPI = async (query, backendMode = 'coveo', numberOfPassages = 5) => {
  try {
    const response = await api.post('/api/passages', {
      query,
      backendMode,
      numberOfPassages
    });
    return response.data;
  } catch (error) {
    throw new Error(`Passage retrieval failed: ${error.response?.data?.error || error.message}`);
  }
};

export const answerAPI = async (query, backendMode = 'coveo') => {
  try {
    const response = await api.post('/api/answer', {
      query,
      backendMode
    });
    return response.data;
  } catch (error) {
    throw new Error(`Answer generation failed: ${error.response?.data?.error || error.message}`);
  }
};

export const chatAPI = async (message, sessionId, backendMode = 'coveo') => {
  try {
    const response = await api.post('/api/chat', {
      message,
      sessionId,
      backendMode
    });
    return response.data;
  } catch (error) {
    throw new Error(`Chat failed: ${error.response?.data?.error || error.message}`);
  }
};

export const suggestAPI = async (query, count = 5) => {
  try {
    const response = await api.post('/api/suggest', {
      query,
      count
    });
    return response.data;
  } catch (error) {
    throw new Error(`Suggestions failed: ${error.response?.data?.error || error.message}`);
  }
};

export const htmlAPI = async (query, uniqueId, requestedOutputSize = 0) => {
  try {
    const response = await api.post('/api/html', {
      query,
      uniqueId,
      requestedOutputSize
    });
    return response.data;
  } catch (error) {
    throw new Error(`HTML content retrieval failed: ${error.response?.data?.error || error.message}`);
  }
};

export const testAPI = async () => {
  try {
    const response = await api.get('/api/test');
    return response.data;
  } catch (error) {
    throw new Error(`Test failed: ${error.response?.data?.error || error.message}`);
  }
};

export default api;