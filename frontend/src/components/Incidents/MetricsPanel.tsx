import { motion } from 'framer-motion';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceDot,
} from 'recharts';
import type { MetricSeries } from '../../lib/types';

interface MetricsPanelProps {
  metrics: MetricSeries[];
}

const MetricsPanel = ({ metrics }: MetricsPanelProps) => {
  return (
    <div className="space-y-6">
      <h2 className="text-xl font-semibold text-gray-900">
        Metrics Analysis
      </h2>
      {metrics.map((metric, index) => (
        <motion.div
          key={metric.metric_name}
          className="card"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: index * 0.1 }}
        >
          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-900">
              {metric.metric_name}
            </h3>
            {metric.anomalies && metric.anomalies.length > 0 && (
              <div className="mt-2 flex items-center space-x-2">
                <span className="px-2 py-1 bg-red-100 text-red-700 rounded-full text-xs font-medium">
                  {metric.anomalies.length} Anomal{metric.anomalies.length === 1 ? 'y' : 'ies'} Detected
                </span>
              </div>
            )}
          </div>

          <ResponsiveContainer width="100%" height={300}>
            <LineChart
              data={metric.data_points.map((dp) => ({
                timestamp: new Date(dp.timestamp).toLocaleTimeString('en-US', {
                  hour: '2-digit',
                  minute: '2-digit',
                }),
                value: dp.value,
                fullTimestamp: dp.timestamp,
              }))}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis
                dataKey="timestamp"
                stroke="#6b7280"
                style={{ fontSize: '12px' }}
                angle={-45}
                textAnchor="end"
                height={80}
              />
              <YAxis stroke="#6b7280" style={{ fontSize: '12px' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#fff',
                  border: '1px solid #e5e7eb',
                  borderRadius: '8px',
                }}
                labelStyle={{ color: '#374151' }}
              />
              <Line
                type="monotone"
                dataKey="value"
                stroke="#3b82f6"
                strokeWidth={2}
                dot={{ fill: '#3b82f6', r: 3 }}
                activeDot={{ r: 5 }}
              />

              {/* Mark anomalies on the chart */}
              {metric.anomalies?.map((anomaly, i) => {
                const dataPoint = metric.data_points.find(
                  (dp) => dp.timestamp === anomaly.timestamp
                );
                if (!dataPoint) return null;

                return (
                  <ReferenceDot
                    key={i}
                    x={new Date(dataPoint.timestamp).toLocaleTimeString('en-US', {
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                    y={dataPoint.value}
                    r={8}
                    fill="#ef4444"
                    stroke="#fff"
                    strokeWidth={2}
                  />
                );
              })}
            </LineChart>
          </ResponsiveContainer>

          {/* Anomalies List */}
          {metric.anomalies && metric.anomalies.length > 0 && (
            <div className="mt-6 space-y-2">
              <h4 className="font-semibold text-gray-900 text-sm">
                Detected Anomalies
              </h4>
              {metric.anomalies.map((anomaly, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.2, delay: i * 0.05 }}
                  className="p-3 bg-red-50 border border-red-200 rounded-lg"
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <span className="text-xs text-gray-500">
                        {new Date(anomaly.timestamp).toLocaleString()}
                      </span>
                      {anomaly.description && (
                        <p className="mt-1 text-sm text-gray-900">
                          {anomaly.description}
                        </p>
                      )}
                    </div>
                    <span
                      className={`px-2 py-1 rounded text-xs font-medium ${
                        anomaly.severity > 0.7
                          ? 'bg-red-100 text-red-700'
                          : anomaly.severity > 0.4
                          ? 'bg-orange-100 text-orange-700'
                          : 'bg-yellow-100 text-yellow-700'
                      }`}
                    >
                      Severity: {(anomaly.severity * 100).toFixed(0)}%
                    </span>
                  </div>
                </motion.div>
              ))}
            </div>
          )}

          {/* Metric Statistics */}
          <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
            {(() => {
              const values = metric.data_points.map((dp) => dp.value);
              const min = Math.min(...values);
              const max = Math.max(...values);
              const avg = values.reduce((a, b) => a + b, 0) / values.length;
              const latest = values[values.length - 1];

              return (
                <>
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-xs text-gray-500">Min</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {min.toFixed(2)}
                    </p>
                  </div>
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-xs text-gray-500">Max</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {max.toFixed(2)}
                    </p>
                  </div>
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-xs text-gray-500">Avg</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {avg.toFixed(2)}
                    </p>
                  </div>
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-xs text-gray-500">Latest</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {latest.toFixed(2)}
                    </p>
                  </div>
                </>
              );
            })()}
          </div>
        </motion.div>
      ))}
    </div>
  );
};

export default MetricsPanel;
