import React, { useState, useEffect } from 'react';
import '../styles/DetectionPage.css';
import ClipDisplay from '../components/ClipDisplay';
import GeminiVerification from '../components/GeminiVerification';

const ExplosionDetection = () => {
  const [video, setVideo] = useState(null);
  const [clips, setClips] = useState([]);
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [error, setError] = useState('');
  const [detectionStarted, setDetectionStarted] = useState(false);
  const [showGeminiResults, setShowGeminiResults] = useState(false);
  const [geminiResults, setGeminiResults] = useState(null);
  const [geminiLoading, setGeminiLoading] = useState(false);
  const [agents, setAgents] = useState([]);

  // Auto-trigger Gemini after clips are visible
  useEffect(() => {
    if (clips.length > 0 && sessionId && !showGeminiResults) {
      const timer = setTimeout(() => {
        startGeminiVerification();
      }, 500);
      return () => clearTimeout(timer);
    }
  }, [clips, sessionId]);

  const handleVideoSelect = async (e) => {
    const file = e.target.files[0];
    if (file) {
      setVideo(file);
      setError('');
      setClips([]);
      setGeminiResults(null);
      setDetectionStarted(true);
      await processVideo(file);
    }
  };

  const processVideo = async (videoFile) => {
    setLoading(true);
    setError('');

    try {
      const formData = new FormData();
      formData.append('video', videoFile);

      const response = await fetch('/api/explosion_detection', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Detection failed with status ${response.status}`);
      }

      const data = await response.json();
      setSessionId(data.session_id);
      setClips(data.clips || []);

      if (!data.clips || data.clips.length === 0) {
        setError('No explosions detected in the video');
      }
    } catch (err) {
      setError(err.message || 'Error processing video');
      setDetectionStarted(false);
    } finally {
      setLoading(false);
    }
  };

  const startGeminiVerification = async () => {
    if (!sessionId || clips.length === 0) return;

    setGeminiLoading(true);
    setAgents([
      { name: 'Blast Analyzer', color: '#FF6B6B', status: 'active' },
      { name: 'Impact Assessor', color: '#4ECDC4', status: 'idle' },
      { name: 'Environmental Evaluator', color: '#FFD93D', status: 'idle' },
    ]);

    try {
      const response = await fetch('/api/gemini_verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          detection_type: 'explosion',
          clips,
        }),
      });

      if (!response.ok) {
        throw new Error('Gemini verification failed');
      }

      const data = await response.json();
      setGeminiResults(data);
      setShowGeminiResults(true);
    } catch (err) {
      setError('Gemini verification failed: ' + err.message);
    } finally {
      setGeminiLoading(false);
    }
  };

  return (
    <div className="detection-container">
      <div className="detection-header">
        <h1>🔥 Explosion Detection</h1>
        <p>Upload a video to detect explosions and analyze blast impacts</p>
      </div>

      <div className="detection-content">
        <div className="upload-section">
          <div className="upload-box">
            <input
              type="file"
              accept="video/*"
              onChange={handleVideoSelect}
              className="video-input"
              id="video-input"
            />
            <label htmlFor="video-input" className="upload-label">
              <span>📹 Select Video</span>
            </label>
          </div>

          {error && <div className="error-message">{error}</div>}

          {loading && (
            <div className="loading-section">
              <div className="spinner"></div>
              <p>Analyzing video for explosions...</p>
            </div>
          )}

          {detectionStarted && clips.length > 0 && (
            <div className="clips-section">
              <h2>Detected Explosion Clips ({clips.length})</h2>
              <div className="clips-grid">
                {clips.map((clip, index) => (
                  <ClipDisplay
                    key={index}
                    clip={clip}
                    index={index}
                    detectionType="explosion"
                  />
                ))}
              </div>
            </div>
          )}

          {geminiLoading && (
            <div className="gemini-loading-section">
              <h2>Analysis in Progress</h2>
              <div className="agent-conversation">
                {agents.map((agent, idx) => (
                  <div
                    key={idx}
                    className={`agent-card ${
                      agent.status === 'active' ? 'active-agent' : ''
                    }`}
                  >
                    <div
                      className="agent-icon"
                      style={{
                        borderColor: agent.color,
                        animation:
                          agent.status === 'active' ? 'agentPulse 0.6s' : 'none',
                      }}
                    >
                      <div
                        style={{
                          width: '100%',
                          height: '100%',
                          borderRadius: '50%',
                          backgroundColor: agent.color,
                          opacity: 0.3,
                        }}
                      ></div>
                    </div>
                    <div className="agent-info">
                      <h3>{agent.name}</h3>
                      <p>Analyzing...</p>
                    </div>
                  </div>
                ))}
              </div>

              <div className="conversation-feed">
                <div
                  className="message-bubble blast-analyzer"
                  style={{ animationDelay: '0.2s' }}
                >
                  Scanning for blast signatures and explosive patterns...
                </div>
                <div
                  className="message-bubble impact-assessor"
                  style={{ animationDelay: '1.2s' }}
                >
                  Evaluating blast radius and impact zones...
                </div>
                <div
                  className="message-bubble environmental-evaluator"
                  style={{ animationDelay: '2.2s' }}
                >
                  Assessing environmental hazards and risk factors...
                </div>
              </div>
            </div>
          )}

          {showGeminiResults && geminiResults && (
            <GeminiVerification results={geminiResults} detectionType="explosion" />
          )}
        </div>
      </div>
    </div>
  );
};

export default ExplosionDetection;
