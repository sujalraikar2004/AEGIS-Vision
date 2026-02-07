"""
Accident Detection FastAPI Application
"""
import os
import torch
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from ultralytics import YOLO

import config
from models import load_model, get_transforms
from services import (
    process_video, 
    extract_accident_clips, 
    verify_with_gemini,
    process_video_for_weapons,
    extract_weapon_clips,
    process_video_for_explosions,
    extract_explosion_clips,
    process_video_for_violence,
    extract_violence_clips,
    should_cache_footage,
    get_cached_clips,
    get_cached_gemini_verification,
    cache_detection_results,
    cache_gemini_results,
    get_cache_info,
    clear_cache
)
from utils import generate_session_id, allowed_file, save_uploaded_file, cleanup_temp_files


# Initialize FastAPI app
app = FastAPI(
    title="Police Control Panel API",
    description="AI-powered video detection system for law enforcement",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for clips
app.mount("/clips", StaticFiles(directory=str(config.CLIPS_DIR)), name="clips")

# Global variables
model = None
weapon_model = None
explosion_model = None
violence_fight_model = None
violence_pose_model = None
transform = None
device = None
sessions_db = {}  # In-memory session storage (use database in production)
BASE_URL = f"http://{config.API_HOST}:{config.API_PORT}"


@app.on_event("startup")
async def startup_event():
    """Load models and initialize services on startup"""
    global model, transform, device, weapon_model, explosion_model, violence_fight_model, violence_pose_model
    
    print("="*70)
    print("INITIALIZING DETECTION API")
    print("="*70)
    
    # Setup device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Device: {device}")
    
    # Load accident detection model
    if not os.path.exists(config.MODEL_PATH):
        print(f"✗ Accident model not found at: {config.MODEL_PATH}")
        print("Please ensure the model file exists.")
    else:
        model, model_config = load_model(config.MODEL_PATH, device)
        transform = get_transforms(config.IMG_SIZE)
        print("✓ Accident detection model loaded and ready")
    
    # Load weapon detection model
    if not os.path.exists(config.WEAPON_MODEL_PATH):
        print(f"✗ Weapon model not found at: {config.WEAPON_MODEL_PATH}")
        print("Please ensure the model file exists.")
    else:
        weapon_model = YOLO(config.WEAPON_MODEL_PATH)
        print("✓ Weapon detection model loaded and ready")
    
    # Load explosion detection model
    if not os.path.exists(config.EXPLOSION_MODEL_PATH):
        print(f"✗ Explosion model not found at: {config.EXPLOSION_MODEL_PATH}")
        print("Please ensure the model file exists.")
    else:
        explosion_model = YOLO(config.EXPLOSION_MODEL_PATH)
        print("✓ Explosion detection model loaded and ready")
    
    # Load violence detection models
    if not os.path.exists(config.VIOLENCE_FIGHT_MODEL_PATH):
        print(f"✗ Violence fight model not found at: {config.VIOLENCE_FIGHT_MODEL_PATH}")
    else:
        violence_fight_model = YOLO(config.VIOLENCE_FIGHT_MODEL_PATH)
        print("✓ Violence fight detection model loaded and ready")
    
    if not os.path.exists(config.VIOLENCE_POSE_MODEL_PATH):
        print(f"✗ Violence pose model not found at: {config.VIOLENCE_POSE_MODEL_PATH}")
    else:
        violence_pose_model = YOLO(config.VIOLENCE_POSE_MODEL_PATH)
        print("✓ Violence pose detection model loaded and ready")
    
    print("="*70)
    print(f"API READY - Server: {BASE_URL}")
    print("="*70)


@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "service": "Accident & Weapon Detection API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "/accident_detection": "POST - Upload video for CNN detection (returns clips)",
            "/weapon_detection": "POST - Upload video for YOLO weapon detection (returns clips)",
            "/gemini_verification/{session_id}": "POST - Verify clips with Gemini (returns final results)",
            "/clips/{session_id}/{filename}": "GET - Static file serving for clips"
        }
    }


@app.post("/accident_detection")
async def detect_accidents(video: UploadFile = File(...)):
    """
    CNN Detection Only - Returns clips immediately (NO Gemini verification)
    
    Args:
        video: Video file upload
    
    Returns:
        JSON with session_id and clips (call /gemini_verification next)
    """
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    # Validate file
    if not allowed_file(video.filename, config.ALLOWED_EXTENSIONS):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(config.ALLOWED_EXTENSIONS)}"
        )
    
    # Generate session ID
    session_id = generate_session_id()
    session_dir = config.CLIPS_DIR / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*70}")
    print(f"NEW REQUEST - Session: {session_id}")
    print(f"{'='*70}")
    
    video_path = None
    try:
        # Save uploaded video
        video_path = config.TEMP_DIR / f"{session_id}_{video.filename}"
        save_uploaded_file(video, video_path)
        print(f"✓ Video saved: {video.filename}")
        
        # Check if this footage should be cached and already has cached data
        cached_data = None
        if should_cache_footage(video.filename):
            print(f"\n[CACHE CHECK] Checking cache for {video.filename}...")
            cached_data = get_cached_clips(video.filename, 'accident', session_id)
        
        if cached_data:
            # Use cached clips
            print(f"✓ Using cached clips for {video.filename}")
            clips = cached_data['clips_data']
        else:
            # Step 1: Detect accidents with CNN
            print("\n[STEP 1] Detecting accidents with CNN...")
            detections = process_video(
                str(video_path),
                model,
                transform,
                device,
                threshold=config.DETECTION_THRESHOLD,
                frame_skip=config.FRAME_SKIP,
                clip_duration=config.CLIP_DURATION
            )
        
        if not cached_data and not detections:
            # Clean up
            os.remove(video_path)
            cleanup_temp_files(str(session_dir))
            
            return JSONResponse(content={
                "session_id": session_id,
                "status": "completed",
                "accidents_detected": 0,
                "message": "No accidents detected in the video",
                "clips_ready": True,
                "results": []
            })
        
        if not cached_data:
            # Step 2: Extract clips
            print(f"\n[STEP 2] Extracting {len(detections)} clip(s)...")
            clips = extract_accident_clips(
                str(video_path),
                detections,
                str(session_dir)
            )
            
            # Cache the clips if this is a test footage
            if should_cache_footage(video.filename):
                print(f"\n[CACHE] Saving clips for future use...")
                cache_detection_results(video.filename, 'accident', clips)
        
        # Step 3: Prepare response with clips (NO Gemini fields - not verified yet)
        results = []
        for idx, clip in enumerate(clips, 1):
            clip_filename = clip['filename']
            clip_url = f"/clips/{session_id}/{clip_filename}"
            
            results.append({
                "clip_number": idx,
                "filename": clip_filename,
                "clip_url": clip_url,
                "timestamp": clip['timestamp'],
                "cnn_confidence": clip['confidence']
            })
        
        # Store session data
        sessions_db[session_id] = {
            "session_id": session_id,
            "status": "clips_ready",  # Status: clips_ready (waiting for Gemini call)
            "video_filename": video.filename,
            "processed_at": datetime.now().isoformat(),
            "clips_directory": str(session_dir),
            "total_clips_detected": len(clips),
            "verified_accidents": 0,
            "clips_data": clips,  # Store full clip data for Gemini
            "results": results
        }
        
        # Cleanup temp video
        os.remove(video_path)
        
        print(f"\n{'='*70}")
        print(f"✓ CNN processing complete! Session: {session_id}")
        print(f"✓ {len(clips)} clips extracted and ready")
        print(f"✓ Call /gemini_verification/{session_id} to verify clips")
        print(f"{'='*70}\n")
        
        # Return immediately with clips - NO Gemini verification
        return JSONResponse(content={
            "session_id": session_id,
            "status": "clips_ready",
            "message": "CNN detection complete. Clips ready. Call /gemini_verification to verify.",
            "video_filename": video.filename,
            "processed_at": datetime.now().isoformat(),
            "total_clips_detected": len(clips),
            "clips_ready": True,
            "verification_started": False,
            "results": results
        })
        
    except Exception as e:
        # Clean up on error
        try:
            if video_path and os.path.exists(video_path):
                os.remove(video_path)
        except:
            pass
        
        # Only cleanup if no clips were extracted yet
        if 'clips' not in locals() or not clips:
            try:
                cleanup_temp_files(str(session_dir))
            except:
                pass
        
        print(f"\n✗ Error processing video: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing video: {str(e)}")


@app.post("/weapon_detection")
async def detect_weapons(video: UploadFile = File(...)):
    """
    Step 1: Upload video and detect weapons using YOLO model
    
    Args:
        video: Video file
    
    Returns:
        JSON with session_id and clips information
    """
    video_path = None
    session_dir = None
    
    try:
        print(f"\n{'='*70}")
        print("WEAPON DETECTION ENDPOINT - YOLO PROCESSING")
        print(f"{'='*70}")
        
        # Validate video file
        if not allowed_file(video.filename, config.ALLOWED_EXTENSIONS):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(config.ALLOWED_EXTENSIONS)}"
            )
        
        if weapon_model is None:
            raise HTTPException(status_code=500, detail="Weapon detection model not loaded")
        
        # Generate session ID
        session_id = generate_session_id()
        
        # Save uploaded video
        video_path = config.TEMP_DIR / f"{session_id}_{video.filename}"
        save_uploaded_file(video, video_path)
        print(f"Video saved: {video_path}")
        
        # Create session directory
        session_dir = Path(config.CLIPS_DIR) / session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        
        # Check if this footage should be cached and already has cached data
        cached_data = None
        if should_cache_footage(video.filename):
            print(f"\n[CACHE CHECK] Checking cache for {video.filename}...")
            cached_data = get_cached_clips(video.filename, 'weapon', session_id)
        
        if cached_data:
            # Use cached clips
            print(f"✓ Using cached clips for {video.filename}")
            clips = cached_data['clips_data']
        else:
            # Step 1: Process video with YOLO weapon detection
            print("\n🔫 Processing video with YOLO weapon detection...")
            detections = process_video_for_weapons(
                str(video_path),
                weapon_model,
                threshold=config.WEAPON_DETECTION_THRESHOLD,
                frame_skip=config.WEAPON_FRAME_SKIP
            )
        
        if not cached_data and not detections:
            print("\n✓ No weapons detected in video")
            os.remove(video_path)
            return JSONResponse(content={
                "session_id": session_id,
                "status": "no_weapons_detected",
                "message": "No weapons detected in the video",
                "video_filename": video.filename,
                "processed_at": datetime.now().isoformat(),
                "total_clips_detected": 0,
                "results": []
            })
        
        if not cached_data:
            print(f"✓ Found {len(detections)} weapon detection(s)")
            
            # Step 2: Extract clips around detections
            print("\n✂️ Extracting weapon clips...")
            clips = extract_weapon_clips(
                str(video_path),
                detections,
                str(session_dir),
                yolo_model=weapon_model
            )
            
            # Cache the clips if this is a test footage
            if should_cache_footage(video.filename):
                print(f"\n[CACHE] Saving clips for future use...")
                cache_detection_results(video.filename, 'weapon', clips)
        
        # Step 3: Prepare response with clips
        results = []
        for idx, clip in enumerate(clips, 1):
            clip_filename = clip['filename']
            clip_url = f"/clips/{session_id}/{clip_filename}"
            
            results.append({
                "clip_number": idx,
                "filename": clip_filename,
                "clip_url": clip_url,
                "timestamp": clip['timestamp'],
                "yolo_confidence": clip['confidence'],
                "detected_classes": clip.get('classes', [])
            })
        
        # Store session data
        sessions_db[session_id] = {
            "session_id": session_id,
            "detection_type": "weapon",
            "status": "clips_ready",
            "video_filename": video.filename,
            "processed_at": datetime.now().isoformat(),
            "clips_directory": str(session_dir),
            "total_clips_detected": len(clips),
            "verified_weapons": 0,
            "clips_data": clips,
            "results": results
        }
        
        # Cleanup temp video
        os.remove(video_path)
        
        print(f"\n{'='*70}")
        print(f"✓ YOLO weapon detection complete! Session: {session_id}")
        print(f"✓ {len(clips)} clips extracted and ready")
        print(f"✓ Call /gemini_verification/{session_id} to verify clips")
        print(f"{'='*70}\n")
        
        return JSONResponse(content={
            "session_id": session_id,
            "status": "clips_ready",
            "detection_type": "weapon",
            "message": "YOLO weapon detection complete. Clips ready. Call /gemini_verification to verify.",
            "video_filename": video.filename,
            "processed_at": datetime.now().isoformat(),
            "total_clips_detected": len(clips),
            "clips_ready": True,
            "verification_started": False,
            "results": results
        })
        
    except Exception as e:
        # Clean up on error
        try:
            if video_path and os.path.exists(video_path):
                os.remove(video_path)
        except:
            pass
        
        if 'clips' not in locals() or not clips:
            try:
                cleanup_temp_files(str(session_dir))
            except:
                pass
        
        print(f"\n✗ Error processing video: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing video: {str(e)}")


@app.post("/explosion_detection")
async def detect_explosions(video: UploadFile = File(...)):
    """
    Explosion Detection using YOLO model
    
    Args:
        video: Video file
    
    Returns:
        JSON with session_id and clips information
    """
    video_path = None
    session_dir = None
    
    try:
        print(f"\n{'='*70}")
        print("EXPLOSION DETECTION ENDPOINT - YOLO PROCESSING")
        print(f"{'='*70}")
        
        # Validate video file
        if not allowed_file(video.filename, config.ALLOWED_EXTENSIONS):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(config.ALLOWED_EXTENSIONS)}"
            )
        
        if explosion_model is None:
            raise HTTPException(status_code=500, detail="Explosion detection model not loaded")
        
        # Generate session ID
        session_id = generate_session_id()
        
        # Save uploaded video
        video_path = config.TEMP_DIR / f"{session_id}_{video.filename}"
        save_uploaded_file(video, video_path)
        print(f"Video saved: {video_path}")
        
        # Create session directory
        session_dir = Path(config.CLIPS_DIR) / session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        
        # Check if this footage should be cached and already has cached data
        cached_data = None
        if should_cache_footage(video.filename):
            print(f"\n[CACHE CHECK] Checking cache for {video.filename}...")
            cached_data = get_cached_clips(video.filename, 'explosion', session_id)
        
        if cached_data:
            # Use cached clips
            print(f"✓ Using cached clips for {video.filename}")
            clips = cached_data['clips_data']
        else:
            # Step 1: Process video with YOLO explosion detection
            print("\n🔥 Processing video with YOLO explosion detection...")
            detections = process_video_for_explosions(
                str(video_path),
                explosion_model,
                threshold=config.EXPLOSION_DETECTION_THRESHOLD,
                frame_skip=config.EXPLOSION_FRAME_SKIP
            )
        
        if not cached_data and not detections:
            print("\n✓ No explosions detected in video")
            os.remove(video_path)
            return JSONResponse(content={
                "session_id": session_id,
                "status": "no_explosions_detected",
                "message": "No explosions detected in the video",
                "video_filename": video.filename,
                "processed_at": datetime.now().isoformat(),
                "total_clips_detected": 0,
                "clips": []
            })
        
        if not cached_data:
            print(f"✓ Found {len(detections)} explosion detection(s)")
            
            # Step 2: Extract clips around detections
            print("\n✂️ Extracting explosion clips...")
            clips = extract_explosion_clips(
                str(video_path),
                detections,
                str(session_dir),
                yolo_model=explosion_model
            )
            
            # Cache the clips if this is a test footage
            if should_cache_footage(video.filename):
                print(f"\n[CACHE] Saving clips for future use...")
                cache_detection_results(video.filename, 'explosion', clips)
        
        # Step 3: Prepare response with clips
        results = []
        for idx, clip in enumerate(clips, 1):
            clip_filename = clip['filename']
            clip_url = f"/clips/{session_id}/{clip_filename}"
            
            results.append({
                "clip_number": idx,
                "filename": clip_filename,
                "clip_url": clip_url,
                "timestamp": clip['timestamp'],
                "yolo_confidence": clip['confidence']
            })
        
        # Store session data
        sessions_db[session_id] = {
            "session_id": session_id,
            "detection_type": "explosion",
            "status": "clips_ready",
            "video_filename": video.filename,
            "processed_at": datetime.now().isoformat(),
            "clips_directory": str(session_dir),
            "total_clips_detected": len(clips),
            "verified_explosions": 0,
            "clips_data": clips,
            "results": results
        }
        
        # Cleanup temp video
        os.remove(video_path)
        
        print(f"\n{'='*70}")
        print(f"✓ YOLO explosion detection complete! Session: {session_id}")
        print(f"✓ {len(clips)} clips extracted and ready")
        print(f"{'='*70}\n")
        
        return JSONResponse(content={
            "session_id": session_id,
            "status": "clips_ready",
            "detection_type": "explosion",
            "message": "YOLO explosion detection complete. Clips ready.",
            "video_filename": video.filename,
            "processed_at": datetime.now().isoformat(),
            "total_clips_detected": len(clips),
            "clips_ready": True,
            "verification_started": False,
            "clips": results
        })
        
    except Exception as e:
        # Clean up on error
        try:
            if video_path and os.path.exists(video_path):
                os.remove(video_path)
        except:
            pass
        
        if 'clips' not in locals() or not clips:
            try:
                cleanup_temp_files(str(session_dir))
            except:
                pass
        
        print(f"\n✗ Error processing video: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing video: {str(e)}")


@app.post("/violence_detection")
async def detect_violence(video: UploadFile = File(...)):
    """
    Violence Detection using dual YOLO models (fight + pose)
    
    Args:
        video: Video file
    
    Returns:
        JSON with session_id and clips information
    """
    video_path = None
    session_dir = None
    
    try:
        print(f"\n{'='*70}")
        print("VIOLENCE DETECTION ENDPOINT - DUAL YOLO PROCESSING")
        print(f"{'='*70}")
        
        # Validate video file
        if not allowed_file(video.filename, config.ALLOWED_EXTENSIONS):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(config.ALLOWED_EXTENSIONS)}"
            )
        
        if violence_fight_model is None or violence_pose_model is None:
            raise HTTPException(status_code=500, detail="Violence detection models not loaded")
        
        # Generate session ID
        session_id = generate_session_id()
        
        # Save uploaded video
        video_path = config.TEMP_DIR / f"{session_id}_{video.filename}"
        save_uploaded_file(video, video_path)
        print(f"Video saved: {video_path}")
        
        # Create session directory
        session_dir = Path(config.CLIPS_DIR) / session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        
        # Check if this footage should be cached and already has cached data
        cached_data = None
        if should_cache_footage(video.filename):
            print(f"\n[CACHE CHECK] Checking cache for {video.filename}...")
            cached_data = get_cached_clips(video.filename, 'violence', session_id)
        
        if cached_data:
            # Use cached clips
            print(f"✓ Using cached clips for {video.filename}")
            clips = cached_data['clips_data']
        else:
            # Step 1: Process video with dual YOLO violence detection
            print("\n⚠️ Processing video with dual YOLO violence detection...")
            detections = process_video_for_violence(
                str(video_path),
                violence_fight_model,
                violence_pose_model,
                threshold=config.VIOLENCE_DETECTION_THRESHOLD,
                frame_skip=config.VIOLENCE_FRAME_SKIP
            )
        
        if not cached_data and not detections:
            print("\n✓ No violence detected in video")
            os.remove(video_path)
            return JSONResponse(content={
                "session_id": session_id,
                "status": "no_violence_detected",
                "message": "No violence detected in the video",
                "video_filename": video.filename,
                "processed_at": datetime.now().isoformat(),
                "total_clips_detected": 0,
                "clips": []
            })
        
        if not cached_data:
            print(f"✓ Found {len(detections)} violence detection(s)")
            
            # Step 2: Extract clips around detections
            print("\n✂️ Extracting violence clips...")
            clips = extract_violence_clips(
                str(video_path),
                detections,
                str(session_dir),
                fight_model=violence_fight_model,
                pose_model=violence_pose_model
            )
            
            # Cache the clips if this is a test footage
            if should_cache_footage(video.filename):
                print(f"\n[CACHE] Saving clips for future use...")
                cache_detection_results(video.filename, 'violence', clips)
        
        # Step 3: Prepare response with clips
        results = []
        for idx, clip in enumerate(clips, 1):
            clip_filename = clip['filename']
            clip_url = f"/clips/{session_id}/{clip_filename}"
            
            results.append({
                "clip_number": idx,
                "filename": clip_filename,
                "clip_url": clip_url,
                "timestamp": clip['timestamp'],
                "yolo_confidence": clip['confidence']
            })
        
        # Store session data
        sessions_db[session_id] = {
            "session_id": session_id,
            "detection_type": "violence",
            "status": "clips_ready",
            "video_filename": video.filename,
            "processed_at": datetime.now().isoformat(),
            "clips_directory": str(session_dir),
            "total_clips_detected": len(clips),
            "verified_violence": 0,
            "clips_data": clips,
            "results": results
        }
        
        # Cleanup temp video
        os.remove(video_path)
        
        print(f"\n{'='*70}")
        print(f"✓ YOLO violence detection complete! Session: {session_id}")
        print(f"✓ {len(clips)} clips extracted and ready")
        print(f"{'='*70}\n")
        
        return JSONResponse(content={
            "session_id": session_id,
            "status": "clips_ready",
            "detection_type": "violence",
            "message": "YOLO violence detection complete. Clips ready.",
            "video_filename": video.filename,
            "processed_at": datetime.now().isoformat(),
            "total_clips_detected": len(clips),
            "clips_ready": True,
            "verification_started": False,
            "clips": results
        })
        
    except Exception as e:
        # Clean up on error
        try:
            if video_path and os.path.exists(video_path):
                os.remove(video_path)
        except:
            pass
        
        if 'clips' not in locals() or not clips:
            try:
                cleanup_temp_files(str(session_dir))
            except:
                pass
        
        print(f"\n✗ Error processing video: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing video: {str(e)}")

async def serve_clip(session_id: str, filename: str):
    """
    Serve clip video file
    
    Args:
        session_id: Session identifier
        filename: Clip filename
    
    Returns:
        Video file stream
    """
    clip_path = config.CLIPS_DIR / session_id / filename
    
    if not clip_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Clip not found: {filename}"
        )
    
    return FileResponse(
        path=str(clip_path),
        media_type="video/mp4",
        filename=filename
    )


@app.post("/gemini_verification/{session_id}")
async def start_gemini_verification(session_id: str):
    """
    Verify clips with Gemini AI (works for both accident and weapon detection)
    
    Args:
        session_id: Session identifier from /accident_detection or /weapon_detection
    
    Returns:
        JSON with complete verification results
    """
    if session_id not in sessions_db:
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )
    
    session_data = sessions_db[session_id]
    detection_type = session_data.get('detection_type', 'accident')  # Default to accident for backward compatibility
    
    # Check if already completed
    if session_data['status'] == 'completed':
        verified_key_map = {
            'weapon': 'verified_weapons',
            'explosion': 'verified_explosions',
            'violence': 'verified_violences',
            'accident': 'verified_accidents'
        }
        verified_key = verified_key_map.get(detection_type, 'verified_accidents')
        return JSONResponse(content={
            "session_id": session_id,
            "status": "completed",
            "detection_type": detection_type,
            "message": "Verification already completed",
            "video_filename": session_data['video_filename'],
            "total_clips": session_data['total_clips_detected'],
            "verified_count": session_data.get(verified_key, 0),
            "results": session_data['results']
        })
    
    print(f"\n{'='*70}")
    print(f"GEMINI VERIFICATION - Session: {session_id} (Type: {detection_type})")
    print(f"{'='*70}")
    
    if not config.GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Gemini API key not configured"
        )
    
    # Check if we have cached Gemini results for this footage
    video_filename = session_data['video_filename']
    clips = session_data['clips_data']  # Always get clips from session
    cached_results = None
    
    if should_cache_footage(video_filename):
        print(f"\n[CACHE CHECK] Checking Gemini cache for {video_filename}...")
        cached_results = get_cached_gemini_verification(video_filename, detection_type, session_data)
    
    if cached_results:
        # Use cached Gemini verification results
        print(f"✓ Using cached Gemini results for {video_filename}")
        results = cached_results
        
        # Count verified items based on detection type
        if detection_type == 'weapon':
            verified_count = sum(1 for r in results if r.get('is_weapon_incident', False))
        elif detection_type == 'explosion':
            verified_count = sum(1 for r in results if r.get('is_explosion', False))
        elif detection_type == 'violence':
            verified_count = sum(1 for r in results if r.get('is_violence', False))
        else:  # accident
            verified_count = sum(1 for r in results if r.get('is_accident', False))
    else:
        # Process with actual Gemini API
        results = []
        verified_count = 0
    
        # Process each clip synchronously
        for idx, clip in enumerate(clips, 1):
            try:
                print(f"\nVerifying clip {idx}/{len(clips)}...")
                
                # Pass detection type to Gemini verifier
                result = verify_with_gemini(clip['path'], config.GEMINI_API_KEY, detection_type=detection_type)
            
                if detection_type == 'weapon':
                    clip_result = {
                        "clip_number": idx,
                        "filename": clip['filename'],
                        "clip_url": f"{BASE_URL}/clips/{session_id}/{clip['filename']}",
                        "timestamp": clip['timestamp'],
                        "yolo_confidence": clip['confidence'],
                        "detected_classes": clip.get('classes', []),
                        "verification_status": "completed",
                        "is_weapon_incident": result.get('is_weapon_incident', False),
                        "WEAPON_DETECTED": result.get('WEAPON_DETECTED', 'UNKNOWN'),
                        "THREAT_LEVEL": result.get('THREAT_LEVEL', 'UNKNOWN'),
                        "DESCRIPTION": result['DESCRIPTION']
                    }
                    
                    if result.get('is_weapon_incident', False):
                        verified_count += 1
                    
                    print(f"✓ Clip {idx}: {result.get('WEAPON_DETECTED', 'N/A')} (Threat: {result.get('THREAT_LEVEL', 'N/A')})")
            
                elif detection_type == 'explosion':
                    clip_result = {
                        "clip_number": idx,
                        "filename": clip['filename'],
                        "clip_url": f"{BASE_URL}/clips/{session_id}/{clip['filename']}",
                        "timestamp": clip['timestamp'],
                        "yolo_confidence": clip['confidence'],
                        "detected_classes": clip.get('classes', []),
                        "verification_status": "completed",
                        "is_explosion": result.get('is_explosion', False),
                        "EXPLOSION_DETECTED": result.get('EXPLOSION_DETECTED', 'UNKNOWN'),
                        "SEVERITY": result.get('SEVERITY', 'UNKNOWN'),
                        "DESCRIPTION": result['DESCRIPTION']
                    }
                    
                    if result.get('is_explosion', False):
                        verified_count += 1
                    
                    print(f"✓ Clip {idx}: {result.get('EXPLOSION_DETECTED', 'N/A')} (Severity: {result.get('SEVERITY', 'N/A')})")
            
                elif detection_type == 'violence':
                    clip_result = {
                        "clip_number": idx,
                        "filename": clip['filename'],
                        "clip_url": f"{BASE_URL}/clips/{session_id}/{clip['filename']}",
                        "timestamp": clip['timestamp'],
                        "yolo_confidence": clip.get('confidence', 0),
                        "verification_status": "completed",
                        "is_violence": result.get('is_violence', False),
                        "VIOLENCE_DETECTED": result.get('VIOLENCE_DETECTED', 'UNKNOWN'),
                        "SEVERITY": result.get('SEVERITY', 'UNKNOWN'),
                        "DESCRIPTION": result['DESCRIPTION']
                    }
                    
                    if result.get('is_violence', False):
                        verified_count += 1
                    
                    print(f"✓ Clip {idx}: {result.get('VIOLENCE_DETECTED', 'N/A')} (Severity: {result.get('SEVERITY', 'N/A')})")
            
                else:  # accident
                    clip_result = {
                        "clip_number": idx,
                        "filename": clip['filename'],
                        "clip_url": f"{BASE_URL}/clips/{session_id}/{clip['filename']}",
                        "timestamp": clip['timestamp'],
                        "cnn_confidence": clip['confidence'],
                        "verification_status": "completed",
                        "is_accident": result['is_accident'],
                        "ACCIDENT": result['ACCIDENT'],
                        "SEVERITY": result['SEVERITY'],
                        "DESCRIPTION": result['DESCRIPTION']
                    }
                    
                    if result['is_accident']:
                        verified_count += 1
                    
                    print(f"✓ Clip {idx}: {result['ACCIDENT']} (Severity: {result['SEVERITY']})")
            
                results.append(clip_result)
            
            except Exception as e:
                print(f"✗ Error verifying clip {idx}: {str(e)}")
                
                if detection_type in ['weapon', 'explosion', 'violence']:
                    clip_result = {
                        "clip_number": idx,
                        "filename": clip['filename'],
                        "clip_url": f"{BASE_URL}/clips/{session_id}/{clip['filename']}",
                        "timestamp": clip['timestamp'],
                        "yolo_confidence": clip.get('confidence', 0),
                        "detected_classes": clip.get('classes', []),
                        "verification_status": "failed",
                        "verification_error": str(e)
                    }
                else:
                    clip_result = {
                        "clip_number": idx,
                        "filename": clip['filename'],
                        "clip_url": f"{BASE_URL}/clips/{session_id}/{clip['filename']}",
                        "timestamp": clip['timestamp'],
                        "cnn_confidence": clip['confidence'],
                        "verification_status": "failed",
                        "verification_error": str(e)
                    }
                
                results.append(clip_result)
        
        # Cache the Gemini results if this is a test footage
        if should_cache_footage(video_filename):
            print(f"\n[CACHE] Saving Gemini verification results for future use...")
            cache_gemini_results(video_filename, detection_type, results, verified_count)
    
    # Update session
    sessions_db[session_id]['status'] = 'completed'
    if detection_type == 'weapon':
        sessions_db[session_id]['verified_weapons'] = verified_count
    elif detection_type == 'explosion':
        sessions_db[session_id]['verified_explosions'] = verified_count
    elif detection_type == 'violence':
        sessions_db[session_id]['verified_violences'] = verified_count
    else:
        sessions_db[session_id]['verified_accidents'] = verified_count
    sessions_db[session_id]['results'] = results
    
    print(f"\n{'='*70}")
    print(f"✓ Gemini verification completed!")
    print(f"✓ Verified {detection_type}s: {verified_count}/{len(clips)}")
    print(f"{'='*70}\n")
    
    return JSONResponse(content={
        "session_id": session_id,
        "status": "completed",
        "detection_type": detection_type,
        "message": "Gemini verification completed successfully",
        "video_filename": session_data['video_filename'],
        "processed_at": session_data['processed_at'],
        "total_clips": len(clips),
        "verified_count": verified_count,
        "verified_accidents": verified_count if detection_type == 'accident' else session_data.get('verified_accidents', 0),
        "verified_weapons": verified_count if detection_type == 'weapon' else session_data.get('verified_weapons', 0),
        "verified_explosions": verified_count if detection_type == 'explosion' else session_data.get('verified_explosions', 0),
        "verified_violences": verified_count if detection_type == 'violence' else session_data.get('verified_violences', 0),
        "results": results
    })


@app.get("/cache_info")
async def get_cache_information():
    """
    Get information about cached test footages
    
    Returns:
        JSON with cache statistics and entries
    """
    try:
        cache_info = get_cache_info()
        return JSONResponse(content=cache_info)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving cache info: {str(e)}")


@app.delete("/cache")
async def clear_cache_endpoint(filename: str = None, detection_type: str = None):
    """
    Clear cache for specific footage or all cache
    
    Args:
        filename: Optional - specific footage filename to clear
        detection_type: Optional - specific detection type to clear (accident, weapon, explosion, violence)
    
    Returns:
        JSON with success message
    """
    try:
        if filename and detection_type:
            clear_cache(filename, detection_type)
            return JSONResponse(content={
                "message": f"Cache cleared for {filename} ({detection_type})",
                "success": True
            })
        else:
            clear_cache()
            return JSONResponse(content={
                "message": "All cache cleared",
                "success": True
            })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing cache: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=config.API_PORT)
