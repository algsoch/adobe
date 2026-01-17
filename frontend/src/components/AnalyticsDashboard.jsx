import { useState, useEffect } from 'react';
import api from '../services/api';
import '../styles/Features.css';
import '../styles/AnalyticsDashboard.css';

function AnalyticsDashboard() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [brandId, setBrandId] = useState('acme-corp');
  const [days, setDays] = useState(7);

  useEffect(() => {
    loadAnalytics();
  }, [brandId, days]);

  const loadAnalytics = async () => {
    setLoading(true);
    try {
      const response = await fetch(
        `http://localhost:8000/api/v1/analytics?brand_id=${brandId}&days=${days}`
      );
      const data = await response.json();
      setAnalytics(data);
    } catch (error) {
      console.error('Failed to load analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="analytics-dashboard">
        <div className="loading-state">
          <div className="spinner-large" />
          <span>Loading analytics data...</span>
        </div>
      </div>
    );
  }

  if (!analytics) {
    return (
      <div className="analytics-dashboard">
        <div className="error-state">
          <div className="error-icon">⚠️</div>
          <h3>Failed to Load Analytics</h3>
          <p>Unable to fetch analytics data. Please try again.</p>
          <button className="button-primary" onClick={loadAnalytics}>Retry</button>
        </div>
      </div>
    );
  }

  const { summary, status_distribution, top_users } = analytics;
  const total = Object.values(status_distribution || {}).reduce((a, b) => a + b, 0);

  const statusColors = {
    approved: '#27AE60',
    warning: '#F39C12',
    rejected: '#E74C3C',
    pending: '#3498DB'
  };

  const statusIcons = {
    approved: '✅',
    warning: '⚠️',
    rejected: '❌',
    pending: '⏳'
  };

  return (
    <div className="analytics-dashboard">
      <div className="analytics-hero">
        <div className="hero-content">
          <h1>📊 Analytics Dashboard</h1>
          <p>Real-time compliance insights and performance metrics</p>
        </div>
        <div className="analytics-controls">
          <div className="control-group">
            <label className="control-label">Time Period</label>
            <select
              className="control-select"
              value={days}
              onChange={(e) => setDays(Number(e.target.value))}
            >
              <option value={7}>Last 7 days</option>
              <option value={30}>Last 30 days</option>
              <option value={90}>Last 90 days</option>
              <option value={365}>Last year</option>
            </select>
          </div>
        </div>
      </div>

      <div className="analytics-stats-grid">
        <div className="analytics-stat-card primary">
          <div className="stat-card-icon">🔍</div>
          <div className="stat-card-content">
            <div className="stat-card-label">Total Checks</div>
            <div className="stat-card-value">{summary?.total_checks || 0}</div>
            <div className="stat-card-trend positive">
              <span className="trend-icon">↑</span>
              <span className="trend-text">Active</span>
            </div>
          </div>
          <div className="stat-card-bg"></div>
        </div>

        <div className="analytics-stat-card success">
          <div className="stat-card-icon">⭐</div>
          <div className="stat-card-content">
            <div className="stat-card-label">Average Score</div>
            <div className="stat-card-value">{summary?.average_compliance_score?.toFixed(1) || 0.0}<span className="value-unit">%</span></div>
            <div className="stat-card-trend positive">
              <span className="trend-icon">↑</span>
              <span className="trend-text">Improving</span>
            </div>
          </div>
          <div className="stat-card-bg"></div>
        </div>

        <div className="analytics-stat-card warning">
          <div className="stat-card-icon">⚠️</div>
          <div className="stat-card-content">
            <div className="stat-card-label">Total Violations</div>
            <div className="stat-card-value">{summary?.total_violations || 0}</div>
            <div className="stat-card-trend neutral">
              <span className="trend-text">{summary?.average_violations_per_check?.toFixed(2) || 0} per check</span>
            </div>
          </div>
          <div className="stat-card-bg"></div>
        </div>

        <div className="analytics-stat-card info">
          <div className="stat-card-icon">👥</div>
          <div className="stat-card-content">
            <div className="stat-card-label">Active Users</div>
            <div className="stat-card-value">{top_users?.length || 0}</div>
            <div className="stat-card-trend positive">
              <span className="trend-text">Engaged</span>
            </div>
          </div>
          <div className="stat-card-bg"></div>
        </div>
      </div>

      <div className="analytics-charts">
        <div className="chart-card">
          <div className="chart-card-header">
            <h3 className="chart-title">📈 Status Distribution</h3>
            <span className="chart-subtitle">{total} total checks</span>
          </div>
          <div className="chart-card-body">
            {status_distribution && Object.entries(status_distribution).map(([status, count]) => {
              const percentage = total > 0 ? (count / total) * 100 : 0;
              return (
                <div key={status} className="status-distribution-item">
                  <div className="status-info">
                    <span className="status-icon">{statusIcons[status] || '📊'}</span>
                    <span className="status-name">{status.charAt(0).toUpperCase() + status.slice(1)}</span>
                  </div>
                  <div className="status-bar-container">
                    <div 
                      className="status-bar-progress"
                      style={{ 
                        width: `${percentage}%`,
                        backgroundColor: statusColors[status] || '#95A5A6'
                      }}
                    >
                      {percentage > 10 && <span className="bar-label">{count}</span>}
                    </div>
                  </div>
                  <div className="status-stats">
                    <span className="status-count">{count}</span>
                    <span className="status-percent">{percentage.toFixed(1)}%</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {top_users && top_users.length > 0 && (
          <div className="chart-card">
            <div className="chart-card-header">
              <h3 className="chart-title">🏆 Top Contributors</h3>
              <span className="chart-subtitle">Most active users</span>
            </div>
            <div className="chart-card-body">
              <div className="top-users-grid">
                {top_users.slice(0, 5).map((user, idx) => (
                  <div key={user.user_id} className="user-card">
                    <div className="user-rank-badge" data-rank={idx + 1}>
                      {idx + 1}
                    </div>
                    <div className="user-info">
                      <div className="user-avatar">
                        {user.user_id.charAt(0).toUpperCase()}
                      </div>
                      <div className="user-details">
                        <div className="user-name">{user.user_id}</div>
                        <div className="user-activity">
                          <span className="activity-icon">🔍</span>
                          <span className="activity-count">{user.checks} checks</span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default AnalyticsDashboard;
