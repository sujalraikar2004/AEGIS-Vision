import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { 
  FaVideo, 
  FaCar, 
  FaShieldAlt,
  FaCrosshairs,
  FaFireAlt,
  FaFistRaised,
  FaChartLine,
  FaUser
} from 'react-icons/fa';
import './Sidebar.css';

const Sidebar = () => {
  const { user } = useAuth();

  const navItems = [
    {
      path: '/',
      icon: <FaVideo />,
      label: 'Surveillance',
      description: 'Live CCTV Feed'
    },
    {
      path: '/accident-detection',
      icon: <FaCar />,
      label: 'Accident Detection',
      description: 'Vehicle Incidents'
    },
    {
      path: '/weapon-detection',
      icon: <FaCrosshairs />,
      label: 'Weapon Detection',
      description: 'Armed Threats'
    },
    {
      path: '/explosion-detection',
      icon: <FaFireAlt />,
      label: 'Explosion Detection',
      description: 'Blast Events'
    },
    {
      path: '/violence-detection',
      icon: <FaFistRaised />,
      label: 'Violence Detection',
      description: 'Assault/Fight Events'
    },
    {
      path: '/crime-analysis',
      icon: <FaChartLine />,
      label: 'Crime Analysis',
      description: 'Statistics & Insights'
    }
  ];

  return (
    <div className="sidebar">
      <div className="sidebar-header">
        <FaShieldAlt className="logo-icon" />
        <div className="logo-text">
          <h1>AEGIS VISION</h1>
          <p>Control Panel</p>
        </div>
      </div>

      <nav className="sidebar-nav">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) => 
              isActive ? 'nav-item active' : 'nav-item'
            }
            end
          >
            <div className="nav-icon">{item.icon}</div>
            <div className="nav-content">
              <span className="nav-label">{item.label}</span>
              <span className="nav-description">{item.description}</span>
            </div>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="user-info">
          <FaUser className="user-icon" />
          <div className="user-details">
            <span className="user-name">{user?.full_name || 'Inspector Vijay Khanna'}</span>
            <span className="user-role">{user?.role || 'Inspector'}</span>
          </div>
        </div>

        <div className="status-indicator">
          <div className="status-dot"></div>
          <span>System Active</span>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;
