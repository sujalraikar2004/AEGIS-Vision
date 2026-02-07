"""
Video Processing Service - Detects accidents and extracts clips
"""
import os
import cv2
import torch
import subprocess
from PIL import Image
from tqdm import tqdm


def process_video(video_path, model, transform, device, threshold=0.7, frame_skip=2, clip_duration=5):
    """
    Process video to detect accidents
    
    Returns:
        List of accident detections with timestamps
    """
    model.eval()
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    detections = []
    frame_idx = 0
    
    print(f"Processing video: {os.path.basename(video_path)}")
    print(f"Total frames: {total_frames}, FPS: {fps}")
    
    pbar = tqdm(total=total_frames, desc="Detecting accidents")
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # Process every Nth frame
        if frame_idx % frame_skip == 0:
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(frame_rgb)
            
            # Preprocess
            image_tensor = transform(pil_image).unsqueeze(0).to(device)
            
            # Predict
            with torch.no_grad():
                output = model(image_tensor)
                probability = output.item()
            
            # Check if accident detected
            if probability > threshold:
                timestamp = frame_idx / fps
                detections.append({
                    'frame': frame_idx,
                    'timestamp': timestamp,
                    'confidence': probability,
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
                if det['confidence'] > current['confidence']:
                    current = det
            else:
                merged_detections.append(current)
                current = det
        merged_detections.append(current)
    
    print(f"✓ Found {len(merged_detections)} potential accident(s)")
    return merged_detections


def extract_accident_clips(video_path, detections, output_dir):
    """Extract video clips around detected accidents with red border annotation"""
    os.makedirs(output_dir, exist_ok=True)
    
    if not detections:
        return []
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    saved_clips = []
    
    print(f"Extracting {len(detections)} accident clip(s)...")
    
    for idx, det in enumerate(detections):
        clip_name = f"accident_{idx+1:04d}.mp4"
        clip_path = os.path.join(output_dir, clip_name)
        
        # Set video to start position
        start_frame = int(det['clip_start'] * fps)
        end_frame = int(det['clip_end'] * fps)
        
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        
        # Create video writer with H.264 codec for web compatibility
        # Try multiple codec options in order of preference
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
        
        # Write frames with annotations
        border_thickness = 8
        confidence_score = det['confidence']
        text = f"ACCIDENT - {confidence_score:.2%}"
        
        for _ in range(end_frame - start_frame):
            ret, frame = cap.read()
            if not ret:
                break
            
            # Add red border around frame
            cv2.rectangle(frame, (0, 0), (width - 1, height - 1), (0, 0, 255), border_thickness)
            
            # Add confidence text at top right
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.8
            font_thickness = 2
            text_color = (0, 0, 255)  # Red
            background_color = (0, 0, 0)  # Black background for text
            
            text_size = cv2.getTextSize(text, font, font_scale, font_thickness)[0]
            text_x = width - text_size[0] - 15
            text_y = 30
            
            # Add black background for text
            cv2.rectangle(frame, 
                         (text_x - 5, text_y - text_size[1] - 5),
                         (text_x + text_size[0] + 5, text_y + 5),
                         background_color, -1)
            
            # Add text
            cv2.putText(frame, text, (text_x, text_y), font, font_scale, text_color, font_thickness)
            
            out.write(frame)
        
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
                print(f"  ✓ Re-encoded to H.264: {clip_name}")
            else:
                print(f"  ⚠ FFmpeg re-encode failed, using original: {clip_name}")
        except (FileNotFoundError, subprocess.TimeoutExpired) as e:
            print(f"  ⚠ FFmpeg not available or timeout, using original codec: {clip_name}")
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
