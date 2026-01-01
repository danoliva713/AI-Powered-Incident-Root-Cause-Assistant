import axios, { AxiosInstance, AxiosError } from 'axios';
import type {
  Incident,
  AnalysisResult,
  Postmortem,
  DashboardStats,
  IncidentTrend,
  Settings,
  ObservabilityProvider,
  LLMProvider,
  PaginatedResponse,
  ApiError,
} from './types';

// Get API base URL from environment variable
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance with default config
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
apiClient.interceptors.request.use(
  (config) => {
    console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiError>) => {
    const message = error.response?.data?.detail || error.message || 'An error occurred';
    console.error('[API Error]:', message);
    return Promise.reject({
      message,
      status: error.response?.status,
      data: error.response?.data,
    });
  }
);

// ===== Incidents API =====

export const incidentsApi = {
  // Get all incidents with optional filtering
  getAll: async (params?: {
    status?: string;
    severity?: string;
    page?: number;
    page_size?: number;
  }): Promise<PaginatedResponse<Incident>> => {
    const response = await apiClient.get('/api/incidents', { params });
    return response.data;
  },

  // Get single incident by ID
  getById: async (id: string): Promise<Incident> => {
    const response = await apiClient.get(`/api/incidents/${id}`);
    return response.data;
  },

  // Create new incident
  create: async (data: {
    title: string;
    description: string;
    severity: string;
    affected_services?: string[];
  }): Promise<Incident> => {
    const response = await apiClient.post('/api/incidents', data);
    return response.data;
  },

  // Update incident
  update: async (
    id: string,
    data: Partial<{
      title: string;
      description: string;
      severity: string;
      status: string;
      affected_services: string[];
    }>
  ): Promise<Incident> => {
    const response = await apiClient.patch(`/api/incidents/${id}`, data);
    return response.data;
  },

  // Delete incident
  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/api/incidents/${id}`);
  },

  // Trigger analysis for incident
  triggerAnalysis: async (id: string): Promise<AnalysisResult> => {
    const response = await apiClient.post(`/api/incidents/${id}/analyze`);
    return response.data;
  },

  // Get analysis results
  getAnalysis: async (id: string): Promise<AnalysisResult> => {
    const response = await apiClient.get(`/api/incidents/${id}/analysis`);
    return response.data;
  },
};

// ===== Dashboard API =====

export const dashboardApi = {
  // Get dashboard statistics
  getStats: async (): Promise<DashboardStats> => {
    const response = await apiClient.get('/api/dashboard/stats');
    return response.data;
  },

  // Get incident trends over time
  getTrends: async (params?: {
    days?: number;
    group_by?: 'day' | 'week' | 'month';
  }): Promise<IncidentTrend[]> => {
    const response = await apiClient.get('/api/dashboard/trends', { params });
    return response.data;
  },
};

// ===== Postmortem API =====

export const postmortemApi = {
  // Get all postmortems
  getAll: async (params?: {
    status?: string;
    page?: number;
    page_size?: number;
  }): Promise<PaginatedResponse<Postmortem>> => {
    const response = await apiClient.get('/api/postmortems', { params });
    return response.data;
  },

  // Get single postmortem by ID
  getById: async (id: string): Promise<Postmortem> => {
    const response = await apiClient.get(`/api/postmortems/${id}`);
    return response.data;
  },

  // Get postmortem by incident ID
  getByIncidentId: async (incidentId: string): Promise<Postmortem> => {
    const response = await apiClient.get(`/api/postmortems/incident/${incidentId}`);
    return response.data;
  },

  // Create new postmortem
  create: async (data: {
    incident_id: string;
    title: string;
    content?: string;
  }): Promise<Postmortem> => {
    const response = await apiClient.post('/api/postmortems', data);
    return response.data;
  },

  // Update postmortem
  update: async (
    id: string,
    data: Partial<{
      title: string;
      content: string;
      status: string;
    }>
  ): Promise<Postmortem> => {
    const response = await apiClient.patch(`/api/postmortems/${id}`, data);
    return response.data;
  },

  // Generate postmortem from analysis
  generate: async (incidentId: string): Promise<Postmortem> => {
    const response = await apiClient.post(`/api/postmortems/generate/${incidentId}`);
    return response.data;
  },

  // Delete postmortem
  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/api/postmortems/${id}`);
  },
};

// ===== Settings API =====

export const settingsApi = {
  // Get all settings
  getAll: async (): Promise<Settings> => {
    const response = await apiClient.get('/api/settings');
    return response.data;
  },

  // Get observability providers
  getObservabilityProviders: async (): Promise<ObservabilityProvider[]> => {
    const response = await apiClient.get('/api/settings/observability-providers');
    return response.data;
  },

  // Create observability provider
  createObservabilityProvider: async (data: {
    name: string;
    type: string;
    config: Record<string, any>;
  }): Promise<ObservabilityProvider> => {
    const response = await apiClient.post('/api/settings/observability-providers', data);
    return response.data;
  },

  // Update observability provider
  updateObservabilityProvider: async (
    id: string,
    data: Partial<{
      name: string;
      config: Record<string, any>;
      enabled: boolean;
    }>
  ): Promise<ObservabilityProvider> => {
    const response = await apiClient.patch(`/api/settings/observability-providers/${id}`, data);
    return response.data;
  },

  // Delete observability provider
  deleteObservabilityProvider: async (id: string): Promise<void> => {
    await apiClient.delete(`/api/settings/observability-providers/${id}`);
  },

  // Get LLM provider
  getLLMProvider: async (): Promise<LLMProvider> => {
    const response = await apiClient.get('/api/settings/llm-provider');
    return response.data;
  },

  // Update LLM provider
  updateLLMProvider: async (data: {
    type: string;
    model: string;
    config: Record<string, any>;
  }): Promise<LLMProvider> => {
    const response = await apiClient.patch('/api/settings/llm-provider', data);
    return response.data;
  },
};

// ===== Health Check API =====

export const healthApi = {
  check: async (): Promise<{ status: string; timestamp: string }> => {
    const response = await apiClient.get('/health');
    return response.data;
  },
};

// Export the axios instance for custom requests
export default apiClient;
