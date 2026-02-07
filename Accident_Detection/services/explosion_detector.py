"""
Explosion Detection Service - Detects explosions using YOLO model
"""
import os
import cv2
import subprocess
from ultralytics import YOLO
from tqdm import tqdm


def process_video_for_explosions(video_path, model, threshold=0.4, frame_skip=5):
    """
    Process video to detect explosions
    
    Returns:
        List of explosion detections with timestamps
    """
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    detections = []
    frame_idx = 0
    
    print(f"Processing video: {os.path.basename(video_path)}")
    print(f"Total frames: {total_frames}, FPS: {fps}")
    
    pbar = tqdm(total=total_frames, desc="Detecting explosions")
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # Process every Nth frame
        if frame_idx % frame_skip == 0:
            # Run YOLO detection
            results = model.predict(frame, conf=threshold, verbose=False)
            result = results[0]
            
            # Check if explosion/threat detected
            if result.boxes is not None and len(result.boxes) > 0:
                max_conf = float(result.boxes.conf.max().item())
                timestamp = frame_idx / fps
                
                detections.append({
                    'frame': frame_idx,
                    'timestamp': timestamp,
                    'confidence': max_conf,
                    'clip_start': max(0, timestamp - 5),
                    'clip_end': min(total_frames / fps, timestamp + 5)
                })
        
        frame_idx += 1
        pbar.update(1)
    
    cap.release()
    pbar.close()
    
    # Merge nearby detections (within 3 seconds)
    merged_detections = []
    if detections:
        current = detections[0]
        for det in detections[1:]:
            if det['timestamp'] - current['timestamp'] < 3.0:
                if det['confidence'] > current['confidence']:
                    current = det
            else:
                merged_detections.append(current)
                current = det
        merged_detections.append(current)
    
    print(f"✓ Found {len(merged_detections)} potential explosion(s)")
    return merged_detections


def extract_explosion_clips(video_path, detections, output_dir, yolo_model=None):
    """Extract video clips around detected explosions with YOLO annotations"""
    os.makedirs(output_dir, exist_ok=True)
    
    if not detections:
        return []
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    saved_clips = []
    
    print(f"Extracting {len(detections)} explosion clip(s)...")
    
    for idx, det in enumerate(detections):
        clip_name = f"explosion_{idx+1:04d}.mp4"
        clip_path = os.path.join(output_dir, clip_name)
        
        # Set video to start position
        start_frame = int(det['clip_start'] * fps)
        end_frame = int(det['clip_end'] * fps)
        
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        
        # Create video writer with H.264 codec
        fourcc_options = [
            cv2.VideoWriter_fourcc(*'avc1'),
            cv2.VideoWriter_fourcc(*'H264'),
            cv2.VideoWriter_fourcc(*'X264'),
            cv2.VideoWriter_fourcc(*'mp4v')
        ]
        
        out = None
        for fourcc in fourcc_options:
            out = cv2.VideoWriter(clip_path, fourcc, fps, (width, height))
            if out.isOpened():
                break
        
        if not out or not out.isOpened():
            print(f"Warning: Could not initialize video writer, using default")
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(clip_path, fourcc, fps, (width, height))
        
        # Write frames with YOLO annotations
        for _ in range(end_frame - start_frame):
            ret, frame = cap.read()
            if not ret:
                break
            
            # Run YOLO for annotations if model available
            if yolo_model is not None:
                results = yolo_model.predict(frame, conf=0.4, verbose=False)
                # Use YOLO's built-in plotting
                annotated_frame = results[0].plot()
                out.write(annotated_frame)
            else:
                out.write(frame)
        
        out.release()
        
        # Re-encode with ffmpeg for web compatibility
        temp_path = clip_path
        web_path = clip_path.replace('.mp4', '_web.mp4')
        
        try:
            result = subprocess.run([
                'ffmpeg', '-i', temp_path,
                '-vcodec', 'libx264',
                '-preset', 'fast',
                '-crf', '23',
                '-y',
                web_path
            ], capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and os.path.exists(web_path):
                os.remove(temp_path)
                os.rename(web_path, temp_path)
                print(f"  ✓ Re-encoded to H.264: {clip_name}")
            else:
                print(f"  ⚠ FFmpeg re-encode failed, using original: {clip_name}")
        except (FileNotFoundError, subprocess.TimeoutExpired) as e:
            print(f"  ⚠ FFmpeg not available: {clip_name}")
        except Exception as e:
            print(f"  ⚠ Re-encode error: {str(e)}")
        
        saved_clips.append({
            'path': clip_path,
            'filename': clip_name,
            'timestamp': det['timestamp'],
            'confidence': det['confidence']
        })
        print(f"  ✓ Saved: {clip_name}")
    
    cap.release()
    return saved_clips
