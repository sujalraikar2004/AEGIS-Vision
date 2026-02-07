import React, { useState, useEffect } from 'react';
import '../styles/DetectionPage.css';
import ClipDisplay from '../components/ClipDisplay';
import GeminiVerification from '../components/GeminiVerification';

const ViolenceDetection = () => {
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

      const response = await fetch('/api/violence_detection', {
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
        setError('No violence detected in the video');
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
      { name: 'Violence Assessor', color: '#FF6B6B', status: 'active' },
      { name: 'Injury Evaluator', color: '#4ECDC4', status: 'idle' },
      { name: 'Intervention Coordinator', color: '#FFD93D', status: 'idle' },
    ]);

    try {
      const response = await fetch('/api/gemini_verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          detection_type: 'violence',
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
        <h1>⚠️ Violence Detection</h1>
        <p>Upload a video to detect violence and assess intervention needs</p>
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
              <p>Analyzing video for violence...</p>
            </div>
          )}

          {detectionStarted && clips.length > 0 && (
            <div className="clips-section">
              <h2>Detected Violence Clips ({clips.length})</h2>
              <div className="clips-grid">
                {clips.map((clip, index) => (
                  <ClipDisplay
                    key={index}
                    clip={clip}
                    index={index}
                    detectionType="violence"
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
                  className="message-bubble violence-assessor"
                  style={{ animationDelay: '0.2s' }}
                >
                  Evaluating severity and type of violence detected...
                </div>
                <div
                  className="message-bubble injury-evaluator"
                  style={{ animationDelay: '1.2s' }}
                >
                  Assessing potential injuries and medical needs...
                </div>
                <div
                  className="message-bubble intervention-coordinator"
                  style={{ animationDelay: '2.2s' }}
                >
                  Recommending appropriate intervention protocols...
                </div>
              </div>
            </div>
          )}

          {showGeminiResults && geminiResults && (
            <GeminiVerification results={geminiResults} detectionType="violence" />
          )}
        </div>
      </div>
    </div>
  );
};

export default ViolenceDetection;
