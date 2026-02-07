import React, { useState, useEffect } from 'react';
import { FaCar, FaVideo, FaUpload, FaSpinner, FaCheckCircle, FaExclamationTriangle, FaRobot, FaUsers, FaHeartbeat } from 'react-icons/fa';
import axios from 'axios';
import './DetectionPage.css';

const AccidentDetection = () => {
  const [selectedVideo, setSelectedVideo] = useState(null);
  const [processing, setProcessing] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [clips, setClips] = useState([]);
  const [verifying, setVerifying] = useState(false);
  const [results, setResults] = useState(null);
  const [showVideoGrid, setShowVideoGrid] = useState(false);
  const [agentMessages, setAgentMessages] = useState([]);

  // Auto-trigger Gemini verification after clips are displayed
  useEffect(() => {
    if (clips.length > 0 && sessionId && !verifying && !results) {
      // Small delay to ensure videos have rendered
      const timer = setTimeout(() => {
        startGeminiVerification(sessionId);
      }, 500);
      return () => clearTimeout(timer);
    }
  }, [clips, sessionId]);

  const normalizeClips = (items = []) => {
    return items.map((clip) => {
      // If clip_url is relative path like /clips/..., prefix with /api for proxy
      let playPath = clip.clip_url;
      if (playPath && !playPath.startsWith('http')) {
        playPath = `/api${playPath}`;
      } else if (playPath) {
        // Extract path from full URL
        try {
          const url = new URL(playPath);
          playPath = `/api${url.pathname}`;
        } catch (e) {
          playPath = `/api${playPath}`;
        }
      }

      return {
        ...clip,
        play_url: playPath,
      };
    });
  };

  const videos = [
    { id: 1, name: 'Camera 01', path: '/footagegrid/camera1.mp4' },
    { id: 2, name: 'Camera 02', path: '/footagegrid/camera2.mp4' },
    { id: 3, name: 'Camera 03', path: '/footagegrid/camera3.mp4' },
    { id: 4, name: 'Camera 04', path: '/footagegrid/camera4.mp4' }
  ];

  const handleVideoSelect = async (video) => {
    setSelectedVideo(video);
    setShowVideoGrid(false);
    setProcessing(true);
    setClips([]);
    setVerifying(false);
    setResults(null);

    try {
      // Fetch the video file
      const response = await fetch(video.path);
      const blob = await response.blob();
      const file = new File([blob], `${video.name}.mp4`, { type: 'video/mp4' });

      // Upload to accident detection endpoint
      const formData = new FormData();
      formData.append('video', file);

      const detectionResponse = await axios.post('/api/accident_detection', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      const data = detectionResponse.data;
      setSessionId(data.session_id);
      const normalizedClips = normalizeClips(data.results || []);
      console.log('Clip URLs:', normalizedClips.map(c => ({ original: c.clip_url, play: c.play_url })));
      setClips(normalizedClips);
      setProcessing(false);
    } catch (error) {
      console.error('Error processing video:', error);
      setProcessing(false);
      alert('Error processing video: ' + (error.response?.data?.detail || error.message));
    }
  };

  const startGeminiVerification = async (sid) => {
    const targetSession = sid || sessionId;
    if (!targetSession) {
      alert('Session not found. Please process a video first.');
      return;
    }

    setVerifying(true);
    setAgentMessages([]);
    
    // Simulate agent conversation
    const messages = [
      { agent: 'severity', text: 'Analyzing accident severity...', delay: 500 },
      { agent: 'human', text: 'Assessing potential injuries...', delay: 1500 },
      { agent: 'collateral', text: 'Evaluating property damage...', delay: 2500 },
      { agent: 'severity', text: 'Cross-referencing incident patterns...', delay: 3500 },
      { agent: 'human', text: 'Medical response priority calculated.', delay: 4500 },
      { agent: 'collateral', text: 'Generating final report...', delay: 5500 }
    ];

    messages.forEach(msg => {
      setTimeout(() => {
        setAgentMessages(prev => [...prev, msg]);
      }, msg.delay);
    });

    try {
      const response = await axios.post(`/api/gemini_verification/${targetSession}`);
      setResults(response.data);
      setAgentMessages([]);
      setVerifying(false);
    } catch (error) {
      console.error('Error in Gemini verification:', error);
      setVerifying(false);
      alert('Error in verification: ' + (error.response?.data?.detail || error.message));
    }
  };

  return (
    <div className="detection-page">
      {!selectedVideo && !showVideoGrid && (
        <div className="selection-screen">
          <div className="selection-content">
            <div className="selection-icon">
              <FaCar />
            </div>
            <h2>Accident Detection</h2>
            <p>
              Advanced CNN-based vehicle accident detection system. Select a CCTV footage to analyze 
              for potential vehicle accidents, collisions, and other traffic incidents.
            </p>
            <button 
              className="primary-btn"
              onClick={() => setShowVideoGrid(true)}
            >
              <FaVideo /> Select Footage
            </button>
          </div>
        </div>
      )}

      {showVideoGrid && (
        <div className="video-selection-grid">
          <h2 className="grid-title">Select CCTV Footage for Accident Analysis</h2>
          <div className="grid-container">
            {videos.map((video) => (
              <div 
                key={video.id} 
                className="grid-video-card"
              >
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
                    <FaCar /> Analyze
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {selectedVideo && (
        <div className="processing-screen">
          <div className="split-container">
            {/* Left Side - Clips */}
            <div className="left-panel">
              <div className="panel-header">
                <h3>Detected Clips</h3>
                {clips.length > 0 && (
                  <span className="clip-count">{clips.length} clips found</span>
                )}
              </div>
              
              {processing && (
                <div className="loading-state">
                  <FaSpinner className="spin" />
                  <p>Processing video with CNN model...</p>
                  <div className="progress-bar">
                    <div className="progress-fill"></div>
                  </div>
                </div>
              )}

              {!processing && clips.length === 0 && (
                <div className="empty-state">
                  <FaExclamationTriangle />
                  <p>No accidents detected in this footage</p>
                </div>
              )}

              {!processing && clips.length > 0 && (
                <div className="clips-grid">
                  {clips.map((clip, index) => (
                    <div key={index} className="clip-card">
                      <video 
                        className="clip-video"
                        controls
                        src={clip.play_url || clip.clip_url}
                      />
                      <div className="clip-info">
                        <span className="clip-number">Clip #{clip.clip_number}</span>
                        <span className="clip-time">{clip.timestamp}</span>
                        <div className="confidence-bar">
                          <div className="confidence-label">
                            <span>CNN Confidence</span>
                            <span>{(clip.cnn_confidence * 100).toFixed(1)}%</span>
                          </div>
                          <div className="confidence-track">
                            <div 
                              className="confidence-fill"
                              style={{width: `${clip.cnn_confidence * 100}%`}}
                            ></div>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Right Side - Verification Results */}
            <div className="right-panel">
              <div className="panel-header">
                <h3>AI Verification</h3>
                {results && (
                  <span className="verified-count">
                    {results.verified_count} verified
                  </span>
                )}
              </div>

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
                          <div className="node-content">Pattern Detection</div>
                        </div>
                        <div className="flow-line">
                          <div className="data-packet"></div>
                        </div>
                      </div>

                      <div className="flow-stage">
                        <div className="stage-node active">
                          <div className="node-pulse"></div>
                          <div className="node-content">Severity Analysis</div>
                        </div>
                        <div className="flow-line">
                          <div className="data-packet"></div>
                        </div>
                      </div>

                      <div className="flow-stage">
                        <div className="stage-node active">
                          <div className="node-pulse"></div>
                          <div className="node-content">Impact Assessment</div>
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
                            Initializing AI agents...
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              )}

              {!verifying && !results && clips.length === 0 && (
                <div className="waiting-state">
                  <FaSpinner className="pulse" />
                  <p>Waiting for clips to process...</p>
                </div>
              )}

              {results && (
                <div className="results-container">
                  {results.results.map((result, index) => (
                    <div key={index} className="result-card">
                      <div className="result-header">
                        <span className="result-clip">Clip #{result.clip_number}</span>
                        <span className={`result-status ${result.is_accident ? 'accident' : 'safe'}`}>
                          {result.is_accident ? (
                            <><FaExclamationTriangle /> ACCIDENT</>
                          ) : (
                            <><FaCheckCircle /> NO ACCIDENT</>
                          )}
                        </span>
                      </div>
                      
                      {result.is_accident && (
                        <div className="severity-indicator">
                          <span className="severity-label">Severity Level</span>
                          <div className="severity-bar">
                            <div 
                              className="severity-fill"
                              style={{
                                width: `${(result.SEVERITY / 10) * 100}%`,
                                backgroundColor: result.SEVERITY >= 7 ? '#ff3366' : result.SEVERITY >= 4 ? '#ffaa00' : '#00ff88'
                              }}
                            ></div>
                          </div>
                          <span className="severity-value">{result.SEVERITY}/10</span>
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
      )}
    </div>
  );
};

export default AccidentDetection;
