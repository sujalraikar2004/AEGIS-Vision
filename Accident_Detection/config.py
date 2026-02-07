"""
Configuration settings for Accident Detection API
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent
STORAGE_DIR = BASE_DIR / "storage"
TEMP_DIR = STORAGE_DIR / "temp"
CLIPS_DIR = STORAGE_DIR / "clips"

# Create directories
TEMP_DIR.mkdir(parents=True, exist_ok=True)
CLIPS_DIR.mkdir(parents=True, exist_ok=True)

# Accident Detection Model settings
MODEL_PATH = './models/accident_detector_final.pth'
IMG_SIZE = 224
DETECTION_THRESHOLD = 0.7
FRAME_SKIP = 2
CLIP_DURATION = 5  # seconds

# Weapon Detection Model settings
WEAPON_MODEL_PATH = os.getenv("WEAPON_MODEL_PATH", "./models/weapon_model.pt")
WEAPON_DETECTION_THRESHOLD = 0.30
WEAPON_FRAME_SKIP = 5
WEAPON_CLIP_DURATION = 5  # seconds

# Explosion Detection Model settings
EXPLOSION_MODEL_PATH = os.getenv("EXPLOSION_MODEL_PATH", "./models/explosion_model.pt")
EXPLOSION_DETECTION_THRESHOLD = 0.30
EXPLOSION_FRAME_SKIP = 5
EXPLOSION_CLIP_DURATION = 5  # seconds

# Violence Detection Model settings
VIOLENCE_FIGHT_MODEL_PATH = os.getenv("VIOLENCE_FIGHT_MODEL_PATH", "./models/violence_fight_model.pt")
VIOLENCE_POSE_MODEL_PATH = os.getenv("VIOLENCE_POSE_MODEL_PATH", "./models/violence_pose_model.pt")
VIOLENCE_DETECTION_THRESHOLD = 0.30
VIOLENCE_FRAME_SKIP = 5
VIOLENCE_CLIP_DURATION = 5  # seconds

# API Keys (set via environment variables)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# API Server settings
API_HOST = "localhost"
API_PORT = 8000

# Supported video formats
ALLOWED_EXTENSIONS = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv'}

# Device settings
DEVICE = "cuda"  # or "cpu"
