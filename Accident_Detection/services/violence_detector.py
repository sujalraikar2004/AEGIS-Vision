"""
Violence Detection Service - Detects violence using dual YOLO models (pose + fight)
"""
import os
import cv2
import subprocess
import numpy as np
from ultralytics import YOLO
from tqdm import tqdm

# COCO-17 skeleton for pose visualization
EDGES = [
    (0,1),(0,2),(1,3),(2,4),
    (5,6),(5,7),(7,9),(6,8),(8,10),
    (5,11),(6,12),(11,12),
    (11,13),(13,15),(12,14),(14,16)
]

COLORS = [
    (130, 190, 190), (120, 140, 200), (120, 180, 140),
    (220, 120, 120), (200, 190, 130), (190, 130, 180),
]


def safe_first(res):
    """Return the first element of a list/tuple or None if empty."""
    if isinstance(res, (list, tuple)) and len(res) > 0:
        return res[0]
    return None


def draw_pose(frame, pose, pid, width, height):
    """Draw skeleton keypoints on frame"""
    color = COLORS[pid % len(COLORS)]
    h, w, _ = frame.shape
    
    pts = []
    for x, y, c in pose:
        if c < 0.3:
            pts.append(None)
        else:
            pts.append((int(x * w), int(y * h)))
    
    for i, j in EDGES:
        if pts[i] and pts[j]:
            cv2.line(frame, pts[i], pts[j], color, 2)
    
    for p in pts:
        if p:
            cv2.circle(frame, p, 3, color, -1)


def process_video_for_violence(video_path, fight_model, pose_model, threshold=0.3, frame_skip=5):
    """
    Process video to detect violence
    
    Returns:
        List of violence detections with timestamps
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
    
    pbar = tqdm(total=total_frames, desc="Detecting violence")
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # Process every Nth frame
        if frame_idx % frame_skip == 0:
            # Run fight detection
            results = fight_model.predict(frame, conf=threshold, verbose=False)
            result = safe_first(results)
            if result is None:
                frame_idx += 1
                pbar.update(1)
                continue
            
            # Check if violence detected (class 1 = fight)
            violence_detected = False
            max_conf = 0.0
            
            if result.boxes is not None and len(result.boxes) > 0:
                for box in result.boxes:
                    if int(box.cls) == 1:  # Fight class
                        conf = float(box.conf)
                        if conf > max_conf:
                            max_conf = conf
                            violence_detected = True
            
            if violence_detected:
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
    
    print(f"✓ Found {len(merged_detections)} potential violence incident(s)")
    return merged_detections


def extract_violence_clips(video_path, detections, output_dir, fight_model=None, pose_model=None):
    """Extract video clips around detected violence with pose and fight annotations"""
    os.makedirs(output_dir, exist_ok=True)
    
    if not detections:
        return []
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("✗ Could not reopen video for clip extraction")
        return []
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    saved_clips = []
    
    print(f"Extracting {len(detections)} violence clip(s)...")
    
    for idx, det in enumerate(detections):
        clip_name = f"violence_{idx+1:04d}.mp4"
        clip_path = os.path.join(output_dir, clip_name)
        
        start_frame = int(det['clip_start'] * fps)
        end_frame = int(det['clip_end'] * fps)
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

        # Prefer mp4v; avoid openh264 on Windows to prevent codec errors
        writer = None
        for fourcc in [cv2.VideoWriter_fourcc(*'mp4v'), cv2.VideoWriter_fourcc(*'MJPG')]:
            writer = cv2.VideoWriter(clip_path, fourcc, fps, (width, height))
            if writer.isOpened():
                break
        if writer is None or not writer.isOpened():
            print(f"  ✗ Failed to create VideoWriter for {clip_name}, skipping this clip")
            continue

        frames_to_write = max(0, end_frame - start_frame)
        if frames_to_write <= 0:
            print(f"  ⚠ Zero-length clip window for {clip_name}, skipping")
            writer.release()
            continue

        try:
            for _ in range(frames_to_write):
                ret, frame = cap.read()
                if not ret:
                    break

                if fight_model is not None:
                    try:
                        f_results = fight_model.predict(frame, conf=0.3, verbose=False)
                        f0 = safe_first(f_results)
                        if f0 is not None and hasattr(f0, 'boxes') and f0.boxes is not None:
                            for box in f0.boxes:
                                if int(box.cls) == 1 and len(box.xyxy) > 0:
                                    conf = float(box.conf)
                                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                                    cv2.putText(frame, f"Fight {conf:.2f}", (x1, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                    except (IndexError, AttributeError, ValueError) as e:
                        pass  # Skip frame if prediction fails

                if pose_model is not None:
                    try:
                        p_results = pose_model.predict(frame, conf=0.3, verbose=False)
                        p0 = safe_first(p_results)
                        if p0 is not None and hasattr(p0, 'keypoints') and p0.keypoints is not None:
                            kpts = p0.keypoints.data.cpu().numpy()
                            if len(kpts) > 0 and kpts.shape[-1] >= 2:
                                for pid, pose in enumerate(kpts):
                                    if len(pose) > 0:
                                        pose_norm = pose.copy()
                                        pose_norm[:, 0] /= width
                                        pose_norm[:, 1] /= height
                                        draw_pose(frame, pose_norm, pid, width, height)
                    except (IndexError, AttributeError, ValueError) as e:
                        pass  # Skip frame if pose detection fails

                writer.write(frame)
        finally:
            writer.release()

        # Re-encode with ffmpeg for web compatibility
        temp_path = clip_path
        web_path = clip_path.replace('.mp4', '_web.mp4')
        try:
            result = subprocess.run([
                'ffmpeg', '-i', temp_path,
                '-vcodec', 'libx264', '-preset', 'fast', '-crf', '23',
                '-y', web_path
            ], capture_output=True, text=True, timeout=30)

            if result.returncode == 0 and os.path.exists(web_path):
                os.remove(temp_path)
                os.rename(web_path, temp_path)
                print(f"  ✓ Re-encoded to H.264: {clip_name}")
            else:
                print(f"  ⚠ FFmpeg re-encode failed: {clip_name}")
        except (FileNotFoundError, subprocess.TimeoutExpired):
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
