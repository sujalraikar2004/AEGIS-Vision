import React, { useState, useEffect } from 'react';
import { FaVideo, FaExclamationTriangle, FaCheckCircle, FaFireAlt, FaShieldAlt } from 'react-icons/fa';
import axios from 'axios';
import './DetectionPage.css';

function ExplosionDetection() {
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

  const cctvVideos = [
    { id: 1, name: 'Camera 1 - Powai Bypass', path: '/footagegrid/camera1.mp4' },
    { id: 2, name: 'Camera 2 - Parking Lot', path: '/footagegrid/camera2.mp4' },
    { id: 3, name: 'Camera 3 - Magson SuperMarket', path: '/footagegrid/camera3.mp4' },
    { id: 4, name: 'Camera 4 - Back Exit', path: '/footagegrid/camera4.mp4' }
  ];

  const normalizeClips = (items = []) => {
    return items.map((clip) => {
      let playPath = clip.clip_url || clip.clip_path;
      if (playPath && !playPath.startsWith('http')) {
        playPath = `/api${playPath}`;
      } else if (playPath) {
        try {
          const url = new URL(playPath);
          playPath = `/api${url.pathname}`;
        } catch (e) {
          playPath = `/api${playPath}`;
        }
      }
      return { ...clip, play_url: playPath };
    });
  };

  const handleShowGrid = () => setShowGrid(true);

  const handleVideoSelect = async (video) => {
    setSelectedVideo(video);
    setProcessing(true);
    setClips([]);
    setVerifying(false);
    setResults(null);
    try {
      const response = await fetch(video.path);
      const blob = await response.blob();
      
      // Extract filename from path (e.g., camera1.mp4)
      const filename = video.path.split('/').pop();
      
      const formData = new FormData();
      formData.append('video', blob, filename);

      const detectionResponse = await axios.post('/api/explosion_detection', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      setSessionId(detectionResponse.data.session_id);
      setClips(normalizeClips(detectionResponse.data.clips || []));
    } catch (error) {
      console.error('Explosion detection failed:', error);
      alert('Failed to process video for explosion detection');
    } finally {
      setProcessing(false);
    }
  };

  const startGeminiVerification = async () => {
    if (!sessionId) return;
    setVerifying(true);
    setAgentMessages([]);

    const messages = [
      { agent: 'blast', text: 'Scanning for blast signatures...', delay: 500 },
      { agent: 'impact', text: 'Evaluating blast radius and impact zones...', delay: 1500 },
      { agent: 'environment', text: 'Assessing environmental hazards...', delay: 2500 },
      { agent: 'blast', text: 'Cross-checking explosive patterns...', delay: 3500 },
      { agent: 'impact', text: 'Estimating structural damage...', delay: 4500 },
      { agent: 'environment', text: 'Finalizing incident report...', delay: 5500 }
    ];
    messages.forEach(msg => setTimeout(() => setAgentMessages(prev => [...prev, msg]), msg.delay));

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

  // Initial selection screen
  if (!showGrid && !selectedVideo) {
    return (
      <div className="detection-page">
        <div className="selection-screen">
          <div className="selection-content">
            <div className="selection-icon">
              <FaFireAlt />
            </div>
            <h2>Explosion Detection</h2>
            <p>YOLO-based explosion detection. Select a CCTV footage to analyze for blast events.</p>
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
          <h2 className="grid-title">Select CCTV Footage for Explosion Analysis</h2>
          <div className="grid-container">
            {cctvVideos.map((video) => (
              <div key={video.id} className="grid-video-card">
                <video className="grid-video" src={video.path} autoPlay loop muted />
                <div className="grid-video-overlay">
                  <span className="grid-video-name">{video.name}</span>
                  <button className="select-btn" onClick={() => handleVideoSelect(video)}>
                    Analyze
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
          {/* Left Panel - Clips */}
          <div className="left-panel">
            <div className="panel-header">
              <h3>Detected Clips</h3>
              {clips.length > 0 && <span className="clip-count">{clips.length} Clips Found</span>}
            </div>

            {processing && (
              <div className="loading-state">
                <div className="spinner"></div>
                <p>Processing Video with YOLO...</p>
                <div className="progress-bar"><div className="progress-fill"></div></div>
              </div>
            )}

            {!processing && clips.length === 0 && (
              <div className="empty-state">
                <FaCheckCircle />
                <p>No Explosion Activity Detected</p>
              </div>
            )}

            {!processing && clips.length > 0 && (
              <div className="clips-grid">
                {clips.map((clip, index) => (
                  <div key={index} className="clip-card">
                    <video className="clip-video" src={clip.play_url} controls />
                    <div className="clip-info">
                      <div>
                        <span className="clip-number">Clip {index + 1}</span>
                        <span className="clip-time">{clip.timestamp}</span>
                      </div>
                      <div className="confidence-bar">
                        <div className="confidence-label">
                          <span>Detection Confidence</span>
                          <span>{(clip.yolo_confidence * 100).toFixed(1)}%</span>
                        </div>
                        <div className="confidence-track">
                          <div className="confidence-fill" style={{ width: `${clip.yolo_confidence * 100}%` }} />
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Right Panel - Gemini Verification */}
          <div className="right-panel">
            <div className="panel-header">
              <h3>AI Verification</h3>
              {results && (<span className="verified-count"><FaCheckCircle /> Verified</span>)}
            </div>

            {!verifying && !results && clips.length === 0 && (
              <div className="waiting-state">
                <FaShieldAlt />
                <p>Waiting for clips...</p>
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
                        <div className="node-content">Blast Detection</div>
                      </div>
                      <div className="flow-line">
                        <div className="data-packet"></div>
                      </div>
                    </div>

                    <div className="flow-stage">
                      <div className="stage-node active">
                        <div className="node-pulse"></div>
                        <div className="node-content">Impact Analysis</div>
                      </div>
                      <div className="flow-line">
                        <div className="data-packet"></div>
                      </div>
                    </div>

                    <div className="flow-stage">
                      <div className="stage-node active">
                        <div className="node-pulse"></div>
                        <div className="node-content">Severity Assessment</div>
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
                        <div className="message-bubble">Initializing AI agents...</div>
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
                      <span className={`result-status ${result.is_explosion ? 'accident' : 'safe'}`}>
                        {result.is_explosion ? (<><FaExclamationTriangle /> EXPLOSION DETECTED</>) : (<><FaCheckCircle /> SAFE</>)}
                      </span>
                    </div>
                    {result.is_explosion && result.SEVERITY !== undefined && (
                      <div className="severity-indicator">
                        <span className="severity-label">Severity (0-10):</span>
                        <div className="severity-bar">
                          <div className="severity-fill" style={{ width: `${(result.SEVERITY / 10) * 100}%` }} />
                        </div>
                        <span className="severity-value">{result.SEVERITY}/10</span>
                      </div>
                    )}
                    <div className="result-description"><p>{result.DESCRIPTION || 'Analysis complete.'}</p></div>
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

export default ExplosionDetection;
