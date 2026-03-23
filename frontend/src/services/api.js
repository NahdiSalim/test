import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const chatAPI = {
  sendMessage: async (message) => {
    const response = await api.post('/api/chat', { message });
    return response.data;
  },
};

export const diagnosticAPI = {
  getLatestAlerts: async (limit = 20) => {
    const response = await api.get('/api/diagnostics/latest', {
      params: { limit },
    });
    return response.data;
  },

  triggerAnalysis: async (timeWindowHours = 1) => {
    const response = await api.post('/api/diagnostics/analyze', {
      time_window_hours: timeWindowHours,
    });
    return response.data;
  },

  getSummary: async () => {
    const response = await api.get('/api/summary');
    return response.data;
  },
};

export const kpiAPI = {
  getRealtimeKPIs: async (limit = 100) => {
    const response = await api.get('/api/kpis/realtime', {
      params: { limit },
    });
    return response.data;
  },

  getCellStatus: async (cellId) => {
    const response = await api.get(`/api/cells/${cellId}/status`);
    return response.data;
  },

  listCells: async () => {
    const response = await api.get('/api/cells/list');
    return response.data;
  },
};

export const healthAPI = {
  check: async () => {
    const response = await api.get('/health');
    return response.data;
  },
};

export default api;
