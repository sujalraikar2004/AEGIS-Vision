# Police Control Panel - Frontend

A modern React-based frontend for the accident and weapon detection system. This control panel allows police authorities to monitor multiple CCTV feeds and receive AI-powered incident detection and verification.

## Features

- **Live Surveillance Dashboard**: 2x2 grid of CCTV camera feeds with live status indicators
- **Accident Detection**: CNN-based accident detection with visual clip analysis
- **Weapon Detection**: YOLOv8-based weapon and threat detection
- **AI Verification**: Gemini AI-powered verification with severity/threat level assessment
- **Split-Screen Interface**: Simultaneous clip review and AI verification
- **Modern UI**: Dark theme with gradient accents optimized for control room environments

## Technology Stack

- **React 18.2** - UI framework
- **Vite 5.0** - Build tool and dev server
- **React Router 6.20** - Client-side routing
- **Axios 1.6** - HTTP client for API calls
- **React Icons 4.12** - Icon library

## Prerequisites

- Node.js 16+ and npm
- Backend API running on port 8000
- CCTV footage files in `/footagegrid/` folder

## Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Ensure the backend is running:
```bash
# In the parent directory
python app.py
```

## Development

Start the development server:
```bash
npm run dev
```

The application will be available at `http://localhost:3000`

The dev server automatically proxies API calls from `/api/*` to `http://localhost:8000/*`

## Setup CCTV Footage

Create a `footagegrid` folder in the parent directory and add 4 video files:
```
Car Crash/
├── footagegrid/
│   ├── camera1.mp4
│   ├── camera2.mp4
│   ├── camera3.mp4
│   └── camera4.mp4
└── frontend/
```

## Project Structure

```
frontend/
├── public/              # Static assets
├── src/
│   ├── components/      # Reusable components
│   │   ├── Sidebar.jsx
│   │   └── Sidebar.css
│   ├── pages/          # Page components
│   │   ├── Surveillance.jsx
│   │   ├── Surveillance.css
│   │   ├── AccidentDetection.jsx
│   │   ├── WeaponDetection.jsx
│   │   └── DetectionPage.css
│   ├── styles/         # Global styles
│   │   ├── index.css
│   │   └── App.css
│   ├── App.jsx         # Main app component
│   └── main.jsx        # Entry point
├── index.html
├── package.json
└── vite.config.js
```

## Usage

### 1. Surveillance Dashboard
- Landing page with live 2x2 CCTV grid
- Auto-playing video feeds with status indicators
- System statistics display

### 2. Accident Detection
1. Click "Accident Detection" in sidebar
2. Click "Select Footage" button
3. Choose a camera feed from the grid
4. System processes video with CNN model
5. View detected accident clips with confidence scores
6. Click "Verify with Gemini AI" for detailed analysis
7. Review AI verification results with severity assessment

### 3. Weapon Detection
1. Click "Weapon Detection" in sidebar
2. Select footage for analysis
3. YOLOv8 model detects weapons and threats
4. View annotated clips with bounding boxes
5. Verify threats with Gemini AI
6. Review threat levels and descriptions

## API Endpoints Used

- `POST /api/accident_detection` - Upload video for accident detection
- `POST /api/weapon_detection` - Upload video for weapon detection
- `POST /api/gemini_verification/{session_id}` - Verify incidents with Gemini AI

## Build for Production

```bash
npm run build
```

Output will be in the `dist/` folder.

Preview production build:
```bash
npm run preview
```

## Configuration

Edit `vite.config.js` to change API proxy settings:
```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/api/, '')
    }
  }
}
```

## Customization

### Colors
Edit CSS variables in `src/styles/index.css`:
```css
--primary-dark: #0a0e27;
--secondary-dark: #151930;
--accent-blue: #00d4ff;
--accent-red: #ff3366;
--accent-yellow: #ffd700;
```

### Video Sources
Update CCTV video paths in component files:
- `Surveillance.jsx` - Line ~15
- `AccidentDetection.jsx` - Line ~20
- `WeaponDetection.jsx` - Line ~20

## Troubleshooting

**Videos not playing:**
- Check video files exist in `/footagegrid/` folder
- Ensure video codec is browser-compatible (H.264 MP4 recommended)

**API errors:**
- Verify backend is running on port 8000
- Check console for CORS issues
- Ensure video file size is under backend limits

**Slow processing:**
- Use shorter video clips for testing
- Check server GPU availability
- Monitor backend logs for errors

## License

Proprietary - For authorized law enforcement use only
