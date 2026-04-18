import React, { useState } from 'react';
import './DiscordDatabaseForm.css';

// Configuration - UPDATE THIS WITH YOUR WEBHOOK URL
const WEBHOOK_URL = 'YOUR_WEBHOOK_URL_HERE';

const templates = {
  server: {
    location: 'Server A',
    data: 'CPU: 45%, Memory: 62%, Disk: 78%',
    source: 'monitoring',
    priority: 'normal',
    category: 'performance',
    tags: 'server, metrics, health'
  },
  alert: {
    location: 'System',
    data: 'High CPU usage detected: 95%',
    source: 'alerting',
    priority: 'critical',
    category: 'alert',
    tags: 'alert, critical, cpu'
  },
  performance: {
    location: 'API Gateway',
    data: 'Response time: 125ms, Throughput: 1000 req/s',
    source: 'monitoring',
    priority: 'normal',
    category: 'performance',
    tags: 'api, performance, metrics'
  }
};

const DiscordDatabaseForm = () => {
  const [formData, setFormData] = useState({
    location: '',
    data: '',
    source: '',
    priority: '',
    category: '',
    tags: ''
  });

  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);
  const [stats, setStats] = useState({ total: 0, today: 0 });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const applyTemplate = (templateName) => {
    setFormData(templates[templateName]);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (WEBHOOK_URL === 'YOUR_WEBHOOK_URL_HERE') {
      setMessage({ type: 'error', text: '⚠️ Please configure WEBHOOK_URL in the component' });
      return;
    }

    setLoading(true);
    setMessage(null);

    const tags = formData.tags
      ? formData.tags.split(',').map(t => t.trim()).filter(t => t)
      : undefined;

    const metadata = {
      source: formData.source || undefined,
      priority: formData.priority || undefined,
      category: formData.category || undefined,
      tags
    };

    Object.keys(metadata).forEach(key => {
      if (metadata[key] === undefined) delete metadata[key];
    });

    const payload = {
      location: formData.location,
      data: formData.data,
      metadata: Object.keys(metadata).length > 0 ? metadata : undefined
    };

    try {
      const response = await fetch(WEBHOOK_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const result = await response.json();

      if (response.ok && result.success) {
        setMessage({ type: 'success', text: `✅ Success! Total entries: ${result.entryCount}` });
        setStats(prev => ({ total: result.entryCount, today: prev.today + 1 }));
        setFormData({
          location: '',
          data: '',
          source: '',
          priority: '',
          category: '',
          tags: ''
        });

        setTimeout(() => setMessage(null), 5000);
      } else {
        setMessage({ type: 'error', text: `❌ Failed: ${result.message || 'Unknown error'}` });
      }
    } catch (error) {
      setMessage({ type: 'error', text: `❌ Error: ${error.message}` });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="discord-db-container">
      <div className="discord-db-header">
        <h1>📊 Discord Database</h1>
        <p>Submit entries to your Discord database</p>
      </div>

      <div className="discord-db-main">
        <div className="discord-db-form">
          <h2>Submit New Entry</h2>

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="location">
                Location <span className="required">*</span>
              </label>
              <input
                type="text"
                id="location"
                name="location"
                value={formData.location}
                onChange={handleChange}
                placeholder="e.g., Server A, Sensor 1"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="data">
                Data <span className="required">*</span>
              </label>
              <textarea
                id="data"
                name="data"
                value={formData.data}
                onChange={handleChange}
                placeholder="e.g., Temperature: 72°F"
                required
              />
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="source">Source</label>
                <input
                  type="text"
                  id="source"
                  name="source"
                  value={formData.source}
                  onChange={handleChange}
                  placeholder="e.g., sensor-1"
                />
              </div>

              <div className="form-group">
                <label htmlFor="priority">Priority</label>
                <select
                  id="priority"
                  name="priority"
                  value={formData.priority}
                  onChange={handleChange}
                >
                  <option value="">None</option>
                  <option value="low">Low</option>
                  <option value="normal">Normal</option>
                  <option value="high">High</option>
                  <option value="critical">Critical</option>
                </select>
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="category">Category</label>
              <input
                type="text"
                id="category"
                name="category"
                value={formData.category}
                onChange={handleChange}
                placeholder="e.g., performance"
              />
            </div>

            <div className="form-group">
              <label htmlFor="tags">Tags (comma-separated)</label>
              <input
                type="text"
                id="tags"
                name="tags"
                value={formData.tags}
                onChange={handleChange}
                placeholder="e.g., temperature, monitoring"
              />
            </div>

            <button type="submit" disabled={loading} className="submit-btn">
              {loading ? '⏳ Submitting...' : '📤 Submit to Database'}
            </button>
          </form>

          {message && (
            <div className={`message message-${message.type}`}>
              {message.text}
            </div>
          )}
        </div>

        <div className="discord-db-sidebar">
          <div className="sidebar-card">
            <h3>📋 Quick Templates</h3>
            {Object.entries(templates).map(([key, template]) => (
              <button
                key={key}
                type="button"
                className="template-btn"
                onClick={() => applyTemplate(key)}
              >
                {template.location} - {template.category}
              </button>
            ))}
          </div>

          <div className="sidebar-card">
            <h3>📊 Stats</h3>
            <div className="stats-grid">
              <div className="stat">
                <div className="stat-value">{stats.total}</div>
                <div className="stat-label">Total</div>
              </div>
              <div className="stat">
                <div className="stat-value">{stats.today}</div>
                <div className="stat-label">Today</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DiscordDatabaseForm;
