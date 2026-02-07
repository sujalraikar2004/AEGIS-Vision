import React, { useState, useEffect } from 'react';
import { FaVideo, FaExclamationTriangle, FaCheckCircle, FaFistRaised, FaShieldAlt } from 'react-icons/fa';
import axios from 'axios';
import './DetectionPage.css';

function ViolenceDetection() {
  const [showGrid, setShowGrid] = useState(false);
  const [selectedVideo, setSelectedVideo] = useState(null);
  const [processing, setProcessing] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [clips, setClips] = useState([]);
  const [verifying, setVerifying] = useState(false);
  const [results, setResults] = useState(null);
  const [agentMessages, setAgentMessages] = useState([]);

  useEffect(() => {
    if (clips.length > 0 && sessionId && !verifying && !results) {
      const t = setTimeout(() => startGeminiVerification(), 500);
      return () => clearTimeout(t);
    }
  }, [clips, sessionId]);

  const cctvVideos = [
    { id: 1, name: 'Camera 1 - Powai Bypass', path: '/footagegrid/camera1.mp4' },
    { id: 2, name: 'Camera 2 - Parking Lot', path: '/footagegrid/camera2.mp4' },
    { id: 3, name: 'Camera 3 - Magson SuperMarket', path: '/footagegrid/camera3.mp4' },
    { id: 4, name: 'Camera 4 - Back Exit', path: '/footagegrid/camera4.mp4' }
  ];

  const normalizeClips = (items = []) => items.map((clip) => {
    let playPath = clip.clip_url || clip.clip_path;
    if (playPath && !playPath.startsWith('http')) playPath = `/api${playPath}`;
    else if (playPath) {
      try { const u = new URL(playPath); playPath = `/api${u.pathname}`; } catch { playPath = `/api${playPath}`; }
    }
    return { ...clip, play_url: playPath };
  });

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
      const detectionResponse = await axios.post('/api/violence_detection', formData, { headers: { 'Content-Type': 'multipart/form-data' } });
      setSessionId(detectionResponse.data.session_id);
      setClips(normalizeClips(detectionResponse.data.clips || []));
    } catch (error) {
      console.error('Violence detection failed:', error);
      alert('Failed to process video for violence detection');
    } finally {
      setProcessing(false);
    }
  };

  const startGeminiVerification = async () => {
    if (!sessionId) return;
    setVerifying(true);
    setAgentMessages([]);
    const msgs = [
      { agent: 'violence', text: 'Evaluating violence indicators...', delay: 500 },
      { agent: 'injury', text: 'Assessing potential injuries...', delay: 1500 },
      { agent: 'intervention', text: 'Recommending intervention protocols...', delay: 2500 },
      { agent: 'violence', text: 'Cross-referencing event patterns...', delay: 3500 },
      { agent: 'injury', text: 'Medical priority estimation...', delay: 4500 },
      { agent: 'intervention', text: 'Compiling final report...', delay: 5500 }
    ];
    msgs.forEach(m => setTimeout(() => setAgentMessages(p => [...p, m]), m.delay));
    try {
      const response = await axios.post(`/api/gemini_verification/${sessionId}`);
      setResults(response.data);
      setAgentMessages([]);
    } catch (error) {
      console.error('Gemini verification failed:', error);
      alert('Failed to verify with Gemini AI');
    } finally { setVerifying(false); }
  };

  if (!showGrid && !selectedVideo) {
    return (
      <div className="detection-page">
        <div className="selection-screen">
          <div className="selection-content">
            <div className="selection-icon"><FaFistRaised /></div>
            <h2>Violence Detection</h2>
            <p>Select CCTV footage to analyze for assault/fight events.</p>
            <button className="primary-btn" onClick={handleShowGrid}><FaVideo /> Select Footage</button>
          </div>
        </div>
      </div>
    );
  }

  if (showGrid && !selectedVideo) {
    return (
      <div className="detection-page">
        <div className="video-selection-grid">
          <h2 className="grid-title">Select CCTV Footage for Violence Analysis</h2>
          <div className="grid-container">
            {cctvVideos.map((v) => (
              <div key={v.id} className="grid-video-card">
                <video className="grid-video" src={v.path} autoPlay loop muted />
                <div className="grid-video-overlay">
                  <span className="grid-video-name">{v.name}</span>
                  <button className="select-btn" onClick={() => handleVideoSelect(v)}>Analyze</button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="detection-page">
      <div className="processing-screen">
        <div className="split-container">
          <div className="left-panel">
            <div className="panel-header">
              <h3>Detected Clips</h3>
              {clips.length > 0 && <span className="clip-count">{clips.length} Clips Found</span>}
            </div>
            {processing && (
              <div className="loading-state">
                <div className="spinner"></div>
                <p>Processing Video with Dual YOLO...</p>
                <div className="progress-bar"><div className="progress-fill"></div></div>
              </div>
            )}
            {!processing && clips.length === 0 && (
              <div className="empty-state"><FaCheckCircle /><p>No Violence Detected</p></div>
            )}
            {!processing && clips.length > 0 && (
              <div className="clips-grid">
                {clips.map((clip, idx) => (
                  <div key={idx} className="clip-card">
                    <video className="clip-video" src={clip.play_url} controls />
                    <div className="clip-info">
                      <div>
                        <span className="clip-number">Clip {idx + 1}</span>
                        <span className="clip-time">{clip.timestamp}</span>
                      </div>
                      <div className="confidence-bar">
                        <div className="confidence-label"><span>Detection Confidence</span><span>{(clip.yolo_confidence * 100).toFixed(1)}%</span></div>
                        <div className="confidence-track"><div className="confidence-fill" style={{ width: `${clip.yolo_confidence * 100}%` }} /></div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
          <div className="right-panel">
            <div className="panel-header"><h3>AI Verification</h3>{results && (<span className="verified-count"><FaCheckCircle /> Verified</span>)}</div>
            {!verifying && !results && clips.length === 0 && (
              <div className="waiting-state"><FaShieldAlt /><p>Waiting for clips...</p></div>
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
                        <div className="node-content">Violence Detection</div>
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
                        <div className="node-content">Intervention Assessment</div>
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
                    {agentMessages.length === 0 && (<div className="status-message initializing"><div className="message-bubble">Initializing AI agents...</div></div>)}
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
                      <span className={`result-status ${result.is_violence ? 'accident' : 'safe'}`}>
                        {result.is_violence ? (<><FaExclamationTriangle /> VIOLENCE DETECTED</>) : (<><FaCheckCircle /> SAFE</>)}
                      </span>
                    </div>
                    {result.is_violence && result.SEVERITY !== undefined && (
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

export default ViolenceDetection;
