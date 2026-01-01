import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { incidentsApi, postmortemApi } from '../../lib/api';
import type { Incident, AnalysisResult } from '../../lib/types';
import Loading from '../common/Loading';
import Timeline from './Timeline';
import MetricsPanel from './MetricsPanel';
import HypothesesPanel from './HypothesesPanel';

const IncidentDetail = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [incident, setIncident] = useState<Incident | null>(null);
  const [analysis, setAnalysis] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'overview' | 'timeline' | 'metrics' | 'hypotheses'>('overview');

  useEffect(() => {
    if (id) {
      loadIncidentData();
    }
  }, [id]);

  const loadIncidentData = async () => {
    if (!id) return;

    try {
      setLoading(true);
      setError(null);
      const incidentData = await incidentsApi.getById(id);
      setIncident(incidentData);

      // Try to load existing analysis
      try {
        const analysisData = await incidentsApi.getAnalysis(id);
        setAnalysis(analysisData);
      } catch (err) {
        // No analysis exists yet, that's okay
        console.log('No analysis found for incident');
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load incident');
      console.error('Incident detail error:', err);
    } finally {
      setLoading(false);
    }
  };

  const triggerAnalysis = async () => {
    if (!id) return;

    try {
      setAnalyzing(true);
      setError(null);
      const result = await incidentsApi.triggerAnalysis(id);
      setAnalysis(result);

      // Poll for completion
      const pollInterval = setInterval(async () => {
        try {
          const updated = await incidentsApi.getAnalysis(id);
          setAnalysis(updated);

          if (updated.status === 'completed' || updated.status === 'failed') {
            clearInterval(pollInterval);
            setAnalyzing(false);
          }
        } catch (err) {
          clearInterval(pollInterval);
          setAnalyzing(false);
        }
      }, 3000);

      // Stop polling after 5 minutes
      setTimeout(() => {
        clearInterval(pollInterval);
        setAnalyzing(false);
      }, 300000);
    } catch (err: any) {
      setError(err.message || 'Failed to trigger analysis');
      console.error('Analysis error:', err);
      setAnalyzing(false);
    }
  };

  const generatePostmortem = async () => {
    if (!id) return;

    try {
      const postmortem = await postmortemApi.generate(id);
      navigate(`/postmortems/${postmortem.id}`);
    } catch (err: any) {
      setError(err.message || 'Failed to generate postmortem');
      console.error('Postmortem error:', err);
    }
  };

  if (loading) {
    return <Loading text="Loading incident details..." />;
  }

  if (error && !incident) {
    return (
      <div className="text-center py-12">
        <div className="text-red-600 mb-4">Error: {error}</div>
        <button onClick={loadIncidentData} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  if (!incident) {
    return (
      <div className="text-center py-12 text-gray-500">
        Incident not found
      </div>
    );
  }

  const tabs = [
    { id: 'overview', name: 'Overview' },
    { id: 'timeline', name: 'Timeline', disabled: !analysis?.timeline },
    { id: 'metrics', name: 'Metrics', disabled: !analysis?.metrics },
    { id: 'hypotheses', name: 'Root Cause', disabled: !analysis?.hypotheses },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
      >
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center space-x-2 mb-2">
              <button
                onClick={() => navigate('/incidents')}
                className="text-gray-500 hover:text-gray-700"
              >
                <svg
                  className="w-6 h-6"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M15 19l-7-7 7-7"
                  />
                </svg>
              </button>
              <span
                className={`px-3 py-1 rounded-full text-xs font-semibold ${
                  incident.severity === 'critical'
                    ? 'bg-red-100 text-red-700'
                    : incident.severity === 'high'
                    ? 'bg-orange-100 text-orange-700'
                    : incident.severity === 'medium'
                    ? 'bg-yellow-100 text-yellow-700'
                    : 'bg-blue-100 text-blue-700'
                }`}
              >
                {incident.severity.toUpperCase()}
              </span>
              <span
                className={`px-3 py-1 rounded-full text-xs font-semibold ${
                  incident.status === 'open'
                    ? 'bg-red-100 text-red-700'
                    : incident.status === 'investigating'
                    ? 'bg-blue-100 text-blue-700'
                    : incident.status === 'resolved'
                    ? 'bg-green-100 text-green-700'
                    : 'bg-gray-100 text-gray-700'
                }`}
              >
                {incident.status.toUpperCase()}
              </span>
            </div>
            <h1 className="text-3xl font-bold text-gray-900">
              {incident.title}
            </h1>
            <p className="mt-2 text-gray-600">{incident.description}</p>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={triggerAnalysis}
              disabled={analyzing}
              className="btn-primary"
            >
              {analyzing ? 'Analyzing...' : 'Run Analysis'}
            </button>
            {analysis?.status === 'completed' && (
              <button onClick={generatePostmortem} className="btn-secondary">
                Generate Postmortem
              </button>
            )}
          </div>
        </div>
      </motion.div>

      {/* Error Message */}
      {error && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700"
        >
          {error}
        </motion.div>
      )}

      {/* Analysis Status */}
      {analysis && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.1 }}
          className={`card ${
            analysis.status === 'completed'
              ? 'border-green-200 bg-green-50'
              : analysis.status === 'failed'
              ? 'border-red-200 bg-red-50'
              : 'border-blue-200 bg-blue-50'
          }`}
        >
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-semibold text-gray-900">
                Analysis Status: {analysis.status}
              </h3>
              {analysis.summary && (
                <p className="mt-1 text-sm text-gray-600">{analysis.summary}</p>
              )}
            </div>
            {analyzing && (
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
                <span className="text-sm text-gray-600">Processing...</span>
              </div>
            )}
          </div>
        </motion.div>
      )}

      {/* Tabs */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.2 }}
      >
        <div className="border-b border-gray-200">
          <nav className="-mb-px flex space-x-8">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                disabled={tab.disabled}
                className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                  activeTab === tab.id
                    ? 'border-blue-500 text-blue-600'
                    : tab.disabled
                    ? 'border-transparent text-gray-400 cursor-not-allowed'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                {tab.name}
              </button>
            ))}
          </nav>
        </div>
      </motion.div>

      {/* Tab Content */}
      <motion.div
        key={activeTab}
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
      >
        {activeTab === 'overview' && (
          <div className="card space-y-6">
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                Incident Details
              </h3>
              <dl className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <dt className="text-sm font-medium text-gray-500">Detected At</dt>
                  <dd className="mt-1 text-sm text-gray-900">
                    {new Date(incident.detected_at).toLocaleString()}
                  </dd>
                </div>
                {incident.resolved_at && (
                  <div>
                    <dt className="text-sm font-medium text-gray-500">Resolved At</dt>
                    <dd className="mt-1 text-sm text-gray-900">
                      {new Date(incident.resolved_at).toLocaleString()}
                    </dd>
                  </div>
                )}
                <div>
                  <dt className="text-sm font-medium text-gray-500">Affected Services</dt>
                  <dd className="mt-1 text-sm text-gray-900">
                    {incident.affected_services?.join(', ') || 'N/A'}
                  </dd>
                </div>
                {incident.impact_metrics && (
                  <>
                    {incident.impact_metrics.users_affected && (
                      <div>
                        <dt className="text-sm font-medium text-gray-500">Users Affected</dt>
                        <dd className="mt-1 text-sm text-gray-900">
                          {incident.impact_metrics.users_affected.toLocaleString()}
                        </dd>
                      </div>
                    )}
                    {incident.impact_metrics.downtime_minutes && (
                      <div>
                        <dt className="text-sm font-medium text-gray-500">Downtime</dt>
                        <dd className="mt-1 text-sm text-gray-900">
                          {incident.impact_metrics.downtime_minutes} minutes
                        </dd>
                      </div>
                    )}
                  </>
                )}
              </dl>
            </div>
          </div>
        )}

        {activeTab === 'timeline' && analysis?.timeline && (
          <Timeline events={analysis.timeline} />
        )}

        {activeTab === 'metrics' && analysis?.metrics && (
          <MetricsPanel metrics={analysis.metrics} />
        )}

        {activeTab === 'hypotheses' && analysis?.hypotheses && (
          <HypothesesPanel hypotheses={analysis.hypotheses} />
        )}
      </motion.div>
    </div>
  );
};

export default IncidentDetail;
