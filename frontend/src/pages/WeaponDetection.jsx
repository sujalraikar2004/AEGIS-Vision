import { useState, useEffect } from 'react';
import { FaVideo, FaExclamationTriangle, FaCheckCircle, FaCrosshairs, FaShieldAlt, FaUserSecret } from 'react-icons/fa';
import { BiLoaderAlt } from 'react-icons/bi';
import { SiGoogle } from 'react-icons/si';
import axios from 'axios';
import './DetectionPage.css';

function WeaponDetection() {
  const [showGrid, setShowGrid] = useState(false);
  const [selectedVideo, setSelectedVideo] = useState(null);
  const [processing, setProcessing] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [clips, setClips] = useState([]);
  const [verifying, setVerifying] = useState(false);
  const [results, setResults] = useState(null);
  const [agentMessages, setAgentMessages] = useState([]);

  // Auto-trigger Gemini verification after clips are displayed
  useEffect(() => {
    if (clips.length > 0 && sessionId && !verifying && !results) {
      const timer = setTimeout(() => {
        startGeminiVerification();
      }, 500);
      return () => clearTimeout(timer);
    }
  }, [clips, sessionId]);

  // Mock CCTV videos from footagegrid folder
  const cctvVideos = [
    { id: 1, name: 'Camera 1 - Powai Bypass', path: '/footagegrid/camera1.mp4' },
    { id: 2, name: 'Camera 2 - Parking Lot', path: '/footagegrid/camera2.mp4' },
    { id: 3, name: 'Camera 3 - Magson SuperMarket', path: '/footagegrid/camera3.mp4' },
    { id: 4, name: 'Camera 4 - Back Exit', path: '/footagegrid/camera4.mp4' }
  ];

  const handleShowGrid = () => {
    setShowGrid(true);
  };

  const handleVideoSelect = async (video) => {
    setSelectedVideo(video);
    setProcessing(true);
    setClips([]);
    setVerifying(false);
    setResults(null);
    
    try {
      // Fetch the video file
      const response = await fetch(video.path);
      const blob = await response.blob();
      
      // Extract filename from path (e.g., camera1.mp4)
      const filename = video.path.split('/').pop();
      
      // Create FormData and upload
      const formData = new FormData();
      formData.append('video', blob, filename);
      
      // Send to weapon detection API
      const detectionResponse = await axios.post('/api/weapon_detection', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      
      console.log('Weapon detection response:', detectionResponse.data);
      setSessionId(detectionResponse.data.session_id);
      setClips(detectionResponse.data.results || []);
    } catch (error) {
      console.error('Weapon detection failed:', error);
      alert('Failed to process video for weapon detection');
    } finally {
      setProcessing(false);
    }
  };

  const startGeminiVerification = async () => {
    if (!sessionId) return;
    
    setVerifying(true);
    setAgentMessages([]);
    
    // Simulate agent conversation for weapon detection
    const messages = [
      { agent: 'threat', text: 'Scanning for weapon signatures...', delay: 500 },
      { agent: 'security', text: 'Analyzing threat level patterns...', delay: 1500 },
      { agent: 'tactical', text: 'Evaluating tactical response requirements...', delay: 2500 },
      { agent: 'threat', text: 'Cross-checking weapon classifications...', delay: 3500 },
      { agent: 'security', text: 'Public safety assessment in progress...', delay: 4500 },
      { agent: 'tactical', text: 'Finalizing incident report...', delay: 5500 }
    ];

    messages.forEach(msg => {
      setTimeout(() => {
        setAgentMessages(prev => [...prev, msg]);
      }, msg.delay);
    });
    
    try {
      const response = await axios.post(`/api/gemini_verification/${sessionId}`);
      setResults(response.data);
      setAgentMessages([]);
    } catch (error) {
      console.error('Gemini verification failed:', error);
      alert('Failed to verify with Gemini AI');
    } finally {
      setVerifying(false);
    }
  };

  const getSeverityColor = (level) => {
    if (level >= 7) return 'var(--accent-red)';
    if (level >= 4) return 'var(--accent-yellow)';
    return 'var(--success)';
  };

  // Initial selection screen
  if (!showGrid && !selectedVideo) {
    return (
      <div className="detection-page">
        <div className="selection-screen">
          <div className="selection-content">
            <div className="selection-icon">
              <FaCrosshairs />
            </div>
            <h2>Weapon Detection</h2>
            <p>
              Advanced YOLOv8 weapon detection system. Select a CCTV footage to analyze 
              for potential weapon threats including guns, knives, and other dangerous objects.
            </p>
            <button className="primary-btn" onClick={handleShowGrid}>
              <FaVideo /> Select Footage
            </button>
          </div>
        </div>
      </div>
    );
  }

  // Video selection grid
  if (showGrid && !selectedVideo) {
    return (
      <div className="detection-page">
        <div className="video-selection-grid">
          <h2 className="grid-title">Select CCTV Footage for Weapon Analysis</h2>
          <div className="grid-container">
            {cctvVideos.map((video) => (
              <div key={video.id} className="grid-video-card">
                <video 
                  className="grid-video" 
                  src={video.path} 
                  autoPlay 
                  loop 
                  muted
                />
                <div className="grid-video-overlay">
                  <span className="grid-video-name">{video.name}</span>
                  <button 
                    className="select-btn"
                    onClick={() => handleVideoSelect(video)}
                  >
                    <FaCrosshairs /> Analyze
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  // Processing/Results screen
  return (
    <div className="detection-page">
      <div className="processing-screen">
        <div className="split-container">
          {/* Left Panel - Detected Weapon Clips */}
          <div className="left-panel">
            <div className="panel-header">
              <h3>Detected Clips</h3>
              {clips.length > 0 && (
                <span className="clip-count">{clips.length} Clips Found</span>
              )}
            </div>

            {processing && (
              <div className="loading-state">
                <BiLoaderAlt className="spin" style={{ fontSize: '60px', color: 'var(--accent-blue)' }} />
                <p>Processing Video with YOLOv8...</p>
                <span className="loading-subtitle">Detecting weapons and threats</span>
                <div className="progress-bar">
                  <div className="progress-fill"></div>
                </div>
              </div>
            )}

            {!processing && clips.length === 0 && (
              <div className="empty-state">
                <FaCheckCircle style={{ fontSize: '60px', color: 'var(--success)' }} />
                <p>No Weapon Activity Detected</p>
                <span className="loading-subtitle">This footage appears safe</span>
              </div>
            )}

            {!processing && clips.length > 0 && (
              <div className="clips-grid">
                {clips.map((clip, index) => (
                  <div key={index} className="clip-card">
                    <video 
                      className="clip-video" 
                      src={`/api${clip.clip_url}`}
                      controls
                    />
                    <div className="clip-info">
                      <div>
                        <span className="clip-number">Clip {index + 1}</span>
                        <span className="clip-time">
                          {typeof clip.timestamp === 'number' ? `${clip.timestamp.toFixed(2)}s` : clip.timestamp}
                        </span>
                      </div>
                      <div className="confidence-bar">
                        <div className="confidence-label">
                          <span>Threat Confidence</span>
                          <span>{(clip.yolo_confidence * 100).toFixed(1)}%</span>
                        </div>
                        <div className="confidence-track">
                          <div 
                            className="confidence-fill" 
                            style={{ 
                              width: `${clip.yolo_confidence * 100}%`,
                              background: 'linear-gradient(90deg, var(--accent-red), var(--accent-yellow))'
                            }}
                          />
                        </div>
                      </div>
                    </div>
                  </div>
                ))}              </div>
            )}
          </div>

          {/* Right Panel - Gemini Verification */}
          <div className="right-panel">
            <div className="panel-header">
              <h3>AI Verification</h3>
              {results && (
                <span className="verified-count">
                  <FaCheckCircle /> Verified
                </span>
              )}
            </div>

            {!verifying && !results && clips.length === 0 && (
              <div className="waiting-state">
                <SiGoogle style={{ fontSize: '60px', color: 'var(--accent-blue)' }} />
                <p>Waiting for clips...</p>
                <span className="loading-subtitle">
                  {processing 
                    ? 'Processing video...' 
                    : clips.length > 0 
                      ? 'Click verify to start AI analysis' 
                      : 'No clips to verify'}
                </span>
              </div>
            )}

            {verifying && (
              <div className="loading-state">
                <div className="agent-flow">
                  <h4 className="flow-title">AI Analysis Pipeline</h4>
                  
                  <div className="flow-container">
                    <div className="flow-stage">
                      <div className="stage-node">
                        <div className="node-pulse"></div>
                        <div className="node-content">Video Input</div>
                      </div>
                      <div className="flow-line">
                        <div className="data-packet"></div>
                      </div>
                    </div>

                    <div className="flow-stage">
                      <div className="stage-node active">
                        <div className="node-pulse"></div>
                        <div className="node-content">Threat Detection</div>
                      </div>
                      <div className="flow-line">
                        <div className="data-packet"></div>
                      </div>
                    </div>

                    <div className="flow-stage">
                      <div className="stage-node active">
                        <div className="node-pulse"></div>
                        <div className="node-content">Risk Assessment</div>
                      </div>
                      <div className="flow-line">
                        <div className="data-packet"></div>
                      </div>
                    </div>

                    <div className="flow-stage">
                      <div className="stage-node active">
                        <div className="node-pulse"></div>
                        <div className="node-content">Security Analysis</div>
                      </div>
                      <div className="flow-line">
                        <div className="data-packet"></div>
                      </div>
                    </div>

                    <div className="flow-stage">
                      <div className="stage-node active">
                        <div className="node-pulse"></div>
                        <div className="node-content">Report Generation</div>
                      </div>
                    </div>
                  </div>

                  <div className="flow-status">
                    {agentMessages.length === 0 && (
                      <div className="status-message initializing">
                        <div className="message-bubble">
                          Deploying AI threat assessment agents...
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )}

            {results && (
              <div className="results-container">
                {(Array.isArray(results.results) ? results.results : []).map((result, index) => (
                  <div key={index} className="result-card">
                    <div className="result-header">
                      <span className="result-clip">Clip #{result.clip_number}</span>
                      <span className={`result-status ${result.is_weapon_incident ? 'accident' : 'safe'}`}>
                        {result.is_weapon_incident ? (
                          <>
                            <FaExclamationTriangle /> WEAPON DETECTED
                          </>
                        ) : (
                          <>
                            <FaCheckCircle /> SAFE
                          </>
                        )}
                      </span>
                    </div>
                    
                    {result.is_weapon_incident && result.THREAT_LEVEL !== undefined && (
                      <div className="severity-indicator">
                        <span className="severity-label">Threat Level (0-10):</span>
                        <div className="severity-bar">
                          <div 
                            className="severity-fill" 
                            style={{ 
                              width: `${(result.THREAT_LEVEL / 10) * 100}%`,
                              background: getSeverityColor(result.THREAT_LEVEL)
                            }}
                          />
                        </div>
                        <span 
                          className="severity-value"
                          style={{ color: getSeverityColor(result.THREAT_LEVEL) }}
                        >
                          {result.THREAT_LEVEL}/10
                        </span>
                      </div>
                    )}
                    
                    <div className="result-description">
                      <p>{result.DESCRIPTION}</p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default WeaponDetection;
