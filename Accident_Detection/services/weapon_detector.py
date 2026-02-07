"""
Weapon Detection Service - Detects weapons using YOLOv8 model
"""
import os
import cv2
import subprocess
from ultralytics import YOLO
from tqdm import tqdm


def process_video_for_weapons(video_path, model, threshold=0.30, frame_skip=5, clip_duration=5):
    """
    Process video to detect weapons (guns, knives, robbery activity)
    
    Args:
        video_path: Path to video file
        model: YOLO model for weapon detection
        threshold: Confidence threshold for detections
        frame_skip: Process every Nth frame
        clip_duration: Duration of clips to extract (seconds)
    
    Returns:
        List of weapon detections with timestamps
    """
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    detections = []
    frame_idx = 0
    
    print(f"Processing video for weapons: {os.path.basename(video_path)}")
    print(f"Total frames: {total_frames}, FPS: {fps}")
    
    pbar = tqdm(total=total_frames, desc="Detecting weapons")
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # Process every Nth frame
        if frame_idx % frame_skip == 0:
            # Run YOLO detection
            results = model.predict(frame, conf=threshold, verbose=False)
            result = results[0]
            
            # Check if any weapons detected
            if len(result.boxes) > 0:
                timestamp = frame_idx / fps
                
                # Get detection details
                detected_classes = []
                max_confidence = 0.0
                
                for box in result.boxes:
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    class_name = result.names[class_id]
                    
                    detected_classes.append({
                        'class': class_name,
                        'confidence': confidence
                    })
                    
                    if confidence > max_confidence:
                        max_confidence = confidence
                
                detections.append({
                    'frame': frame_idx,
                    'timestamp': timestamp,
                    'confidence': max_confidence,
                    'detected_objects': detected_classes,
                    'clip_start': max(0, timestamp - clip_duration),
                    'clip_end': min(total_frames / fps, timestamp + clip_duration)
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
                # Merge detected objects
                if det['confidence'] > current['confidence']:
                    current = det
            else:
                merged_detections.append(current)
                current = det
        merged_detections.append(current)
    
    print(f"✓ Found {len(merged_detections)} potential weapon detection(s)")
    return merged_detections


def extract_weapon_clips(video_path, detections, output_dir, yolo_model=None):
    """
    Extract video clips around detected weapons with YOLO annotations
    
    Args:
        video_path: Path to source video
        detections: List of detection dictionaries
        output_dir: Directory to save clips
        yolo_model: YOLO model for frame-by-frame annotation
    
    Returns:
        List of extracted clip information
    """
    os.makedirs(output_dir, exist_ok=True)
    
    if not detections:
        return []
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    saved_clips = []
    
    for idx, detection in enumerate(detections, 1):
        clip_start = detection['clip_start']
        clip_end = detection['clip_end']
        timestamp = detection['timestamp']
        
        # Set video to start frame
        cap.set(cv2.CAP_PROP_POS_MSEC, clip_start * 1000)
        
        # Create clip filename
        clip_filename = f"weapon_{idx:04d}.mp4"
        clip_path = os.path.join(output_dir, clip_filename)
        
        # Initialize video writer with H.264 codec for web compatibility
        fourcc_options = [
            cv2.VideoWriter_fourcc(*'avc1'),  # H.264 - best web compatibility
            cv2.VideoWriter_fourcc(*'H264'),  # Alternative H.264
            cv2.VideoWriter_fourcc(*'X264'),  # Another H.264 variant
            cv2.VideoWriter_fourcc(*'mp4v')   # Fallback
        ]
        
        out = None
        for fourcc in fourcc_options:
            out = cv2.VideoWriter(clip_path, fourcc, fps, (width, height))
            if out.isOpened():
                break
        
        if not out or not out.isOpened():
            print(f"Warning: Could not initialize video writer with H.264, using default")
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(clip_path, fourcc, fps, (width, height))
        
        # Extract frames with YOLO re-detection and annotation
        current_time = clip_start
        frame_count = 0
        
        while current_time < clip_end:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Run YOLO on this frame to get bounding boxes if model available
            if yolo_model is not None:
                results = yolo_model.predict(frame, conf=0.30, verbose=False)
                result = results[0]
                
                # Draw bounding boxes
                for box in result.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    conf = float(box.conf[0])
                    class_id = int(box.cls[0])
                    class_name = result.names[class_id]
                    
                    # Draw rectangle (green for weapons)
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    
                    # Draw label with confidence
                    label = f"{class_name}: {conf:.2f}"
                    label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
                    cv2.rectangle(frame, (x1, y1 - label_size[1] - 8), 
                                 (x1 + label_size[0] + 4, y1), (0, 255, 0), -1)
                    cv2.putText(frame, label, (x1 + 2, y1 - 4), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
            else:
                # Fallback: Draw annotation based on detection data
                if detection['detected_objects']:
                    # Create text annotation from detection
                    text = ", ".join([f"{obj['class']}: {obj['confidence']:.2f}" 
                                    for obj in detection['detected_objects'][:3]])
                    font = cv2.FONT_HERSHEY_SIMPLEX
                    font_scale = 1.0
                    font_thickness = 2
                    text_color = (0, 255, 0)  # Green
                    
                    text_size = cv2.getTextSize(text, font, font_scale, font_thickness)[0]
                    text_x = 20
                    text_y = 40
                    
                    # Add black background for text
                    cv2.rectangle(frame, 
                                 (text_x - 5, text_y - text_size[1] - 5),
                                 (text_x + text_size[0] + 5, text_y + 5),
                                 (0, 0, 0), -1)
                    
                    # Add text
                    cv2.putText(frame, text, (text_x, text_y), font, 
                               font_scale, text_color, font_thickness)
                    
                    # Add overall confidence box
                    conf_text = f"Max Confidence: {detection['confidence']:.2%}"
                    conf_size = cv2.getTextSize(conf_text, font, font_scale, font_thickness)[0]
                    conf_x = width - conf_size[0] - 20
                    conf_y = 40
                    
                    cv2.rectangle(frame, 
                                 (conf_x - 5, conf_y - conf_size[1] - 5),
                                 (conf_x + conf_size[0] + 5, conf_y + 5),
                                 (0, 0, 0), -1)
                    cv2.putText(frame, conf_text, (conf_x, conf_y), font, 
                               font_scale, text_color, font_thickness)
            
            out.write(frame)
            current_time = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0
            frame_count += 1
        
        out.release()
        
        # Re-encode with ffmpeg for web compatibility
        temp_path = clip_path
        web_path = clip_path.replace('.mp4', '_web.mp4')
        
        try:
            # Use ffmpeg to convert to H.264 web-compatible format
            result = subprocess.run([
                'ffmpeg', '-i', temp_path,
                '-vcodec', 'libx264',
                '-preset', 'fast',
                '-crf', '23',
                '-y',  # Overwrite output
                web_path
            ], capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and os.path.exists(web_path):
                # Replace original with web version
                os.remove(temp_path)
                os.rename(web_path, temp_path)
                print(f"  ✓ Re-encoded to H.264: {clip_filename}")
            else:
                print(f"  ⚠ FFmpeg re-encode failed, using original: {clip_filename}")
        except (FileNotFoundError, subprocess.TimeoutExpired) as e:
            print(f"  ⚠ FFmpeg not available or timeout, using original codec: {clip_filename}")
        except Exception as e:
            print(f"  ⚠ Re-encode error: {str(e)}")
        
        saved_clips.append({
            'filename': clip_filename,
            'path': clip_path,
            'timestamp': f"{int(timestamp // 60):02d}:{int(timestamp % 60):02d}",
            'confidence': detection['confidence'],
            'classes': [obj['class'] for obj in detection['detected_objects']]
        })
        
        print(f"✓ Extracted clip {idx}: {clip_filename}")
    
    cap.release()
    
    print(f"✓ Total clips extracted: {len(saved_clips)}")
    return saved_clips
