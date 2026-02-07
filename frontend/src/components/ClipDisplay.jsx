import React from 'react';

const ClipDisplay = ({ clip, index, detectionType }) => {
  if (!clip) return null;
  const src = `/api${clip.clip_url || clip.url || ''}`;

  return (
    <div className="clip-card" style={{ marginBottom: 16 }}>
      <div className="clip-header">
        <strong>Clip {index + 1}</strong>
        <span style={{ marginLeft: 8, color: '#666' }}>
          {detectionType} • {clip.timestamp?.toFixed ? clip.timestamp.toFixed(2) : clip.timestamp}s
        </span>
      </div>
      <video
        src={src}
        controls
        preload="metadata"
        style={{ width: '100%', maxWidth: 480, borderRadius: 8 }}
      />
    </div>
  );
};

export default ClipDisplay;
