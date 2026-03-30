import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

function Dashboard({ token, user }) {
  const [profile, setProfile] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const headers = { Authorization: `Bearer ${token}` };
      
      // Fetch profile
      const profileRes = await axios.get('http://localhost:8000/profile', { headers });
      setProfile(profileRes.data);
      
      // Fetch recommendations
      const recRes = await axios.get('http://localhost:8000/recommendations', { headers });
      setRecommendations(recRes.data);
      
      // Fetch analytics if user exists
      if (user) {
        const analyticsRes = await axios.get(
          `http://localhost:8000/analytics/student/${user.id}`,
          { headers }
        );
        setAnalytics(analyticsRes.data);
      }
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading your personalized dashboard...</div>;
  }

  const skillLevels = profile?.skill_levels || {};
  const chartData = {
    labels: Object.keys(skillLevels),
    datasets: [
      {
        label: 'Skill Levels',
        data: Object.values(skillLevels),
        borderColor: 'rgb(102, 126, 234)',
        backgroundColor: 'rgba(102, 126, 234, 0.2)',
        tension: 0.4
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
        text: 'Your Skill Progress'
      }
    },
    scales: {
      y: {
        min: 0,
        max: 1,
        ticks: {
          callback: function(value) {
            return (value * 100) + '%';
          }
        }
      }
    }
  };

  return (
    <div>
      <h1 style={{ color: 'white', marginBottom: '2rem' }}>
        Welcome back, {user?.full_name}! 🎓
      </h1>

      {/* Stats Cards */}
      <div className="dashboard-grid">
        <div className="stat-card">
          <h3>Total Attempts</h3>
          <div className="value">{analytics?.total_attempts || 0}</div>
        </div>
        <div className="stat-card">
          <h3>Average Score</h3>
          <div className="value">{((analytics?.average_score || 0) * 100).toFixed(0)}%</div>
        </div>
        <div className="stat-card">
          <h3>Learning Style</h3>
          <div className="value" style={{ fontSize: '1.5rem' }}>
            {profile?.learning_style || 'Not Set'}
          </div>
        </div>
        <div className="stat-card">
          <h3>Topics Mastered</h3>
          <div className="value">
            {Object.values(skillLevels).filter(level => level > 0.7).length}
          </div>
        </div>
      </div>

      {/* Skill Progress Chart */}
      {Object.keys(skillLevels).length > 0 && (
        <div className="card">
          <h2>📊 Your Skill Progress</h2>
          <Line data={chartData} options={chartOptions} />
        </div>
      )}

      {/* Personalized Recommendations */}
      <div className="card">
        <h2>🎯 Recommended for You</h2>
        {recommendations.length > 0 ? (
          <div className="content-list">
            {recommendations.slice(0, 6).map((rec, index) => (
              <div key={index} className="content-item">
                <h3>{rec.content.title}</h3>
                <p>{rec.content.description}</p>
                <span className={`difficulty ${getDifficultyLabel(rec.content.difficulty_level)}`}>
                  {getDifficultyLabel(rec.content.difficulty_level).toUpperCase()}
                </span>
                <p style={{ marginTop: '0.5rem', fontSize: '0.85rem', color: '#666' }}>
                  {rec.reason}
                </p>
              </div>
            ))}
          </div>
        ) : (
          <p>Complete some quizzes to get personalized recommendations!</p>
        )}
      </div>

      {/* Topic Performance */}
      {analytics?.topic_performance && Object.keys(analytics.topic_performance).length > 0 && (
        <div className="card">
          <h2>📚 Topic Performance</h2>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '1rem' }}>
            {Object.entries(analytics.topic_performance).map(([topic, data]) => (
              <div key={topic} style={{
                padding: '1rem',
                background: '#f8f9fa',
                borderRadius: '8px',
                textAlign: 'center'
              }}>
                <h4 style={{ marginBottom: '0.5rem', textTransform: 'capitalize' }}>{topic}</h4>
                <div style={{ fontSize: '2rem', fontWeight: '700', color: '#667eea' }}>
                  {(data.average * 100).toFixed(0)}%
                </div>
                <div style={{ fontSize: '0.85rem', color: '#666' }}>
                  {data.count} attempts
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function getDifficultyLabel(level) {
  if (level < 0.33) return 'easy';
  if (level < 0.67) return 'medium';
  return 'hard';
}

export default Dashboard;
