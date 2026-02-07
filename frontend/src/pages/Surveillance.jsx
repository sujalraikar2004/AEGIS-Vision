import React, { useState, useEffect } from 'react';
import { FaVideo, FaCircle } from 'react-icons/fa';
import { useAuth } from '../context/AuthContext';
import './Surveillance.css';

const Surveillance = () => {
  const [currentTime, setCurrentTime] = useState(new Date());
  const { user } = useAuth();

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date());
    }, 1000);

    return () => clearInterval(timer);
  }, []);

  const videos = [
    { id: 1, name: 'Camera 01', location: 'Powai Bypass', status: 'active' },
    { id: 2, name: 'Camera 02', location: 'Parking Area', status: 'active' },
    { id: 3, name: 'Camera 03', location: 'Magson Super Market', status: 'active' },
    { id: 4, name: 'Camera 04', location: 'City Center', status: 'active' }
  ];

  return (
    <div className="surveillance-page">
      <div className="page-header">
        <div className="header-content">
          <div className="header-title">
            <FaVideo className="header-icon" />
            <div>
              <h1>Live Surveillance</h1>
              <p>Welcome, {user?.full_name || 'Inspector'} - Real-time CCTV Monitoring System</p>
            </div>
          </div>
          <div className="header-info">
            <div className="time-display">
              <span className="date">{currentTime.toLocaleDateString()}</span>
              <span className="time">{currentTime.toLocaleTimeString()}</span>
            </div>
            <div className="status-badge">
              <FaCircle className="status-icon" />
              <span>All Systems Operational</span>
            </div>
          </div>
        </div>
      </div>

      <div className="surveillance-content">
        <div className="video-grid">
          {videos.map((video) => (
            <div key={video.id} className="video-container">
              <div className="video-wrapper">
                <video
                  className="cctv-video"
                  autoPlay
                  loop
                  muted
                  playsInline
                >
                  <source src={`/footagegrid/camera${video.id}.mp4`} type="video/mp4" />
                  Video not supported
                </video>
                <div className="video-overlay">
                  <div className="video-header">
                    <div className="camera-info">
                      <div className="recording-indicator">
                        <div className="rec-dot"></div>
                        <span>REC</span>
                      </div>
                      <span className="camera-name">{video.name}</span>
                    </div>
                    <div className="camera-status">
                      <FaCircle className="status-dot" />
                      <span>LIVE</span>
                    </div>
                  </div>
                  <div className="video-footer">
                    <span className="location">{video.location}</span>
                    <span className="timestamp">{currentTime.toLocaleTimeString()}</span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        <div className="system-stats">
          <div className="stat-card">
            <div className="stat-icon" style={{backgroundColor: 'rgba(0, 212, 255, 0.2)'}}>
              <FaVideo style={{color: 'var(--accent-blue)'}} />
            </div>
            <div className="stat-content">
              <span className="stat-value">4</span>
              <span className="stat-label">Active Cameras</span>
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-icon" style={{backgroundColor: 'rgba(0, 255, 136, 0.2)'}}>
              <FaCircle style={{color: 'var(--success)'}} />
            </div>
            <div className="stat-content">
              <span className="stat-value">100%</span>
              <span className="stat-label">System Uptime</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Surveillance;
