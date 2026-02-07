// Mumbai Crime Data Generator for Analysis
export const generateCrimeData = () => {
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const crimeTypes = ['Accident', 'Weapon', 'Explosion', 'Violence', 'Theft', 'Vandalism', 'Cybercrime', 'Narcotics'];

  // Mumbai areas - major localities and police jurisdictions
  const areas = [
    'Andheri (W)', 'Bandra', 'Borivali', 'Colaba', 'Dadar', 'Goregaon',
    'Juhu', 'Kurla', 'Malad', 'Marine Drive', 'Navi Mumbai', 'Powai',
    'Santacruz', 'Thane', 'Vile Parle', 'Worli', 'Kandivali', 'Mulund'
  ];
  const hours = Array.from({ length: 24 }, (_, i) => `${i.toString().padStart(2, '0')}:00`);

  // Monthly crime trends (last 12 months)
  const monthlyTrends = months.map((month) => ({
    month,
    Accident: Math.floor(Math.random() * 50 + 30),
    Weapon: Math.floor(Math.random() * 30 + 10),
    Explosion: Math.floor(Math.random() * 15 + 5),
    Violence: Math.floor(Math.random() * 40 + 20),
    Theft: Math.floor(Math.random() * 60 + 40),
    Vandalism: Math.floor(Math.random() * 25 + 10),
    Cybercrime: Math.floor(Math.random() * 45 + 15),
    Narcotics: Math.floor(Math.random() * 20 + 5),
  })).map(item => ({
    ...item,
    total: Object.values(item).reduce((a, b) => typeof b === 'number' ? a + b : a, 0)
  }));

  // Crime distribution by type
  const crimeDistribution = crimeTypes.map(type => ({
    name: type,
    value: Math.floor(Math.random() * 200 + 100),
    color: getColorForCrimeType(type)
  }));

  // Hourly crime patterns
  const hourlyPatterns = hours.map(hour => ({
    hour,
    incidents: Math.floor(Math.random() * 30 + 5 + (parseInt(hour) >= 18 && parseInt(hour) <= 23 ? 20 : 0))
  }));

  // Crime by area - Top 10 Mumbai areas by incidents
  const topAreas = areas.slice(0, 10);
  const areaStats = topAreas.map(area => ({
    area,
    total: Math.floor(Math.random() * 300 + 150),
    violent: Math.floor(Math.random() * 80 + 40),
    nonViolent: Math.floor(Math.random() * 220 + 110),
    resolved: Math.floor(Math.random() * 200 + 100)
  }));

  // Weekly comparison (last 4 weeks)
  const weeklyComparison = Array.from({ length: 4 }, (_, i) => ({
    week: `Week ${i + 1}`,
    incidents: Math.floor(Math.random() * 150 + 100),
    resolved: Math.floor(Math.random() * 120 + 80),
    pending: Math.floor(Math.random() * 30 + 10)
  }));

  // Response time data
  const responseTimeData = crimeTypes.map(type => ({
    type,
    avgTime: (Math.random() * 15 + 3).toFixed(1),
    minTime: (Math.random() * 2 + 1).toFixed(1),
    maxTime: (Math.random() * 25 + 15).toFixed(1)
  }));

  // Day of week patterns
  const dayOfWeek = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map(day => ({
    day,
    incidents: Math.floor(Math.random() * 100 + 50 + (day === 'Fri' || day === 'Sat' ? 30 : 0))
  }));

  // Severity distribution
  const severityData = [
    { severity: 'Critical', count: Math.floor(Math.random() * 30 + 10), color: '#ef4444' },
    { severity: 'High', count: Math.floor(Math.random() * 60 + 30), color: '#f59e0b' },
    { severity: 'Medium', count: Math.floor(Math.random() * 100 + 50), color: '#eab308' },
    { severity: 'Low', count: Math.floor(Math.random() * 150 + 80), color: '#10b981' }
  ];

  // Detection accuracy stats
  const accuracyStats = {
    overall: 96.2,
    byType: crimeTypes.map(type => ({
      type,
      accuracy: (Math.random() * 5 + 92).toFixed(1)
    }))
  };

  // Mumbai crime hotspots with real coordinates
  const mumbaiHotspots = [
    { name: 'Andheri (W)', lat: 19.1136, lng: 72.8697 },
    { name: 'Bandra', lat: 19.0596, lng: 72.8295 },
    { name: 'Borivali', lat: 19.2305, lng: 72.8567 },
    { name: 'Colaba', lat: 18.9067, lng: 72.8147 },
    { name: 'Dadar', lat: 19.0176, lng: 72.8477 },
    { name: 'Goregaon', lat: 19.1550, lng: 72.8497 },
    { name: 'Juhu', lat: 19.1075, lng: 72.8263 },
    { name: 'Kurla', lat: 19.0728, lng: 72.8826 },
    { name: 'Malad', lat: 19.1865, lng: 72.8488 },
    { name: 'Marine Drive', lat: 18.9432, lng: 72.8239 },
    { name: 'Powai', lat: 19.1176, lng: 72.9060 },
    { name: 'Santacruz', lat: 19.0825, lng: 72.8417 },
    { name: 'Thane', lat: 19.2183, lng: 72.9781 },
    { name: 'Vile Parle', lat: 19.1076, lng: 72.8405 },
    { name: 'Worli', lat: 19.0137, lng: 72.8181 },
    { name: 'Lower Parel', lat: 18.9969, lng: 72.8269 }
  ];

  const hotspots = mumbaiHotspots.map((spot, index) => ({
    id: index + 1,
    location: spot.name,
    lat: spot.lat,
    lng: spot.lng,
    incidents: Math.floor(Math.random() * 80 + 30),
    risk: index < 3 ? 'High' : index < 6 ? 'Medium' : 'Low',
    policeStation: `${spot.name} Police Station`
  }));

  // Crime by location data for map
  const crimeByLocation = mumbaiHotspots.map((spot, index) => ({
    location: spot.name,
    lat: spot.lat,
    lng: spot.lng,
    incidents: Math.floor(Math.random() * 120 + 40),
    lastIncident: `${Math.floor(Math.random() * 24)} hours ago`
  }));

  // Government Data / FIR Logs
  const firLogs = Array.from({ length: 15 }, (_, i) => ({
    id: `FIR-${2024000 + i}`,
    date: new Date(Date.now() - Math.floor(Math.random() * 1000000000)).toLocaleDateString(),
    station: areas[Math.floor(Math.random() * areas.length)] + " PS",
    section: `IPC ${Math.floor(Math.random() * 300 + 100)}`,
    type: crimeTypes[Math.floor(Math.random() * crimeTypes.length)],
    status: ['Registered', 'Investigation', 'Charge Sheet', 'Closed'][Math.floor(Math.random() * 4)]
  }));

  return {
    monthlyTrends,
    crimeDistribution,
    hourlyPatterns,
    areaStats,
    weeklyComparison,
    responseTimeData,
    dayOfWeek,
    severityData,
    accuracyStats,
    hotspots,
    crimeByLocation,
    firLogs,
    summary: {
      totalIncidents: crimeDistribution.reduce((sum, item) => sum + item.value, 0),
      activeAlerts: Math.floor(Math.random() * 20 + 5),
      resolvedToday: Math.floor(Math.random() * 50 + 30),
      averageResponseTime: (Math.random() * 10 + 5).toFixed(1),
      detectionAccuracy: accuracyStats.overall
    }
  };
};

const getColorForCrimeType = (type) => {
  const colors = {
    'Accident': '#3b82f6',
    'Weapon': '#ef4444',
    'Explosion': '#f97316',
    'Violence': '#dc2626',
    'Theft': '#8b5cf6',
    'Vandalism': '#ec4899',
    'Cybercrime': '#14b8a6',
    'Narcotics': '#6366f1'
  };
  return colors[type] || '#6b7280';
};

// Real-time updates simulation - Mumbai locations
export const generateRealTimeUpdate = () => {
  const crimeTypes = ['Accident', 'Weapon', 'Explosion', 'Violence', 'Theft', 'Vandalism', 'Cybercrime'];
  const mumbaiAreas = [
    'Andheri (W)', 'Bandra', 'Borivali', 'Colaba', 'Dadar', 'Goregaon',
    'Juhu', 'Kurla', 'Malad', 'Marine Drive', 'Navi Mumbai', 'Powai',
    'Santacruz', 'Thane', 'Vile Parle', 'Worli', 'Lower Parel', 'Mahim'
  ];
  const landmarks = [
    'Western Express Highway', 'Eastern Freeway', 'Bandra-Worli Sea Link',
    'Airport Road', 'SV Road', 'LBS Marg', 'Linking Road', 'Hill Road',
    'Station Road', 'Market Area', 'Residential Complex', 'Shopping Mall'
  ];

  const area = mumbaiAreas[Math.floor(Math.random() * mumbaiAreas.length)];
  const landmark = landmarks[Math.floor(Math.random() * landmarks.length)];

  return {
    id: Date.now(),
    type: crimeTypes[Math.floor(Math.random() * crimeTypes.length)],
    location: `${area}, ${landmark}`,
    area: area,
    severity: ['Critical', 'High', 'Medium', 'Low'][Math.floor(Math.random() * 4)],
    timestamp: new Date().toISOString(),
    status: 'Active',
    responders: Math.floor(Math.random() * 3 + 1),
    eta: `${Math.floor(Math.random() * 10 + 2)} min`
  };
};

// Breaking News / Ticker Data
export const getBreakingNews = () => [
  "⚠️ High Alert: Heavy traffic reported on Western Express Highway due to vehicle breakdown.",
  "🚨 Wanted suspect spotted in Andheri East. All units on high alert.",
  "📢 Mumbai Police Advisory: Cybercrime reporting portal maintenance scheduled for tonight 2 AM - 4 AM.",
  "🚓 Successful Operation: Crime Branch Unit 9 recovers stolen assets worth ₹2 Cr.",
  "🌧️ Weather Alert: Moderate to heavy rains expected in South Mumbai. Drive safely.",
  "🛑 Traffic Update: Diversion at Sion Circle due to ongoing metro construction.",
  "👮 Recruitment Drive: Mumbai Police constable recruitment physical tests begin next week."
];