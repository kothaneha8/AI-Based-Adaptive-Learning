import React, { useState, useEffect } from 'react';
import axios from 'axios';

function LearningPath({ token }) {
  const [learningPath, setLearningPath] = useState(null);
  const [weakTopics, setWeakTopics] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchLearningPath();
  }, []);

  const fetchLearningPath = async () => {
    try {
      const response = await axios.get('http://localhost:8000/learning-path', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setLearningPath(response.data.learning_path);
      setWeakTopics(response.data.weak_topics);
    } catch (error) {
      console.error('Error fetching learning path:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Generating your personalized learning path...</div>;
  }

  return (
    <div>
      <h1 style={{ color: 'white', marginBottom: '2rem' }}>
        My Learning Path 🎯
      </h1>

      {/* Weak Topics Alert */}
      {weakTopics.length > 0 && (
        <div className="card" style={{ background: '#fff3cd', border: '2px solid #ffc107' }}>
          <h3 style={{ color: '#856404', marginBottom: '1rem' }}>
            📌 Topics Needing Attention
          </h3>
          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            {weakTopics.map((topic, index) => (
              <span key={index} style={{
                background: '#fff',
                padding: '0.5rem 1rem',
                borderRadius: '20px',
                border: '1px solid #ffc107',
                fontSize: '0.9rem'
              }}>
                {topic}
              </span>
            ))}
          </div>
          <p style={{ marginTop: '1rem', color: '#856404' }}>
            Your learning path prioritizes these topics to help you improve!
          </p>
        </div>
      )}

      {/* Learning Path */}
      <div className="card">
        <h2>Your Personalized Learning Path</h2>
        <p style={{ marginBottom: '2rem', color: '#666' }}>
          This path is tailored based on your performance, weak topics, and learning goals.
        </p>

        {learningPath && learningPath.length > 0 ? (
          <div>
            {learningPath.map((item, index) => (
              <div key={item.id} className="learning-path-item">
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <div style={{
                      background: '#667eea',
                      color: 'white',
                      width: '40px',
                      height: '40px',
                      borderRadius: '50%',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontWeight: '700'
                    }}>
                      {index + 1}
                    </div>
                    <div>
                      <h3 style={{ marginBottom: '0.25rem' }}>{item.title}</h3>
                      <p style={{ fontSize: '0.9rem', color: '#666', margin: 0 }}>
                        {item.description}
                      </p>
                    </div>
                  </div>
                  <div style={{ marginTop: '0.5rem', marginLeft: '56px' }}>
                    <span className={`difficulty ${getDifficultyLabel(item.difficulty_level)}`}>
                      {getDifficultyLabel(item.difficulty_level).toUpperCase()}
                    </span>
                    <span style={{
                      marginLeft: '0.5rem',
                      padding: '0.25rem 0.75rem',
                      background: '#e3f2fd',
                      borderRadius: '15px',
                      fontSize: '0.8rem'
                    }}>
                      {item.content_type}
                    </span>
                    <span style={{ marginLeft: '0.5rem', color: '#666', fontSize: '0.85rem' }}>
                      Topic: {item.topic}
                    </span>
                  </div>
                </div>
                <div>
                  <button className="btn-secondary">
                    Start →
                  </button>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div style={{ textAlign: 'center', padding: '3rem', color: '#666' }}>
            <p>No learning path generated yet.</p>
            <p>Complete some quizzes to get personalized recommendations!</p>
          </div>
        )}
      </div>

      {/* Progress Stats */}
      {learningPath && learningPath.length > 0 && (
        <div className="dashboard-grid">
          <div className="stat-card">
            <h3>Total Items</h3>
            <div className="value">{learningPath.length}</div>
          </div>
          <div className="stat-card">
            <h3>Completed</h3>
            <div className="value">0</div>
          </div>
          <div className="stat-card">
            <h3>In Progress</h3>
            <div className="value">1</div>
          </div>
          <div className="stat-card">
            <h3>Estimated Time</h3>
            <div className="value" style={{ fontSize: '1.5rem' }}>
              {learningPath.length * 30} min
            </div>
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

export default LearningPath;
