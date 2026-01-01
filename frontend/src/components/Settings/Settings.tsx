import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { settingsApi } from '../../lib/api';
import type { ObservabilityProvider } from '../../lib/types';
import Loading from '../common/Loading';

const Settings = () => {
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const [observabilityProviders, setObservabilityProviders] = useState<
    ObservabilityProvider[]
  >([]);

  const [showAddProvider, setShowAddProvider] = useState(false);
  const [newProvider, setNewProvider] = useState({
    name: '',
    type: 'prometheus' as 'prometheus' | 'datadog' | 'grafana',
    config: {
      url: '',
      api_key: '',
    },
  });

  const [llmConfig, setLLMConfig] = useState({
    type: 'openai' as 'openai' | 'anthropic' | 'bedrock',
    model: '',
    config: {
      api_key: '',
      temperature: 0.7,
    },
  });

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      setLoading(true);
      setError(null);
      const [providers, llm] = await Promise.all([
        settingsApi.getObservabilityProviders(),
        settingsApi.getLLMProvider(),
      ]);
      setObservabilityProviders(providers);

      if (llm) {
        setLLMConfig({
          type: llm.type as any,
          model: llm.model,
          config: {
            api_key: llm.config.api_key || '',
            temperature: llm.config.temperature || 0.7,
            ...llm.config,
          },
        });
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load settings');
      console.error('Settings error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddProvider = async () => {
    try {
      setSaving(true);
      setError(null);
      setSuccessMessage(null);

      await settingsApi.createObservabilityProvider(newProvider);
      setSuccessMessage('Provider added successfully!');
      setShowAddProvider(false);
      setNewProvider({
        name: '',
        type: 'prometheus',
        config: { url: '', api_key: '' },
      });

      // Reload providers
      const providers = await settingsApi.getObservabilityProviders();
      setObservabilityProviders(providers);
    } catch (err: any) {
      setError(err.message || 'Failed to add provider');
      console.error('Add provider error:', err);
    } finally {
      setSaving(false);
    }
  };

  const handleToggleProvider = async (id: string, enabled: boolean) => {
    try {
      await settingsApi.updateObservabilityProvider(id, { enabled });
      const providers = await settingsApi.getObservabilityProviders();
      setObservabilityProviders(providers);
      setSuccessMessage('Provider updated successfully!');
    } catch (err: any) {
      setError(err.message || 'Failed to update provider');
      console.error('Toggle provider error:', err);
    }
  };

  const handleDeleteProvider = async (id: string) => {
    if (!confirm('Are you sure you want to delete this provider?')) return;

    try {
      await settingsApi.deleteObservabilityProvider(id);
      const providers = await settingsApi.getObservabilityProviders();
      setObservabilityProviders(providers);
      setSuccessMessage('Provider deleted successfully!');
    } catch (err: any) {
      setError(err.message || 'Failed to delete provider');
      console.error('Delete provider error:', err);
    }
  };

  const handleUpdateLLMProvider = async () => {
    try {
      setSaving(true);
      setError(null);
      setSuccessMessage(null);

      await settingsApi.updateLLMProvider(llmConfig);
      setSuccessMessage('LLM provider updated successfully!');
    } catch (err: any) {
      setError(err.message || 'Failed to update LLM provider');
      console.error('Update LLM error:', err);
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <Loading text="Loading settings..." />;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
      >
        <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
        <p className="mt-2 text-gray-600">
          Configure your observability providers and AI settings
        </p>
      </motion.div>

      {/* Messages */}
      {error && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700"
        >
          {error}
        </motion.div>
      )}

      {successMessage && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-green-50 border border-green-200 rounded-lg p-4 text-green-700"
        >
          {successMessage}
        </motion.div>
      )}

      {/* Observability Providers */}
      <motion.div
        className="card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.1 }}
      >
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-semibold text-gray-900">
            Observability Providers
          </h2>
          <button
            onClick={() => setShowAddProvider(!showAddProvider)}
            className="btn-primary"
          >
            <svg
              className="w-5 h-5 mr-2 inline-block"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 4v16m8-8H4"
              />
            </svg>
            Add Provider
          </button>
        </div>

        {/* Add Provider Form */}
        {showAddProvider && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="mb-6 p-4 bg-gray-50 rounded-lg"
          >
            <h3 className="font-semibold text-gray-900 mb-4">
              Add New Provider
            </h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Provider Name
                </label>
                <input
                  type="text"
                  value={newProvider.name}
                  onChange={(e) =>
                    setNewProvider({ ...newProvider, name: e.target.value })
                  }
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="My Prometheus Server"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Provider Type
                </label>
                <select
                  value={newProvider.type}
                  onChange={(e) =>
                    setNewProvider({
                      ...newProvider,
                      type: e.target.value as any,
                    })
                  }
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                >
                  <option value="prometheus">Prometheus</option>
                  <option value="datadog">Datadog</option>
                  <option value="grafana">Grafana</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  URL
                </label>
                <input
                  type="url"
                  value={newProvider.config.url}
                  onChange={(e) =>
                    setNewProvider({
                      ...newProvider,
                      config: { ...newProvider.config, url: e.target.value },
                    })
                  }
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="https://prometheus.example.com"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  API Key (Optional)
                </label>
                <input
                  type="password"
                  value={newProvider.config.api_key}
                  onChange={(e) =>
                    setNewProvider({
                      ...newProvider,
                      config: {
                        ...newProvider.config,
                        api_key: e.target.value,
                      },
                    })
                  }
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="••••••••"
                />
              </div>
              <div className="flex space-x-2">
                <button
                  onClick={handleAddProvider}
                  disabled={saving || !newProvider.name || !newProvider.config.url}
                  className="btn-primary"
                >
                  {saving ? 'Adding...' : 'Add Provider'}
                </button>
                <button
                  onClick={() => setShowAddProvider(false)}
                  className="btn-secondary"
                >
                  Cancel
                </button>
              </div>
            </div>
          </motion.div>
        )}

        {/* Providers List */}
        {observabilityProviders.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            No observability providers configured
          </div>
        ) : (
          <div className="space-y-3">
            {observabilityProviders.map((provider, index) => (
              <motion.div
                key={provider.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.2, delay: index * 0.05 }}
                className="p-4 border border-gray-200 rounded-lg"
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3">
                      <h3 className="font-semibold text-gray-900">
                        {provider.name}
                      </h3>
                      <span className="px-2 py-1 bg-blue-100 text-blue-700 rounded text-xs font-medium">
                        {provider.type}
                      </span>
                      <span
                        className={`px-2 py-1 rounded text-xs font-medium ${
                          provider.enabled
                            ? 'bg-green-100 text-green-700'
                            : 'bg-gray-100 text-gray-700'
                        }`}
                      >
                        {provider.enabled ? 'Enabled' : 'Disabled'}
                      </span>
                    </div>
                    <p className="mt-1 text-sm text-gray-600">
                      {provider.config.url || 'No URL configured'}
                    </p>
                  </div>
                  <div className="flex items-center space-x-2">
                    <button
                      onClick={() =>
                        handleToggleProvider(provider.id, !provider.enabled)
                      }
                      className={`px-3 py-1 rounded-lg text-sm font-medium ${
                        provider.enabled
                          ? 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                          : 'bg-green-200 text-green-700 hover:bg-green-300'
                      }`}
                    >
                      {provider.enabled ? 'Disable' : 'Enable'}
                    </button>
                    <button
                      onClick={() => handleDeleteProvider(provider.id)}
                      className="px-3 py-1 bg-red-100 text-red-700 rounded-lg text-sm font-medium hover:bg-red-200"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </motion.div>

      {/* LLM Provider Settings */}
      <motion.div
        className="card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.2 }}
      >
        <h2 className="text-xl font-semibold text-gray-900 mb-6">
          AI Provider Configuration
        </h2>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Provider Type
            </label>
            <select
              value={llmConfig.type}
              onChange={(e) =>
                setLLMConfig({ ...llmConfig, type: e.target.value as any })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic</option>
              <option value="bedrock">AWS Bedrock</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Model
            </label>
            <input
              type="text"
              value={llmConfig.model}
              onChange={(e) =>
                setLLMConfig({ ...llmConfig, model: e.target.value })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              placeholder={
                llmConfig.type === 'openai'
                  ? 'gpt-4'
                  : llmConfig.type === 'anthropic'
                  ? 'claude-3-sonnet-20240229'
                  : 'anthropic.claude-v2'
              }
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              API Key
            </label>
            <input
              type="password"
              value={llmConfig.config.api_key || ''}
              onChange={(e) =>
                setLLMConfig({
                  ...llmConfig,
                  config: { ...llmConfig.config, api_key: e.target.value },
                })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              placeholder="••••••••••••••••••••••••••••••••"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Temperature: {llmConfig.config.temperature || 0.7}
            </label>
            <input
              type="range"
              min="0"
              max="1"
              step="0.1"
              value={llmConfig.config.temperature || 0.7}
              onChange={(e) =>
                setLLMConfig({
                  ...llmConfig,
                  config: {
                    ...llmConfig.config,
                    temperature: parseFloat(e.target.value),
                  },
                })
              }
              className="w-full"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>More Focused</span>
              <span>More Creative</span>
            </div>
          </div>
          <button
            onClick={handleUpdateLLMProvider}
            disabled={saving}
            className="btn-primary w-full"
          >
            {saving ? 'Saving...' : 'Save LLM Configuration'}
          </button>
        </div>
      </motion.div>

      {/* Analysis Settings */}
      <motion.div
        className="card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.3 }}
      >
        <h2 className="text-xl font-semibold text-gray-900 mb-6">
          Analysis Settings
        </h2>
        <div className="space-y-4">
          <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div>
              <h3 className="font-medium text-gray-900">Auto-analyze incidents</h3>
              <p className="text-sm text-gray-600">
                Automatically trigger analysis when new incidents are created
              </p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" className="sr-only peer" />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
            </label>
          </div>
        </div>
      </motion.div>
    </div>
  );
};

export default Settings;
