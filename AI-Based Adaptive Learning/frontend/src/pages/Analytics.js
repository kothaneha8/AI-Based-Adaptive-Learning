import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

function Analytics({ token, user }) {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (user) {
      fetchAnalytics();
    }
  }, [user]);

  const fetchAnalytics = async () => {
    try {
      const response = await axios.get(
        `http://localhost:8000/analytics/student/${user.id}`,
        {
          headers: { Authorization: `Bearer ${token}` }
        }
      );
      setAnalytics(response.data);
    } catch (error) {
      console.error('Error fetching analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading analytics...</div>;
  }

  if (!analytics) {
    return (
      <div className="card">
        <p>No analytics data available yet.</p>
      </div>
    );
  }

  const topicPerformance = analytics.topic_performance || {};
  const chartData = {
    labels: Object.keys(topicPerformance),
    datasets: [
      {
        label: 'Average Score (%)',
        data: Object.values(topicPerformance).map(t => t.average * 100),
        backgroundColor: 'rgba(102, 126, 234, 0.6)',
        borderColor: 'rgba(102, 126, 234, 1)',
        borderWidth: 2
      }
    ]
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Performance by Topic'
      }
    },
    scales: {
      y: {
        min: 0,
        max: 100,
        ticks: {
          callback: function(value) {
            return value + '%';
          }
        }
      }
    }
  };

  return (
    <div>
      <h1 style={{ color: 'white', marginBottom: '2rem' }}>
        Analytics Dashboard 📊
      </h1>

      {/* Summary Stats */}
      <div className="dashboard-grid">
        <div className="stat-card">
          <h3>Total Attempts</h3>
          <div className="value">{analytics.total_attempts}</div>
        </div>
        <div className="stat-card">
          <h3>Average Score</h3>
          <div className="value">{(analytics.average_score * 100).toFixed(0)}%</div>
        </div>
        <div className="stat-card">
          <h3>Average Time</h3>
          <div className="value" style={{ fontSize: '1.5rem' }}>
            {Math.round(analytics.average_time / 60)} min
          </div>
        </div>
        <div className="stat-card">
          <h3>Learning Style</h3>
          <div className="value" style={{ fontSize: '1.5rem' }}>
            {analytics.learning_style || 'N/A'}
          </div>
        </div>
      </div>

      {/* Performance Chart */}
      {Object.keys(topicPerformance).length > 0 && (
        <div className="card">
          <h2>Performance by Topic</h2>
          <Bar data={chartData} options={chartOptions} />
        </div>
      )}

      {/* Topic Details */}
      <div className="card">
        <h2>Detailed Topic Performance</h2>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ background: '#f8f9fa', borderBottom: '2px solid #dee2e6' }}>
                <th style={{ padding: '1rem', textAlign: 'left' }}>Topic</th>
                <th style={{ padding: '1rem', textAlign: 'center' }}>Attempts</th>
                <th style={{ padding: '1rem', textAlign: 'center' }}>Average Score</th>
                <th style={{ padding: '1rem', textAlign: 'center' }}>Status</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(topicPerformance).map(([topic, data]) => (
                <tr key={topic} style={{ borderBottom: '1px solid #dee2e6' }}>
                  <td style={{ padding: '1rem', fontWeight: '600', textTransform: 'capitalize' }}>
                    {topic}
                  </td>
                  <td style={{ padding: '1rem', textAlign: 'center' }}>
                    {data.count}
                  </td>
                  <td style={{ padding: '1rem', textAlign: 'center' }}>
                    <span style={{
                      padding: '0.25rem 0.75rem',
                      borderRadius: '15px',
                      background: data.average > 0.7 ? '#d4edda' : data.average > 0.5 ? '#fff3cd' : '#f8d7da',
                      color: data.average > 0.7 ? '#155724' : data.average > 0.5 ? '#856404' : '#721c24',
                      fontWeight: '600'
                    }}>
                      {(data.average * 100).toFixed(0)}%
                    </span>
                  </td>
                  <td style={{ padding: '1rem', textAlign: 'center' }}>
                    {data.average > 0.7 ? '✓ Strong' : data.average > 0.5 ? '⚠ Improving' : '✗ Needs Work'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Skill Levels */}
      {analytics.skill_levels && Object.keys(analytics.skill_levels).length > 0 && (
        <div className="card">
          <h2>Current Skill Levels</h2>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '1rem' }}>
            {Object.entries(analytics.skill_levels).map(([skill, level]) => (
              <div key={skill} style={{
                padding: '1rem',
                background: '#f8f9fa',
                borderRadius: '8px'
              }}>
                <h4 style={{ marginBottom: '0.5rem', textTransform: 'capitalize' }}>{skill}</h4>
                <div style={{
                  width: '100%',
                  height: '10px',
                  background: '#e0e0e0',
                  borderRadius: '5px',
                  overflow: 'hidden'
                }}>
                  <div style={{
                    width: `${level * 100}%`,
                    height: '100%',
                    background: level > 0.7 ? '#4caf50' : level > 0.4 ? '#ff9800' : '#f44336',
                    transition: 'width 0.3s ease'
                  }} />
                </div>
                <div style={{ marginTop: '0.5rem', fontSize: '0.9rem', color: '#666' }}>
                  {(level * 100).toFixed(0)}% proficiency
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default Analytics;
