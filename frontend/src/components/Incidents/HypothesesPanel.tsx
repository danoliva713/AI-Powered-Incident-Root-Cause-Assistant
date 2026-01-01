import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import type { RootCauseHypothesis } from '../../lib/types';

interface HypothesesPanelProps {
  hypotheses: RootCauseHypothesis[];
}

const HypothesesPanel = ({ hypotheses }: HypothesesPanelProps) => {
  const [expandedId, setExpandedId] = useState<string | null>(
    hypotheses[0]?.hypothesis_id || null
  );

  // Sort hypotheses by confidence score
  const sortedHypotheses = [...hypotheses].sort(
    (a, b) => b.confidence_score - a.confidence_score
  );

  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return 'bg-green-500';
    if (score >= 0.6) return 'bg-blue-500';
    if (score >= 0.4) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  const getConfidenceLabel = (score: number) => {
    if (score >= 0.8) return 'High Confidence';
    if (score >= 0.6) return 'Medium Confidence';
    if (score >= 0.4) return 'Low Confidence';
    return 'Very Low Confidence';
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold text-gray-900">
          Root Cause Hypotheses
        </h2>
        <span className="text-sm text-gray-500">
          {sortedHypotheses.length} hypothesis{sortedHypotheses.length !== 1 ? 'es' : ''} found
        </span>
      </div>

      <div className="space-y-4">
        {sortedHypotheses.map((hypothesis, index) => (
          <motion.div
            key={hypothesis.hypothesis_id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: index * 0.1 }}
            className="card border-l-4"
            style={{
              borderLeftColor:
                hypothesis.confidence_score >= 0.8
                  ? '#10b981'
                  : hypothesis.confidence_score >= 0.6
                  ? '#3b82f6'
                  : hypothesis.confidence_score >= 0.4
                  ? '#eab308'
                  : '#ef4444',
            }}
          >
            <button
              onClick={() =>
                setExpandedId(
                  expandedId === hypothesis.hypothesis_id
                    ? null
                    : hypothesis.hypothesis_id
                )
              }
              className="w-full text-left"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-2">
                    <span className="text-lg font-semibold text-gray-900">
                      #{index + 1}
                    </span>
                    <span
                      className={`px-3 py-1 rounded-full text-xs font-medium text-white ${getConfidenceColor(
                        hypothesis.confidence_score
                      )}`}
                    >
                      {getConfidenceLabel(hypothesis.confidence_score)}
                    </span>
                    <span className="text-sm text-gray-600">
                      {(hypothesis.confidence_score * 100).toFixed(0)}% confident
                    </span>
                  </div>
                  <p className="text-gray-900 font-medium">
                    {hypothesis.description}
                  </p>
                </div>
                <motion.div
                  animate={{
                    rotate: expandedId === hypothesis.hypothesis_id ? 180 : 0,
                  }}
                  transition={{ duration: 0.2 }}
                >
                  <svg
                    className="w-5 h-5 text-gray-400"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M19 9l-7 7-7-7"
                    />
                  </svg>
                </motion.div>
              </div>
            </button>

            <AnimatePresence>
              {expandedId === hypothesis.hypothesis_id && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 'auto', opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  transition={{ duration: 0.3 }}
                  className="overflow-hidden"
                >
                  <div className="mt-6 pt-6 border-t border-gray-200 space-y-6">
                    {/* Reasoning */}
                    <div>
                      <h4 className="font-semibold text-gray-900 mb-2 flex items-center">
                        <svg
                          className="w-5 h-5 mr-2 text-blue-600"
                          fill="none"
                          stroke="currentColor"
                          viewBox="0 0 24 24"
                        >
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
                          />
                        </svg>
                        Reasoning
                      </h4>
                      <p className="text-gray-700 bg-blue-50 p-4 rounded-lg">
                        {hypothesis.reasoning}
                      </p>
                    </div>

                    {/* Evidence */}
                    {hypothesis.evidence && hypothesis.evidence.length > 0 && (
                      <div>
                        <h4 className="font-semibold text-gray-900 mb-2 flex items-center">
                          <svg
                            className="w-5 h-5 mr-2 text-green-600"
                            fill="none"
                            stroke="currentColor"
                            viewBox="0 0 24 24"
                          >
                            <path
                              strokeLinecap="round"
                              strokeLinejoin="round"
                              strokeWidth={2}
                              d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                            />
                          </svg>
                          Supporting Evidence
                        </h4>
                        <ul className="space-y-2">
                          {hypothesis.evidence.map((item, i) => (
                            <motion.li
                              key={i}
                              initial={{ opacity: 0, x: -10 }}
                              animate={{ opacity: 1, x: 0 }}
                              transition={{ duration: 0.2, delay: i * 0.05 }}
                              className="flex items-start p-3 bg-green-50 rounded-lg"
                            >
                              <span className="flex-shrink-0 w-6 h-6 flex items-center justify-center bg-green-200 text-green-700 rounded-full text-xs font-bold mr-3 mt-0.5">
                                {i + 1}
                              </span>
                              <span className="text-gray-700">{item}</span>
                            </motion.li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {/* Related Metrics */}
                    {hypothesis.related_metrics &&
                      hypothesis.related_metrics.length > 0 && (
                        <div>
                          <h4 className="font-semibold text-gray-900 mb-2 flex items-center">
                            <svg
                              className="w-5 h-5 mr-2 text-purple-600"
                              fill="none"
                              stroke="currentColor"
                              viewBox="0 0 24 24"
                            >
                              <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth={2}
                                d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"
                              />
                            </svg>
                            Related Metrics
                          </h4>
                          <div className="flex flex-wrap gap-2">
                            {hypothesis.related_metrics.map((metric, i) => (
                              <span
                                key={i}
                                className="px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-sm"
                              >
                                {metric}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}

                    {/* Suggested Actions */}
                    {hypothesis.suggested_actions &&
                      hypothesis.suggested_actions.length > 0 && (
                        <div>
                          <h4 className="font-semibold text-gray-900 mb-2 flex items-center">
                            <svg
                              className="w-5 h-5 mr-2 text-orange-600"
                              fill="none"
                              stroke="currentColor"
                              viewBox="0 0 24 24"
                            >
                              <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth={2}
                                d="M13 10V3L4 14h7v7l9-11h-7z"
                              />
                            </svg>
                            Suggested Actions
                          </h4>
                          <ul className="space-y-2">
                            {hypothesis.suggested_actions.map((action, i) => (
                              <motion.li
                                key={i}
                                initial={{ opacity: 0, x: -10 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ duration: 0.2, delay: i * 0.05 }}
                                className="flex items-start p-3 bg-orange-50 rounded-lg"
                              >
                                <svg
                                  className="w-5 h-5 text-orange-600 mr-3 mt-0.5 flex-shrink-0"
                                  fill="none"
                                  stroke="currentColor"
                                  viewBox="0 0 24 24"
                                >
                                  <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    strokeWidth={2}
                                    d="M9 5l7 7-7 7"
                                  />
                                </svg>
                                <span className="text-gray-700">{action}</span>
                              </motion.li>
                            ))}
                          </ul>
                        </div>
                      )}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        ))}
      </div>
    </div>
  );
};

export default HypothesesPanel;
