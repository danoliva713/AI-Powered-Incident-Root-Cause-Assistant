import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { dashboardApi } from '../../lib/api';
import type { DashboardStats, IncidentTrend } from '../../lib/types';
import Loading from '../common/Loading';
import IncidentStats from './IncidentStats';
import IncidentChart from './IncidentChart';

const Dashboard = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [trends, setTrends] = useState<IncidentTrend[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [statsData, trendsData] = await Promise.all([
        dashboardApi.getStats(),
        dashboardApi.getTrends({ days: 30 }),
      ]);
      setStats(statsData);
      setTrends(trendsData);
    } catch (err: any) {
      setError(err.message || 'Failed to load dashboard data');
      console.error('Dashboard error:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <Loading text="Loading dashboard..." />;
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <div className="text-red-600 mb-4">Error: {error}</div>
        <button onClick={loadDashboardData} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="text-center py-12 text-gray-500">
        No dashboard data available
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
      >
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-2 text-gray-600">
          Overview of your incident management and analysis
        </p>
      </motion.div>

      {/* Stats Cards */}
      <IncidentStats stats={stats} />

      {/* Charts */}
      <IncidentChart trends={trends} />

      {/* Recent Incidents */}
      <motion.div
        className="card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.3 }}
      >
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-semibold text-gray-900">
            Recent Incidents
          </h2>
          <Link
            to="/incidents"
            className="text-blue-600 hover:text-blue-700 text-sm font-medium"
          >
            View All
          </Link>
        </div>
        {stats.recent_incidents && stats.recent_incidents.length > 0 ? (
          <div className="space-y-3">
            {stats.recent_incidents.slice(0, 5).map((incident, index) => (
              <motion.div
                key={incident.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3, delay: 0.4 + index * 0.1 }}
              >
                <Link
                  to={`/incidents/${incident.id}`}
                  className="block p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:shadow-md transition-all"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-2">
                        <span
                          className={`px-2 py-1 rounded-full text-xs font-medium ${
                            incident.severity === 'critical'
                              ? 'bg-red-100 text-red-700'
                              : incident.severity === 'high'
                              ? 'bg-orange-100 text-orange-700'
                              : incident.severity === 'medium'
                              ? 'bg-yellow-100 text-yellow-700'
                              : 'bg-blue-100 text-blue-700'
                          }`}
                        >
                          {incident.severity}
                        </span>
                        <span
                          className={`px-2 py-1 rounded-full text-xs font-medium ${
                            incident.status === 'open'
                              ? 'bg-red-100 text-red-700'
                              : incident.status === 'investigating'
                              ? 'bg-blue-100 text-blue-700'
                              : incident.status === 'resolved'
                              ? 'bg-green-100 text-green-700'
                              : 'bg-gray-100 text-gray-700'
                          }`}
                        >
                          {incident.status}
                        </span>
                      </div>
                      <h3 className="mt-2 font-medium text-gray-900">
                        {incident.title}
                      </h3>
                      <p className="mt-1 text-sm text-gray-600 line-clamp-2">
                        {incident.description}
                      </p>
                      <div className="mt-2 flex items-center space-x-4 text-xs text-gray-500">
                        <span>
                          {new Date(incident.detected_at).toLocaleString()}
                        </span>
                        {incident.affected_services &&
                          incident.affected_services.length > 0 && (
                            <span>
                              {incident.affected_services.length} service(s)
                            </span>
                          )}
                      </div>
                    </div>
                  </div>
                </Link>
              </motion.div>
            ))}
          </div>
        ) : (
          <div className="text-center py-8 text-gray-500">
            No recent incidents
          </div>
        )}
      </motion.div>
    </div>
  );
};

export default Dashboard;
