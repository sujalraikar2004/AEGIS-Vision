import React, { useState, useEffect } from 'react';
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, AreaChart, Area,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell, RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis
} from 'recharts';
import {
  FaChartLine, FaMapMarkerAlt, FaClock, FaShieldAlt, FaExclamationTriangle,
  FaCheckCircle, FaFire, FaBolt, FaChartBar, FaTachometerAlt, FaBullhorn, FaFileAlt, FaSearch
} from 'react-icons/fa';
import { MapContainer, TileLayer, CircleMarker, Popup, Marker } from 'react-leaflet';
import L from 'leaflet';
import { generateCrimeData, generateRealTimeUpdate, getBreakingNews } from '../utils/crimeData';
import './CrimeAnalysis.css';
import 'leaflet/dist/leaflet.css';

// Fix Leaflet default marker icon issue
delete (L.Icon.Default.prototype)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

function CrimeAnalysis() {
  const [data, setData] = useState(null);
  const [realtimeUpdates, setRealtimeUpdates] = useState([]);
  const [selectedPeriod, setSelectedPeriod] = useState('month');
  const [animateCards, setAnimateCards] = useState(false);
  const [breakingNews, setBreakingNews] = useState([]);

  useEffect(() => {
    // Load initial data
    setData(generateCrimeData());
    setBreakingNews(getBreakingNews());
    setAnimateCards(true);

    // Simulate real-time updates
    const interval = setInterval(() => {
      const newUpdate = generateRealTimeUpdate();
      setRealtimeUpdates(prev => [newUpdate, ...prev].slice(0, 10));
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  if (!data) {
    return (
      <div className="analysis-loading">
        <div className="loading-spinner"></div>
        <p>Loading Crime Analysis Dashboard...</p>
      </div>
    );
  }

  const COLORS = ['#3b82f6', '#ef4444', '#f97316', '#dc2626', '#8b5cf6', '#ec4899', '#14b8a6', '#6366f1'];

  return (
    <div className="crime-analysis-page">
      {/* Breaking News Ticker */}
      <div className="news-ticker-container">
        <div className="ticker-label">
          <FaBullhorn /> BREAKING NEWS
        </div>
        <div className="ticker-content">
          <div className="ticker-track">
            {breakingNews.map((news, index) => (
              <span key={index} className="ticker-item">{news} • </span>
            ))}
            {/* Duplicate for seamless loop */}
            {breakingNews.map((news, index) => (
              <span key={`dup-${index}`} className="ticker-item">{news} • </span>
            ))}
          </div>
        </div>
      </div>

      {/* Header Section */}
      <div className="analysis-header">
        <div className="header-content">
          <div className="header-icon">
            <FaChartLine />
          </div>
          <div>
            <h1>Mumbai Police - Crime Analytics Dashboard</h1>
            <p>🔴 Live monitoring across 16 zones • Real-time AI-powered crime detection</p>
          </div>
        </div>
        <div className="header-controls">
          <div className="location-badge">
            <FaMapMarkerAlt />
            <span>Mumbai Metropolitan Region</span>
          </div>
          <select
            value={selectedPeriod}
            onChange={(e) => setSelectedPeriod(e.target.value)}
            className="period-selector"
          >
            <option value="week">Last Week</option>
            <option value="month">Last Month</option>
            <option value="quarter">Last Quarter</option>
            <option value="year">Last Year</option>
          </select>
        </div>
      </div>

      {/* Summary Cards */}
      <div className={`stats-grid ${animateCards ? 'animate-in' : ''}`}>
        <div className="stat-card card-blue">
          <div className="stat-icon">
            <FaExclamationTriangle />
          </div>
          <div className="stat-content">
            <span className="stat-label">Total Incidents</span>
            <span className="stat-value">{data.summary.totalIncidents.toLocaleString()}</span>
            <span className="stat-trend positive">↑ 12% from last period</span>
          </div>
        </div>

        <div className="stat-card card-red">
          <div className="stat-icon">
            <FaFire />
          </div>
          <div className="stat-content">
            <span className="stat-label">Active Alerts</span>
            <span className="stat-value">{data.summary.activeAlerts}</span>
            <span className="stat-trend negative">Requires attention</span>
          </div>
        </div>

        <div className="stat-card card-green">
          <div className="stat-icon">
            <FaCheckCircle />
          </div>
          <div className="stat-content">
            <span className="stat-label">Resolved Today</span>
            <span className="stat-value">{data.summary.resolvedToday}</span>
            <span className="stat-trend positive">↑ 8% efficiency</span>
          </div>
        </div>

        <div className="stat-card card-purple">
          <div className="stat-icon">
            <FaClock />
          </div>
          <div className="stat-content">
            <span className="stat-label">Avg Response Time</span>
            <span className="stat-value">{data.summary.averageResponseTime} min</span>
            <span className="stat-trend positive">↓ 15% faster</span>
          </div>
        </div>

        <div className="stat-card card-orange">
          <div className="stat-icon">
            <FaTachometerAlt />
          </div>
          <div className="stat-content">
            <span className="stat-label">Detection Accuracy</span>
            <span className="stat-value">{data.summary.detectionAccuracy}%</span>
            <span className="stat-trend positive">AI-powered</span>
          </div>
        </div>
      </div>

      {/* Main Layout Grid */}
      <div className="dashboard-grid">

        {/* Left Column - Charts */}
        <div className="charts-column">
          {/* Monthly Trends */}
          <div className="chart-card large">
            <div className="chart-header">
              <h3><FaChartLine /> Monthly Crime Trends</h3>
              <span className="chart-subtitle">Incidents by category over time</span>
            </div>
            <ResponsiveContainer width="100%" height={350}>
              <AreaChart data={data.monthlyTrends}>
                <defs>
                  <linearGradient id="colorAccident" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.8} />
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="colorWeapon" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#ef4444" stopOpacity={0.8} />
                    <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="colorViolence" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#dc2626" stopOpacity={0.8} />
                    <stop offset="95%" stopColor="#dc2626" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#ffffff15" />
                <XAxis dataKey="month" stroke="#888" />
                <YAxis stroke="#888" />
                <Tooltip
                  contentStyle={{
                    background: 'rgba(26, 29, 46, 0.95)',
                    border: '1px solid rgba(255,255,255,0.1)',
                    borderRadius: '10px'
                  }}
                />
                <Legend />
                <Area type="monotone" dataKey="Accident" stroke="#3b82f6" fillOpacity={1} fill="url(#colorAccident)" />
                <Area type="monotone" dataKey="Weapon" stroke="#ef4444" fillOpacity={1} fill="url(#colorWeapon)" />
                <Area type="monotone" dataKey="Violence" stroke="#dc2626" fillOpacity={1} fill="url(#colorViolence)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          <div className="charts-row">
            {/* Crime Distribution Pie */}
            <div className="chart-card medium">
              <div className="chart-header">
                <h3><FaChartBar /> Crime Distribution</h3>
                <span className="chart-subtitle">Mumbai Metropolitan Region</span>
              </div>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={data.crimeDistribution}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    outerRadius={100}
                    fill="#8884d8"
                    dataKey="value"
                    animationBegin={0}
                    animationDuration={800}
                  >
                    {data.crimeDistribution.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      background: 'rgba(26, 29, 46, 0.95)',
                      border: '1px solid rgba(255,255,255,0.1)',
                      borderRadius: '10px'
                    }}
                  />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>

            {/* Hourly Patterns */}
            <div className="chart-card medium">
              <div className="chart-header">
                <h3><FaClock /> 24-Hour Pattern</h3>
                <span className="chart-subtitle">Peak hours analysis</span>
              </div>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={data.hourlyPatterns}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#ffffff15" />
                  <XAxis dataKey="hour" stroke="#888" fontSize={10} interval={2} />
                  <YAxis stroke="#888" />
                  <Tooltip
                    contentStyle={{
                      background: 'rgba(26, 29, 46, 0.95)',
                      border: '1px solid rgba(255,255,255,0.1)',
                      borderRadius: '10px'
                    }}
                  />
                  <Bar dataKey="incidents" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Area Statistics */}
          <div className="chart-card full">
            <div className="chart-header">
              <h3><FaMapMarkerAlt /> Zone Statistics</h3>
              <span className="chart-subtitle">Top areas by incident frequency</span>
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={data.areaStats} layout="vertical" margin={{ left: 40 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#ffffff15" />
                <XAxis type="number" stroke="#888" />
                <YAxis dataKey="area" type="category" stroke="#888" width={100} />
                <Tooltip
                  contentStyle={{
                    background: 'rgba(26, 29, 46, 0.95)',
                    border: '1px solid rgba(255,255,255,0.1)',
                    borderRadius: '10px'
                  }}
                />
                <Legend />
                <Bar dataKey="violent" stackId="a" fill="#ef4444" radius={[0, 4, 4, 0]} />
                <Bar dataKey="nonViolent" stackId="a" fill="#3b82f6" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Right Column - Feed & Analytics */}
        <div className="feed-column">

          {/* Real-time Updates Feed */}
          <div className="realtime-section">
            <div className="realtime-header">
              <h3>
                <FaBolt /> Live Incident Feed
                <span className="live-badge">LIVE</span>
              </h3>
              <div className="feed-stats">
                <span className="pulse-indicator"></span>
              </div>
            </div>
            <div className="updates-feed custom-scrollbar">
              {realtimeUpdates.length === 0 && (
                <div className="no-updates">
                  <FaCheckCircle />
                  <p>No active incidents</p>
                  <span>Monitoring active...</span>
                </div>
              )}
              {realtimeUpdates.map((update, index) => (
                <div key={update.id} className="update-item" style={{ animationDelay: `${index * 0.05}s` }}>
                  <div className={`update-icon severity-${update.severity.toLowerCase()}`}>
                    <FaExclamationTriangle />
                  </div>
                  <div className="update-content">
                    <div className="update-type">{update.type}</div>
                    <div className="update-location">📍 {update.location}</div>
                    <div className="update-details">
                      <span className="update-time">
                        {new Date(update.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </span>
                      {update.eta && (
                        <span className="update-eta">
                          ⚡ {update.eta}
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Severity Analysis */}
          <div className="chart-card">
            <div className="chart-header">
              <h3><FaShieldAlt /> Threat Levels</h3>
            </div>
            <div className="severity-bars">
              {data.severityData.map((item, index) => (
                <div key={index} className="severity-item">
                  <div className="severity-label">
                    <span>{item.severity}</span>
                    <span className="severity-count">{item.count}</span>
                  </div>
                  <div className="severity-bar-track">
                    <div
                      className="severity-bar-fill"
                      style={{
                        width: `${(item.count / Math.max(...data.severityData.map(d => d.count))) * 100}%`,
                        background: item.color
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* AI Accuracy */}
          <div className="accuracy-section">
            <div className="accuracy-header">
              <h3><FaTachometerAlt /> AI Performance</h3>
            </div>
            <div className="accuracy-meter-large">
              <svg viewBox="0 0 100 100">
                <circle cx="50" cy="50" r="45" fill="none" stroke="#ffffff15" strokeWidth="8" />
                <circle
                  cx="50"
                  cy="50"
                  r="45"
                  fill="none"
                  stroke="#10b981"
                  strokeWidth="8"
                  strokeDasharray={`${(data.accuracyStats.overall / 100) * 283} 283`}
                  strokeLinecap="round"
                  transform="rotate(-90 50 50)"
                />
                <text x="50" y="45" textAnchor="middle" fill="#fff" fontSize="18" fontWeight="bold">
                  {data.accuracyStats.overall}%
                </text>
                <text x="50" y="65" textAnchor="middle" fill="#888" fontSize="8">
                  ACCURACY
                </text>
              </svg>
            </div>
          </div>

        </div>
      </div>

      {/* Analytical Data Table Section */}
      <div className="data-table-section">
        <div className="chart-header">
          <h3><FaFileAlt /> Recent FIR Logs & Government Bulletins</h3>
          <div className="table-controls">
            <button className="btn-icon"><FaSearch /></button>
            <button className="btn-filter">Filter</button>
            <button className="btn-export">Export CSV</button>
          </div>
        </div>
        <div className="table-container custom-scrollbar">
          <table className="analytical-table">
            <thead>
              <tr>
                <th>FIR ID</th>
                <th>Date</th>
                <th>Station</th>
                <th>Type</th>
                <th>Section</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {data.firLogs.map((log, index) => (
                <tr key={index}>
                  <td className="font-mono">{log.id}</td>
                  <td>{log.date}</td>
                  <td>{log.station}</td>
                  <td>
                    <span className={`badge badge-${log.type.toLowerCase()}`}>{log.type}</span>
                  </td>
                  <td>{log.section}</td>
                  <td>
                    <span className={`status-pill status-${log.status.toLowerCase().replace(' ', '-')}`}>
                      {log.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Crime Hotspot Map Section */}
      <div className="map-section">
        <div className="chart-header">
          <h3><FaMapMarkerAlt /> Crime Hotspot Intelligence Map</h3>
          <p className="map-subtitle">Real-time incident locations and risk zone analysis</p>
        </div>
        <div className="map-container">
          <MapContainer
            center={[19.0760, 72.8777]}
            zoom={12}
            style={{ height: '600px', width: '100%', borderRadius: '12px' }}
          >
            <TileLayer
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            />

            {/* Crime hotspots based on data */}
            {data.crimeByLocation && data.crimeByLocation.map((location, index) => {
              const baseCoords = [19.0760, 72.8777];
              const lat = baseCoords[0] + (Math.random() - 0.5) * 0.1;
              const lng = baseCoords[1] + (Math.random() - 0.5) * 0.1;
              
              // Determine color based on incident count
              const getColor = (count) => {
                if (count > 80) return '#ef4444'; // Red - High risk
                if (count > 50) return '#f97316'; // Orange - Medium risk
                return '#3b82f6'; // Blue - Low risk
              };
              
              const getRisk = (count) => {
                if (count > 80) return 'High Risk';
                if (count > 50) return 'Medium Risk';
                return 'Low Risk';
              };

              return (
                <CircleMarker
                  key={index}
                  center={[lat, lng]}
                  radius={Math.max(10, location.incidents / 5)}
                  fillColor={getColor(location.incidents)}
                  fillOpacity={0.6}
                  color={getColor(location.incidents)}
                  weight={2}
                >
                  <Popup>
                    <div style={{ padding: '8px', minWidth: '200px' }}>
                      <div style={{ 
                        display: 'flex', 
                        alignItems: 'center', 
                        gap: '8px', 
                        marginBottom: '8px',
                        fontWeight: 'bold'
                      }}>
                        <div
                          style={{
                            width: '12px',
                            height: '12px',
                            borderRadius: '50%',
                            backgroundColor: getColor(location.incidents)
                          }}
                        />
                        <span>{getRisk(location.incidents)}</span>
                      </div>
                      <div style={{ fontSize: '14px', lineHeight: '1.6' }}>
                        <p><strong>Zone:</strong> {location.location}</p>
                        <p><strong>Incidents:</strong> {location.incidents}</p>
                        <p><strong>Last 24hrs:</strong> {Math.floor(Math.random() * 15) + 1} incidents</p>
                      </div>
                    </div>
                  </Popup>
                </CircleMarker>
              );
            })}

            {/* Central marker for Mumbai Police HQ */}
            <Marker position={[19.0760, 72.8777]}>
              <Popup>
                <div style={{ textAlign: 'center', padding: '4px' }}>
                  <strong>Mumbai Police Headquarters</strong>
                  <p style={{ fontSize: '12px', margin: '4px 0 0 0' }}>Central Command</p>
                </div>
              </Popup>
            </Marker>
          </MapContainer>
        </div>

        <div className="map-legend">
          <div className="legend-title">Legend</div>
          <div className="legend-items">
            <div className="legend-item">
              <div className="legend-dot" style={{ backgroundColor: '#ef4444' }}></div>
              <span>High Risk Zone (80+ incidents)</span>
            </div>
            <div className="legend-item">
              <div className="legend-dot" style={{ backgroundColor: '#f97316' }}></div>
              <span>Medium Risk Zone (50-80 incidents)</span>
            </div>
            <div className="legend-item">
              <div className="legend-dot" style={{ backgroundColor: '#3b82f6' }}></div>
              <span>Low Risk Zone (&lt;50 incidents)</span>
            </div>
          </div>
        </div>
      </div>

    </div>
  );
}

export default CrimeAnalysis;