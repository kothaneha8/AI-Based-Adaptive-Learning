import React from 'react';
import { Link } from 'react-router-dom';

function Navigation({ user, onLogout }) {
  return (
    <nav className="navigation">
      <div className="nav-brand">
        <h2>🎓 Adaptive Learning Platform</h2>
        {user && <span style={{ marginLeft: '1rem', color: '#666' }}>Welcome, {user.full_name}!</span>}
      </div>
      <ul className="nav-links">
        <li><Link to="/dashboard">Dashboard</Link></li>
        <li><Link to="/content">Content Library</Link></li>
        <li><Link to="/learning-path">My Learning Path</Link></li>
        {user && user.role === 'teacher' && (
          <li><Link to="/analytics">Analytics</Link></li>
        )}
      </ul>
      <button onClick={onLogout} className="logout-btn">Logout</button>
    </nav>
  );
}

export default Navigation;
