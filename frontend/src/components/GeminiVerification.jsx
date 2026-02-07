import React from 'react';

const GeminiVerification = ({ results, detectionType }) => {
  if (!results) return null;

  const list = Array.isArray(results.results) ? results.results : [];
  const title = {
    accident: 'Accident Verification',
    weapon: 'Weapon Verification',
    explosion: 'Explosion Verification',
    violence: 'Violence Verification',
  }[detectionType] || 'Verification Results';

  return (
    <div className="verification-panel" style={{ marginTop: 24 }}>
      <h2>{title}</h2>
      <p>
        Verified {results.verified_count ?? list.filter(r => r.verification_status === 'completed').length} / {results.total_clips ?? list.length}
      </p>
      <div className="verification-list">
        {list.map((item, idx) => (
          <div key={idx} className="verification-item" style={{ padding: 12, border: '1px solid #eee', borderRadius: 8, marginBottom: 12 }}>
            <div style={{ marginBottom: 8 }}>
              <strong>Clip {item.clip_number}</strong> — {item.filename}
            </div>
            <div style={{ fontSize: 14, color: '#444' }}>
              {item.DESCRIPTION || item.verification_error || 'No description'}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default GeminiVerification;
