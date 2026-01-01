import { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { postmortemApi } from '../../lib/api';
import type { Postmortem } from '../../lib/types';
import Loading from '../common/Loading';

const PostmortemEditor = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [postmortem, setPostmortem] = useState<Postmortem | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [editMode, setEditMode] = useState(false);
  const [formData, setFormData] = useState({
    title: '',
    content: '',
    status: 'draft' as 'draft' | 'review' | 'published',
  });

  useEffect(() => {
    if (id) {
      loadPostmortem();
    }
  }, [id]);

  const loadPostmortem = async () => {
    if (!id) return;

    try {
      setLoading(true);
      setError(null);
      const data = await postmortemApi.getById(id);
      setPostmortem(data);
      setFormData({
        title: data.title,
        content: data.content,
        status: data.status,
      });
    } catch (err: any) {
      setError(err.message || 'Failed to load postmortem');
      console.error('Postmortem error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    if (!id) return;

    try {
      setSaving(true);
      setError(null);
      const updated = await postmortemApi.update(id, formData);
      setPostmortem(updated);
      setEditMode(false);
    } catch (err: any) {
      setError(err.message || 'Failed to save postmortem');
      console.error('Save error:', err);
    } finally {
      setSaving(false);
    }
  };

  const handleCancel = () => {
    if (postmortem) {
      setFormData({
        title: postmortem.title,
        content: postmortem.content,
        status: postmortem.status,
      });
    }
    setEditMode(false);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'draft':
        return 'bg-gray-100 text-gray-700';
      case 'review':
        return 'bg-blue-100 text-blue-700';
      case 'published':
        return 'bg-green-100 text-green-700';
      default:
        return 'bg-gray-100 text-gray-700';
    }
  };

  if (loading) {
    return <Loading text="Loading postmortem..." />;
  }

  if (error && !postmortem) {
    return (
      <div className="text-center py-12">
        <div className="text-red-600 mb-4">Error: {error}</div>
        <button onClick={loadPostmortem} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  if (!postmortem) {
    return (
      <div className="text-center py-12 text-gray-500">
        Postmortem not found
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
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center space-x-2 mb-2">
              <button
                onClick={() => navigate(`/incidents/${postmortem.incident_id}`)}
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
                className={`px-3 py-1 rounded-full text-xs font-semibold ${getStatusColor(
                  formData.status
                )}`}
              >
                {formData.status.toUpperCase()}
              </span>
              <Link
                to={`/incidents/${postmortem.incident_id}`}
                className="text-sm text-blue-600 hover:text-blue-700"
              >
                View Incident
              </Link>
            </div>
            {!editMode ? (
              <h1 className="text-3xl font-bold text-gray-900">
                {postmortem.title}
              </h1>
            ) : (
              <input
                type="text"
                value={formData.title}
                onChange={(e) =>
                  setFormData({ ...formData, title: e.target.value })
                }
                className="text-3xl font-bold text-gray-900 w-full border-b-2 border-gray-300 focus:border-blue-500 outline-none"
                placeholder="Postmortem Title"
              />
            )}
            <p className="mt-2 text-sm text-gray-600">
              Created {new Date(postmortem.created_at).toLocaleString()}
              {postmortem.author && ` by ${postmortem.author}`}
            </p>
          </div>
          <div className="flex space-x-2">
            {!editMode ? (
              <>
                <button
                  onClick={() => setEditMode(true)}
                  className="btn-primary"
                >
                  Edit
                </button>
                <button className="btn-secondary">Export PDF</button>
              </>
            ) : (
              <>
                <button
                  onClick={handleSave}
                  disabled={saving}
                  className="btn-primary"
                >
                  {saving ? 'Saving...' : 'Save'}
                </button>
                <button onClick={handleCancel} className="btn-secondary">
                  Cancel
                </button>
              </>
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

      {/* Status Selector (Edit Mode) */}
      {editMode && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="card"
        >
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Status
          </label>
          <div className="flex space-x-4">
            {(['draft', 'review', 'published'] as const).map((status) => (
              <label key={status} className="flex items-center">
                <input
                  type="radio"
                  value={status}
                  checked={formData.status === status}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      status: e.target.value as any,
                    })
                  }
                  className="mr-2"
                />
                <span className="capitalize">{status}</span>
              </label>
            ))}
          </div>
        </motion.div>
      )}

      {/* Content Editor/Viewer */}
      <motion.div
        className="card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.1 }}
      >
        {!editMode ? (
          <div className="prose max-w-none">
            <div
              className="markdown-content"
              dangerouslySetInnerHTML={{
                __html: formatMarkdown(postmortem.content),
              }}
            />
          </div>
        ) : (
          <div>
            <div className="flex items-center justify-between mb-4">
              <label className="block text-sm font-medium text-gray-700">
                Content (Markdown)
              </label>
              <a
                href="https://www.markdownguide.org/basic-syntax/"
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs text-blue-600 hover:text-blue-700"
              >
                Markdown Guide
              </a>
            </div>
            <textarea
              value={formData.content}
              onChange={(e) =>
                setFormData({ ...formData, content: e.target.value })
              }
              className="w-full h-[600px] p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-mono text-sm"
              placeholder="Write your postmortem content in Markdown..."
            />
            <div className="mt-4 p-4 bg-gray-50 rounded-lg">
              <h3 className="text-sm font-semibold text-gray-900 mb-2">
                Preview
              </h3>
              <div
                className="prose max-w-none"
                dangerouslySetInnerHTML={{
                  __html: formatMarkdown(formData.content),
                }}
              />
            </div>
          </div>
        )}
      </motion.div>

      {/* Metadata */}
      <motion.div
        className="card bg-gray-50"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.2 }}
      >
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          Metadata
        </h3>
        <dl className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <dt className="text-sm font-medium text-gray-500">Postmortem ID</dt>
            <dd className="mt-1 text-sm text-gray-900">{postmortem.id}</dd>
          </div>
          <div>
            <dt className="text-sm font-medium text-gray-500">Incident ID</dt>
            <dd className="mt-1 text-sm text-gray-900">
              {postmortem.incident_id}
            </dd>
          </div>
          <div>
            <dt className="text-sm font-medium text-gray-500">Last Updated</dt>
            <dd className="mt-1 text-sm text-gray-900">
              {new Date(postmortem.updated_at).toLocaleString()}
            </dd>
          </div>
          {postmortem.author && (
            <div>
              <dt className="text-sm font-medium text-gray-500">Author</dt>
              <dd className="mt-1 text-sm text-gray-900">
                {postmortem.author}
              </dd>
            </div>
          )}
        </dl>
      </motion.div>
    </div>
  );
};

// Simple markdown to HTML converter (basic implementation)
const formatMarkdown = (markdown: string): string => {
  if (!markdown) return '';

  let html = markdown;

  // Headers
  html = html.replace(/^### (.*$)/gim, '<h3 class="text-lg font-semibold mt-6 mb-3">$1</h3>');
  html = html.replace(/^## (.*$)/gim, '<h2 class="text-xl font-semibold mt-8 mb-4">$1</h2>');
  html = html.replace(/^# (.*$)/gim, '<h1 class="text-2xl font-bold mt-10 mb-5">$1</h1>');

  // Bold
  html = html.replace(/\*\*(.*?)\*\*/g, '<strong class="font-semibold">$1</strong>');

  // Italic
  html = html.replace(/\*(.*?)\*/g, '<em class="italic">$1</em>');

  // Code blocks
  html = html.replace(/```([\s\S]*?)```/g, '<pre class="bg-gray-100 p-4 rounded-lg overflow-x-auto my-4"><code>$1</code></pre>');

  // Inline code
  html = html.replace(/`(.*?)`/g, '<code class="bg-gray-100 px-2 py-1 rounded text-sm">$1</code>');

  // Links
  html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" class="text-blue-600 hover:text-blue-700 underline">$1</a>');

  // Lists
  html = html.replace(/^\* (.*$)/gim, '<li class="ml-4">$1</li>');
  html = html.replace(/(<li.*<\/li>)/s, '<ul class="list-disc list-inside my-4">$1</ul>');

  // Paragraphs
  html = html.replace(/\n\n/g, '</p><p class="my-4">');
  html = '<p class="my-4">' + html + '</p>';

  return html;
};

export default PostmortemEditor;
