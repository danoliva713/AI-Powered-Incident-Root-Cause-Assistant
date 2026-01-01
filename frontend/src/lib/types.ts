// Type definitions for RCA Copilot API responses

export interface Incident {
  id: string;
  title: string;
  description: string;
  severity: 'critical' | 'high' | 'medium' | 'low';
  status: 'open' | 'investigating' | 'resolved' | 'closed';
  detected_at: string;
  resolved_at?: string;
  created_at: string;
  updated_at: string;
  affected_services: string[];
  impact_metrics?: {
    users_affected?: number;
    revenue_impact?: number;
    downtime_minutes?: number;
  };
}

export interface TimelineEvent {
  timestamp: string;
  event_type: 'detection' | 'investigation' | 'mitigation' | 'resolution' | 'alert' | 'metric_change';
  description: string;
  metadata?: Record<string, any>;
  source?: string;
}

export interface MetricData {
  timestamp: string;
  value: number;
  metric_name: string;
  labels?: Record<string, string>;
}

export interface MetricSeries {
  metric_name: string;
  data_points: MetricData[];
  anomalies?: {
    timestamp: string;
    severity: number;
    description?: string;
  }[];
}

export interface RootCauseHypothesis {
  hypothesis_id: string;
  description: string;
  confidence_score: number;
  evidence: string[];
  reasoning: string;
  related_metrics?: string[];
  related_logs?: string[];
  suggested_actions?: string[];
}

export interface AnalysisResult {
  incident_id: string;
  status: 'pending' | 'in_progress' | 'completed' | 'failed';
  timeline?: TimelineEvent[];
  metrics?: MetricSeries[];
  hypotheses?: RootCauseHypothesis[];
  summary?: string;
  created_at: string;
  completed_at?: string;
  error?: string;
}

export interface Postmortem {
  id: string;
  incident_id: string;
  title: string;
  content: string;
  status: 'draft' | 'review' | 'published';
  created_at: string;
  updated_at: string;
  author?: string;
  sections?: {
    summary?: string;
    impact?: string;
    root_cause?: string;
    timeline?: string;
    resolution?: string;
    action_items?: string;
  };
}

export interface DashboardStats {
  total_incidents: number;
  open_incidents: number;
  resolved_incidents: number;
  avg_resolution_time_minutes: number;
  incidents_by_severity: {
    critical: number;
    high: number;
    medium: number;
    low: number;
  };
  recent_incidents: Incident[];
}

export interface IncidentTrend {
  date: string;
  count: number;
  severity_breakdown: {
    critical: number;
    high: number;
    medium: number;
    low: number;
  };
}

export interface ObservabilityProvider {
  id: string;
  name: string;
  type: 'prometheus' | 'datadog' | 'grafana' | 'custom';
  config: Record<string, any>;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface LLMProvider {
  id: string;
  name: string;
  type: 'openai' | 'anthropic' | 'bedrock' | 'custom';
  model: string;
  config: Record<string, any>;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface Settings {
  observability_providers: ObservabilityProvider[];
  llm_provider: LLMProvider;
  analysis_settings: {
    auto_analyze: boolean;
    confidence_threshold: number;
    max_hypotheses: number;
    lookback_hours: number;
  };
}

export interface ApiError {
  detail: string;
  status_code?: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export type SeverityColor = 'red' | 'orange' | 'yellow' | 'blue';
export type StatusColor = 'gray' | 'blue' | 'green' | 'red';

export const SEVERITY_COLORS: Record<string, SeverityColor> = {
  critical: 'red',
  high: 'orange',
  medium: 'yellow',
  low: 'blue',
};

export const STATUS_COLORS: Record<string, StatusColor> = {
  open: 'red',
  investigating: 'blue',
  resolved: 'green',
  closed: 'gray',
};
