# 🚔 Police Control Panel - AEGIS VISION

<div align="center">

**AI-Powered CCTV Incident Triage System**

*Transform raw surveillance footage into actionable intelligence in real-time*

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[Features](#-features) • [Quick Start](#-quick-start) • [API Docs](#-api-endpoints) • [Demo](#-testing) • [Deploy](#-production-deployment)

</div>

---

AI-powered CCTV incident triage system that transforms raw surveillance footage into actionable intelligence in real-time. Detect accidents, weapons, explosions, and violence with automated clip extraction, AI verification, and crime analytics.

## 🚨 Features

### Multi-Incident Detection
- 🚗 **Accident Detection** - Vehicle crashes using EfficientNet-B0 CNN
- 🔫 **Weapon Detection** - Guns, knives, and dangerous weapons using YOLO
- 💥 **Explosion Detection** - Blasts and detonations using YOLO
- 👊 **Violence Detection** - Fights and assaults using dual YOLO models (fight + pose)

### AI-Powered Intelligence
- 🤖 **Gemini AI Verification** - Automated incident description and severity scoring
- 📊 **Confidence Scoring** - Frame-by-frame analysis with detection confidence
- 🎬 **Smart Clip Extraction** - Automatic 10-15 second clips around incidents
- 💾 **Intelligent Caching** - Optimized for repeated analysis of test footage

### Operations Dashboard
- 📈 **Crime Analytics** - Real-time statistics, trends, and insights
- 🗺️ **Hotspot Mapping** - Geographic visualization of incident distribution
- 📹 **Multi-Camera Grid** - Surveillance feed monitoring
- 🌓 **Light/Dark Theme** - Customizable interface for 24/7 operations
- 🔗 **RESTful API** - Production-ready FastAPI backend

## 📁 Project Structure

```
Police-Control-Panel/
├── Accident_Detection/              # Backend API
│   ├── app.py                       # Main FastAPI application
│   ├── config.py                    # Configuration settings
│   ├── requirements.txt             # Python dependencies
│   ├── models/
│   │   ├── __init__.py
│   │   ├── accident_model.py        # CNN model definition
│   │   ├── accident_detector_final.pth
│   │   ├── weapon_model.pt          # YOLO weapon model
│   │   ├── explosion_model.pt       # YOLO explosion model
│   │   ├── violence_fight_model.pt  # YOLO fight detection
│   │   └── violence_pose_model.pt   # YOLO pose estimation
│   ├── services/
│   │   ├── __init__.py
│   │   ├── video_processor.py       # Video processing & clip extraction
│   │   ├── gemini_verifier.py       # Gemini AI verification
│   │   ├── cache_manager.py         # Intelligent caching system
│   │   ├── weapon_detector.py       # Weapon detection service
│   │   ├── explosion_detector.py    # Explosion detection service
│   │   └── violence_detector.py     # Violence detection service
│   ├── utils/
│   │   ├── __init__.py
│   │   └── helpers.py               # Helper functions
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── accident.py              # Accident detection routes
│   │   ├── weapon.py                # Weapon detection routes
│   │   ├── explosion.py             # Explosion detection routes
│   │   └── violence.py              # Violence detection routes
│   └── storage/
│       ├── temp/                    # Temporary video files
│       ├── clips/                   # Extracted incident clips
│       │   └── {session_id}/        # Session-specific folders
│       └── cache/                   # Cached test footage results
│           └── footage_cache.json   # Cache metadata
│
├── frontend/                        # React Frontend
│   ├── src/
│   │   ├── App.jsx                  # Main app component
│   │   ├── main.jsx                 # Entry point
│   │   ├── components/
│   │   │   ├── Sidebar.jsx          # Navigation sidebar
│   │   │   ├── ClipDisplay.jsx      # Video clip player
│   │   │   └── GeminiVerification.jsx
│   │   ├── context/
│   │   │   ├── ThemeContext.jsx     # Theme state management
│   │   │   └── AuthContext.jsx      # Authentication context
│   │   ├── pages/
│   │   │   ├── Surveillance.jsx     # Multi-camera grid
│   │   │   ├── AccidentDetection.jsx
│   │   │   ├── WeaponDetection.jsx
│   │   │   ├── ExplosionDetection.jsx
│   │   │   ├── ViolenceDetection.jsx
│   │   │   └── CrimeAnalysis.jsx    # Analytics dashboard
│   │   ├── styles/
│   │   │   ├── index.css            # Global styles & theme variables
│   │   │   └── App.css              # App-level styles
│   │   └── utils/
│   │       └── crimeData.js         # Mock data generator
│   ├── package.json
│   └── vite.config.js
│
├── footagegrid/                     # Test footage
│   ├── camera1.mp4
│   ├── camera2.mp4
│   ├── camera3.mp4
│   └── camera4.mp4
│
└── .kiro/specs/                     # Feature specifications
    └── police-control-panel/
        ├── requirements.md          # System requirements
        ├── design.md                # Architecture & design
        └── tasks.md                 # Implementation tasks
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- CUDA-capable GPU (optional, for faster processing)
- Google Gemini API key

### Backend Setup

1. **Navigate to backend directory**
```bash
cd Accident_Detection
```

2. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
# Create .env file
cp .env.example .env

# Edit .env and add your API key
GEMINI_API_KEY=your-gemini-api-key-here
```

4. **Download/Place AI models**
```bash
# Place your trained models in the models/ directory:
# - accident_detector_final.pth (CNN model)
# - weapon_model.pt (YOLO)
# - explosion_model.pt (YOLO)
# - violence_fight_model.pt (YOLO)
# - violence_pose_model.pt (YOLO)
```

5. **Start the backend server**
```bash
python app.py
```

Backend will start at: `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**
```bash
cd frontend
```

2. **Install Node dependencies**
```bash
npm install
```

3. **Start development server**
```bash
npm run dev
```

Frontend will start at: `http://localhost:5173`

### Access the Application

Open your browser and navigate to:
```
http://localhost:5173
```

Default credentials (if authentication is enabled):
- Username: `inspector`
- Password: `demo123`

## 🔌 API Endpoints

### Detection Endpoints

#### 1. POST `/accident_detection`
Upload video for accident detection using CNN model.

**Request:**
```bash
curl -X POST "http://localhost:8000/accident_detection" \
  -F "video=@dashcam.mp4"
```

**Response:**
```json
{
  "session_id": "20251223_143025_a8f3e9d2",
  "status": "clips_ready",
  "detection_type": "accident",
  "total_clips_detected": 2,
  "results": [
    {
      "clip_number": 1,
      "filename": "accident_0001.mp4",
      "clip_url": "/clips/20251223_143025_a8f3e9d2/accident_0001.mp4",
      "timestamp": 15.5,
      "cnn_confidence": 0.95
    }
  ]
}
```

#### 2. POST `/weapon_detection`
Upload video for weapon detection using YOLO model.

**Request:**
```bash
curl -X POST "http://localhost:8000/weapon_detection" \
  -F "video=@security_footage.mp4"
```

**Response:**
```json
{
  "session_id": "20251223_143530_b9g4f0e3",
  "status": "clips_ready",
  "detection_type": "weapon",
  "total_clips_detected": 1,
  "results": [
    {
      "clip_number": 1,
      "filename": "weapon_clip_1.mp4",
      "clip_url": "/clips/20251223_143530_b9g4f0e3/weapon_clip_1.mp4",
      "timestamp": 8.2,
      "yolo_confidence": 0.87,
      "detected_classes": ["gun", "knife"]
    }
  ]
}
```

#### 3. POST `/explosion_detection`
Upload video for explosion detection using YOLO model.

**Request:**
```bash
curl -X POST "http://localhost:8000/explosion_detection" \
  -F "video=@blast_footage.mp4"
```

#### 4. POST `/violence_detection`
Upload video for violence detection using dual YOLO models.

**Request:**
```bash
curl -X POST "http://localhost:8000/violence_detection" \
  -F "video=@fight_footage.mp4"
```

### Verification Endpoint

#### POST `/gemini_verification/{session_id}`
Verify detected clips with Gemini AI for detailed analysis and severity scoring.

**Request:**
```bash
curl -X POST "http://localhost:8000/gemini_verification/20251223_143025_a8f3e9d2"
```

**Response:**
```json
{
  "session_id": "20251223_143025_a8f3e9d2",
  "status": "completed",
  "detection_type": "accident",
  "total_clips": 2,
  "verified_count": 2,
  "results": [
    {
      "clip_number": 1,
      "filename": "accident_0001.mp4",
      "clip_url": "/clips/20251223_143025_a8f3e9d2/accident_0001.mp4",
      "timestamp": 15.5,
      "cnn_confidence": 0.95,
      "verification_status": "completed",
      "is_accident": true,
      "ACCIDENT": "YES",
      "SEVERITY": 8,
      "DESCRIPTION": "Head-on collision between two vehicles at intersection. Significant front-end damage visible. Airbags deployed."
    }
  ]
}
```

### Cache Management

#### GET `/cache_info`
Get information about cached test footage.

**Request:**
```bash
curl "http://localhost:8000/cache_info"
```

**Response:**
```json
{
  "cached_footages": 4,
  "cache_file": "storage/footage_cache.json",
  "cache_entries": [
    {
      "cache_key": "camera1.mp4_accident",
      "filename": "camera1.mp4",
      "detection_type": "accident",
      "clips_count": 2,
      "has_gemini_cache": true,
      "cached_at": "2025-12-23T14:30:45"
    }
  ]
}
```

#### DELETE `/cache`
Clear cache for specific footage or all cache.

**Request:**
```bash
# Clear all cache
curl -X DELETE "http://localhost:8000/cache"

# Clear specific footage cache
curl -X DELETE "http://localhost:8000/cache?filename=camera1.mp4&detection_type=accident"
```

### Static File Serving

#### GET `/clips/{session_id}/{filename}`
Access extracted video clips directly.

**Usage in HTML:**
```html
<video controls>
  <source src="http://localhost:8000/clips/20251223_143025_a8f3e9d2/accident_0001.mp4" type="video/mp4">
</video>
```

## ⚙️ Configuration

### Backend Configuration (`Accident_Detection/config.py`)

```python
# Model Paths
MODEL_PATH = './models/accident_detector_final.pth'
WEAPON_MODEL_PATH = './models/weapon_model.pt'
EXPLOSION_MODEL_PATH = './models/explosion_model.pt'
VIOLENCE_FIGHT_MODEL_PATH = './models/violence_fight_model.pt'
VIOLENCE_POSE_MODEL_PATH = './models/violence_pose_model.pt'

# Detection Thresholds
DETECTION_THRESHOLD = 0.7              # Accident detection (CNN)
WEAPON_DETECTION_THRESHOLD = 0.30      # Weapon detection (YOLO)
EXPLOSION_DETECTION_THRESHOLD = 0.30   # Explosion detection (YOLO)
VIOLENCE_DETECTION_THRESHOLD = 0.30    # Violence detection (YOLO)

# Video Processing
FRAME_SKIP = 2                         # Process every Nth frame
CLIP_DURATION = 5                      # Seconds before/after incident
IMG_SIZE = 224                         # Image size for CNN

# API Settings
API_HOST = "localhost"
API_PORT = 8000
ALLOWED_EXTENSIONS = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv'}

# Gemini AI
GEMINI_API_KEY = ""  # Set via environment variable

# Storage
STORAGE_DIR = "storage"
TEMP_DIR = "storage/temp"
CLIPS_DIR = "storage/clips"
```

### Frontend Configuration

**Theme Settings** (`frontend/src/context/ThemeContext.jsx`)
- Default theme: Dark
- Themes: Dark, Light
- Persistence: localStorage

**API Base URL** (Update in frontend if needed)
```javascript
const API_BASE_URL = 'http://localhost:8000';
```

## 🔄 Processing Pipeline

### Two-Phase Detection Workflow

#### Phase 1: Detection & Clip Extraction
1. **Video Upload** → Save to temporary storage
2. **Model Selection** → Route to appropriate detector (CNN/YOLO)
3. **Frame Analysis** → Process frames with confidence scoring
4. **Detection Merging** → Combine temporally close detections (within 3s)
5. **Clip Extraction** → Extract 10-15s clips centered on incidents
6. **Cache Check** → For test footage (camera1-4.mp4), check cache first
7. **Response** → Return session ID and clip URLs

#### Phase 2: AI Verification (Optional)
1. **Clip Upload** → Send clips to Gemini AI
2. **AI Analysis** → Generate incident description
3. **Severity Scoring** → Assign 0-10 severity/threat score
4. **Result Parsing** → Extract structured data (YES/NO, score, description)
5. **Cache Storage** → For test footage, cache verification results
6. **Final Response** → Return complete analysis

### Detection Models

| Incident Type | Model | Architecture | Input | Output |
|---------------|-------|--------------|-------|--------|
| Accident | CNN | EfficientNet-B0 | 224x224 RGB | Binary classification |
| Weapon | YOLO | YOLOv8 | Variable | Object detection |
| Explosion | YOLO | YOLOv8 | Variable | Object detection |
| Violence | Dual YOLO | YOLOv8 (Fight + Pose) | Variable | Multi-model fusion |

### Caching System

**Cached Footage:** `camera1.mp4`, `camera2.mp4`, `camera3.mp4`, `camera4.mp4`

**Benefits:**
- ⚡ 5-second simulated processing delay (vs. full processing)
- 💾 Reduced API calls to Gemini
- 🔄 Consistent results for test footage
- 📊 Faster demo and testing

**Cache Structure:**
```json
{
  "camera1.mp4_accident": {
    "filename": "camera1.mp4",
    "detection_type": "accident",
    "clips_data": [...],
    "gemini_results": [...],
    "cached_at": "2025-12-23T14:30:45"
  }
}
```

## 📊 Response Fields

### Detection Response

| Field | Type | Description |
|-------|------|-------------|
| `session_id` | string | Unique session identifier (timestamp + UUID) |
| `status` | string | `clips_ready` or `completed` |
| `detection_type` | string | `accident`, `weapon`, `explosion`, or `violence` |
| `video_filename` | string | Original uploaded filename |
| `processed_at` | string | ISO timestamp of processing |
| `total_clips_detected` | integer | Number of clips extracted |
| `results` | array | Array of clip objects |

### Clip Object (Before Verification)

| Field | Type | Description |
|-------|------|-------------|
| `clip_number` | integer | Sequential clip number |
| `filename` | string | Clip filename |
| `clip_url` | string | HTTP URL to access clip |
| `timestamp` | float | Time in video (seconds) |
| `cnn_confidence` | float | CNN confidence (0-1) for accidents |
| `yolo_confidence` | float | YOLO confidence (0-1) for weapons/explosions/violence |
| `detected_classes` | array | Detected object classes (YOLO only) |

### Verification Response (After Gemini)

Additional fields added after `/gemini_verification`:

| Field | Type | Description |
|-------|------|-------------|
| `verification_status` | string | `completed` or `failed` |
| `is_accident` | boolean | True if accident confirmed (accidents only) |
| `is_weapon_incident` | boolean | True if weapon confirmed (weapons only) |
| `is_explosion` | boolean | True if explosion confirmed (explosions only) |
| `is_violence` | boolean | True if violence confirmed (violence only) |
| `ACCIDENT` / `WEAPON_DETECTED` / `EXPLOSION_DETECTED` / `VIOLENCE_DETECTED` | string | "YES" or "NO" |
| `SEVERITY` / `THREAT_LEVEL` | integer | Severity/threat score (0-10) |
| `DESCRIPTION` | string | Detailed AI-generated description |

### Severity/Threat Scoring

**Accident Severity (0-10):**
- 0: No accident
- 1-3: Minor (fender bender)
- 4-6: Moderate (visible damage)
- 7-9: Severe (significant damage, likely injuries)
- 10: Critical (catastrophic damage)

**Weapon Threat Level (0-10):**
- 0: No weapon
- 1-3: Low (secured/holstered)
- 4-6: Moderate (visible, uncertain intent)
- 7-9: High (brandished, threatening)
- 10: Critical (actively used, imminent danger)

**Explosion/Violence Severity (0-10):**
- Similar scale based on intensity and potential harm

## 🎨 Frontend Features

### Screenshots

<div align="center">

**Crime Analysis Dashboard**
![Crime Analysis Dashboard](docs/screenshots/crime-analysis.png)
*Real-time crime analytics with interactive charts and hotspot mapping*

**Detection Interface**
![Detection Interface](docs/screenshots/detection-page.png)
*Upload videos and view AI-verified incident clips with severity scoring*

**Surveillance Grid**
![Surveillance Grid](docs/screenshots/surveillance-grid.png)
*Multi-camera monitoring with quick access to detection functions*

**Light/Dark Theme**
![Theme Toggle](docs/screenshots/theme-toggle.png)
*Seamless theme switching for 24/7 operations*

</div>

### Pages

1. **Surveillance Grid** (`/`)
   - Multi-camera feed monitoring
   - Quick access to detection functions
   - Real-time status indicators

2. **Accident Detection** (`/accident-detection`)
   - Upload video for CNN-based accident detection
   - View extracted clips with confidence scores
   - Gemini AI verification with severity scoring

3. **Weapon Detection** (`/weapon-detection`)
   - YOLO-based weapon detection
   - Threat level assessment
   - Detected weapon classes (gun, knife, etc.)

4. **Explosion Detection** (`/explosion-detection`)
   - YOLO-based explosion detection
   - Blast severity analysis
   - Incident description generation

5. **Violence Detection** (`/violence-detection`)
   - Dual YOLO model (fight + pose)
   - Violence severity scoring
   - Assault/fight classification

6. **Crime Analysis** (`/crime-analysis`)
   - Real-time incident statistics
   - Monthly crime trends (area charts)
   - Crime distribution (pie charts)
   - 24-hour pattern analysis (bar charts)
   - Zone statistics (horizontal bars)
   - Live incident feed
   - Threat level visualization
   - AI performance metrics
   - FIR logs table
   - Crime hotspot map (Leaflet)
   - Geographic risk zones

### Theme System

**Light/Dark Mode Toggle**
- Located in sidebar footer
- Smooth 0.3s transitions
- Persistent via localStorage
- Keyboard accessible (Tab + Enter)
- All pages and components themed

**Color Schemes:**
- **Dark Theme (Default):** Navy background, white text, cyan accents
- **Light Theme:** Light gray background, dark text, blue accents

### Components

- **Sidebar Navigation** - Persistent navigation with theme toggle
- **Clip Display** - Video player with playback controls
- **Gemini Verification** - AI analysis results display
- **Charts** - Recharts for data visualization
- **Maps** - Leaflet for geographic visualization

## 🚀 Production Deployment

### Backend Deployment

1. **Environment Variables**
   ```bash
   export GEMINI_API_KEY="your-production-key"
   export API_HOST="0.0.0.0"
   export API_PORT="8000"
   ```

2. **Use Production WSGI Server**
   ```bash
   # Install gunicorn
   pip install gunicorn

   # Run with multiple workers
   gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```

3. **Database Migration**
   - Replace in-memory `sessions_db` with PostgreSQL/MySQL
   - Store session metadata persistently
   - Implement proper session cleanup

4. **File Storage**
   - Use S3/cloud storage for clips
   - Implement CDN for clip delivery
   - Set up periodic cleanup of old sessions

5. **Security**
   - Add API key authentication
   - Implement rate limiting
   - Restrict CORS origins:
     ```python
     allow_origins=["https://yourdomain.com"]
     ```
   - Use HTTPS for all communication
   - Validate and sanitize all inputs

6. **Monitoring**
   - Set up logging (structured JSON logs)
   - Implement health check endpoints
   - Monitor model performance metrics
   - Track API response times
   - Set up alerts for errors

### Frontend Deployment

1. **Build for Production**
   ```bash
   cd frontend
   npm run build
   ```

2. **Serve with Nginx**
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;

       root /var/www/police-control-panel/dist;
       index index.html;

       location / {
           try_files $uri $uri/ /index.html;
       }

       location /api {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

3. **Environment Configuration**
   - Update API base URL for production
   - Configure CDN for static assets
   - Enable gzip compression
   - Set up SSL/TLS certificates

### Docker Deployment (Optional)

```dockerfile
# Backend Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
CMD ["gunicorn", "app:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

```dockerfile
# Frontend Dockerfile
FROM node:16-alpine as build

WORKDIR /app
COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build: ./Accident_Detection
    ports:
      - "8000:8000"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
    volumes:
      - ./storage:/app/storage

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend
```

### Performance Optimization

1. **Model Optimization**
   - Use TensorRT for GPU inference
   - Implement model quantization
   - Batch processing for multiple videos

2. **Caching Strategy**
   - Redis for session caching
   - CDN for clip delivery
   - Browser caching for static assets

3. **Load Balancing**
   - Multiple backend instances
   - Nginx load balancer
   - Horizontal scaling for high traffic

4. **Database Optimization**
   - Index frequently queried fields
   - Implement connection pooling
   - Use read replicas for analytics

## 🧪 Testing

### Backend API Testing

```bash
# Test accident detection
curl -X POST "http://localhost:8000/accident_detection" \
  -F "video=@test_accident.mp4"

# Test weapon detection
curl -X POST "http://localhost:8000/weapon_detection" \
  -F "video=@test_weapon.mp4"

# Test explosion detection
curl -X POST "http://localhost:8000/explosion_detection" \
  -F "video=@test_explosion.mp4"

# Test violence detection
curl -X POST "http://localhost:8000/violence_detection" \
  -F "video=@test_violence.mp4"

# Verify with Gemini (use session_id from above)
curl -X POST "http://localhost:8000/gemini_verification/SESSION_ID"

# Check cache info
curl "http://localhost:8000/cache_info" | jq

# Download specific clip
curl "http://localhost:8000/clips/SESSION_ID/clip_filename.mp4" -o clip.mp4
```

### Frontend Testing

1. **Start both servers:**
   ```bash
   # Terminal 1 - Backend
   cd Accident_Detection
   python app.py

   # Terminal 2 - Frontend
   cd frontend
   npm run dev
   ```

2. **Test detection workflows:**
   - Upload test videos on each detection page
   - Verify clips are extracted
   - Check Gemini verification results
   - Test clip playback

3. **Test theme toggle:**
   - Click theme button in sidebar
   - Verify smooth transition
   - Reload page to check persistence
   - Test on all pages

4. **Test crime analytics:**
   - Navigate to Crime Analysis page
   - Verify charts render correctly
   - Check map functionality
   - Test filters and interactions

### Test Footage

Use the provided test footage in `footagegrid/`:
- `camera1.mp4` - Accident footage
- `camera2.mp4` - Weapon footage
- `camera3.mp4` - Explosion footage
- `camera4.mp4` - Violence footage

These files are automatically cached for faster repeated testing.

## 🔗 Frontend Integration

### React/JavaScript Example

```javascript
// Upload video for detection
async function detectIncidents(videoFile, detectionType) {
  const formData = new FormData();
  formData.append('video', videoFile);

  const response = await fetch(`http://localhost:8000/${detectionType}_detection`, {
    method: 'POST',
    body: formData
  });

  const data = await response.json();
  console.log('Session ID:', data.session_id);
  console.log('Clips:', data.results);

  return data;
}

// Verify clips with Gemini
async function verifyClips(sessionId) {
  const response = await fetch(`http://localhost:8000/gemini_verification/${sessionId}`, {
    method: 'POST'
  });

  const data = await response.json();
  console.log('Verification results:', data.results);

  return data;
}

// Complete workflow
async function processVideo(videoFile, detectionType) {
  // Step 1: Detect incidents
  const detectionResult = await detectIncidents(videoFile, detectionType);
  
  // Step 2: Verify with AI
  const verificationResult = await verifyClips(detectionResult.session_id);
  
  // Step 3: Display clips
  verificationResult.results.forEach(result => {
    if (result.is_accident || result.is_weapon_incident || 
        result.is_explosion || result.is_violence) {
      console.log(`Clip: ${result.clip_url}`);
      console.log(`Severity: ${result.SEVERITY || result.THREAT_LEVEL}`);
      console.log(`Description: ${result.DESCRIPTION}`);
    }
  });
}

// Usage
const videoInput = document.getElementById('videoInput');
videoInput.addEventListener('change', (e) => {
  const file = e.target.files[0];
  processVideo(file, 'accident'); // or 'weapon', 'explosion', 'violence'
});
```

### Display Clips in HTML

```html
<!-- Video player for clips -->
<div id="clips-container"></div>

<script>
async function displayClips(sessionId) {
  const response = await fetch(`http://localhost:8000/gemini_verification/${sessionId}`, {
    method: 'POST'
  });
  const data = await response.json();
  
  const container = document.getElementById('clips-container');
  
  data.results.forEach(result => {
    const clipDiv = document.createElement('div');
    clipDiv.innerHTML = `
      <h3>Clip ${result.clip_number}</h3>
      <video controls width="640">
        <source src="http://localhost:8000${result.clip_url}" type="video/mp4">
      </video>
      <p><strong>Severity:</strong> ${result.SEVERITY || result.THREAT_LEVEL}/10</p>
      <p><strong>Description:</strong> ${result.DESCRIPTION}</p>
      <p><strong>Confidence:</strong> ${(result.cnn_confidence || result.yolo_confidence * 100).toFixed(1)}%</p>
    `;
    container.appendChild(clipDiv);
  });
}
</script>
```

## 🛠️ Technology Stack

### Backend
- **Framework:** FastAPI (Python 3.8+)
- **Deep Learning:** PyTorch, Ultralytics YOLO
- **Computer Vision:** OpenCV, PIL
- **AI Verification:** Google Gemini AI
- **Video Processing:** FFmpeg
- **Models:**
  - EfficientNet-B0 (Accident Detection)
  - YOLOv8 (Weapon/Explosion/Violence Detection)

### Frontend
- **Framework:** React 18
- **Build Tool:** Vite
- **Routing:** React Router v6
- **Charts:** Recharts
- **Maps:** Leaflet + React-Leaflet
- **Icons:** React Icons
- **Styling:** CSS3 with CSS Variables
- **State Management:** React Context API

### Infrastructure
- **Web Server:** Uvicorn (ASGI)
- **Production Server:** Gunicorn
- **Reverse Proxy:** Nginx (recommended)
- **Storage:** Local filesystem (S3 for production)
- **Caching:** JSON file-based (Redis for production)

## � Toroubleshooting

### Backend Issues

**Problem: Models not loading**
```bash
# Check model files exist
ls -la Accident_Detection/models/

# Verify paths in config.py
python -c "import config; print(config.MODEL_PATH)"
```

**Problem: CUDA out of memory**
```python
# In config.py, reduce batch size or use CPU
DEVICE = "cpu"  # Instead of "cuda"
```

**Problem: FFmpeg not found**
```bash
# Install FFmpeg
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

**Problem: Gemini API errors**
```bash
# Verify API key is set
echo $GEMINI_API_KEY

# Check API quota and limits
# Visit: https://makersuite.google.com/app/apikey
```

### Frontend Issues

**Problem: API connection refused**
```javascript
// Check backend is running
// Verify API_BASE_URL in frontend code
const API_BASE_URL = 'http://localhost:8000';
```

**Problem: CORS errors**
```python
# In app.py, verify CORS settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Problem: Theme not persisting**
```javascript
// Check localStorage is enabled
localStorage.setItem('test', 'value');
console.log(localStorage.getItem('test'));

// Clear cache and reload
// Ctrl+Shift+R (hard reload)
```

**Problem: Charts not rendering**
```bash
# Reinstall dependencies
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Common Errors

**Error: "Model not loaded"**
- Ensure model files are in correct location
- Check file permissions
- Verify model architecture matches saved model

**Error: "Invalid file type"**
- Check video format is supported (.mp4, .avi, .mov, etc.)
- Try converting video with FFmpeg
- Verify file is not corrupted

**Error: "Session not found"**
- Session may have expired (in-memory storage)
- Use correct session_id from detection response
- Check backend logs for errors

## 📚 Documentation

- **API Documentation:** Available at `http://localhost:8000/docs` (Swagger UI)
- **Theme Feature:** See `frontend/THEME_FEATURE.md`
- **Testing Guide:** See `frontend/THEME_TEST_CHECKLIST.md`
- **Quick Start:** See `THEME_QUICK_START.md`
- **Specifications:** See `.kiro/specs/police-control-panel/`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Google Gemini AI** for incident verification
- **Ultralytics** for YOLO models
- **PyTorch** for deep learning framework
- **FastAPI** for modern Python web framework
- **React** for frontend framework

## 📧 Support

For issues, questions, or feature requests:
- Open an issue on GitHub
- Check existing documentation
- Review API documentation at `/docs`

## 🔐 Security

- Never commit API keys or sensitive credentials
- Use environment variables for configuration
- Implement proper authentication in production
- Regularly update dependencies
- Follow security best practices

## 📊 System Requirements

### Minimum Requirements
- **CPU:** 4 cores
- **RAM:** 8GB
- **Storage:** 50GB
- **GPU:** Optional (CUDA-capable for faster processing)
- **OS:** Windows 10+, Ubuntu 20.04+, macOS 10.15+

### Recommended Requirements
- **CPU:** 8+ cores
- **RAM:** 16GB+
- **Storage:** 100GB+ SSD
- **GPU:** NVIDIA GPU with 6GB+ VRAM
- **Network:** 100Mbps+ for video uploads

## 🎯 Roadmap

- [ ] Real-time video stream processing
- [ ] Multi-language support
- [ ] Advanced analytics and reporting
- [ ] Mobile application
- [ ] Integration with existing CCTV systems
- [ ] Automated alert notifications (SMS, email)
- [ ] User management and role-based access
- [ ] Audit logging and compliance features
- [ ] Export reports to PDF/Excel
- [ ] Integration with emergency services

---

**Built with ❤️ for public safety and law enforcement**

**Version:** 2.0.0  
**Last Updated:** December 2025
