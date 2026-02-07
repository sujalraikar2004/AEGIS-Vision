"""
Cache Manager Service - Handles caching for test footages
"""
import os
import json
import time
import shutil
from pathlib import Path
from datetime import datetime

# Test footage filenames that should be cached
CACHED_FOOTAGES = ['camera1.mp4', 'camera2.mp4', 'camera3.mp4', 'camera4.mp4']
CACHE_FILE = Path(__file__).parent.parent / 'storage' / 'footage_cache.json'
CACHE_DELAY_SECONDS = 5  # Delay before returning cached results


def normalize_filename(filename):
    """
    Normalize filename for comparison
    Handles variations like:
    - Camera 01.mp4 -> camera1.mp4
    - Camera 1.mp4 -> camera1.mp4
    - camera1.mp4 -> camera1.mp4
    - CAMERA01.mp4 -> camera1.mp4
    """
    normalized = filename.lower().replace(' ', '')  # lowercase and remove spaces
    # Replace 01, 02, 03, 04 with 1, 2, 3, 4
    normalized = normalized.replace('camera01.mp4', 'camera1.mp4')
    normalized = normalized.replace('camera02.mp4', 'camera2.mp4')
    normalized = normalized.replace('camera03.mp4', 'camera3.mp4')
    normalized = normalized.replace('camera04.mp4', 'camera4.mp4')
    return normalized


def should_cache_footage(filename):
    """Check if the footage should be cached based on filename"""
    normalized = normalize_filename(filename)
    is_cached = normalized in CACHED_FOOTAGES
    
    if is_cached:
        print(f"  ✓ [CACHE] '{filename}' (normalized: '{normalized}') is a test footage - will be cached")
    else:
        print(f"  ℹ [CACHE] '{filename}' (normalized: '{normalized}') is NOT a test footage - normal processing (no cache)")
        print(f"      Cacheable files are: {', '.join(CACHED_FOOTAGES)}")
    return is_cached


def get_cache_key(filename, detection_type):
    """Generate cache key from filename and detection type"""
    normalized = normalize_filename(filename)
    return f"{normalized}_{detection_type}"


def load_cache():
    """Load cache from JSON file"""
    if not CACHE_FILE.exists():
        return {}
    
    try:
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Warning: Could not load cache file: {e}")
        return {}


def save_cache(cache_data):
    """Save cache to JSON file"""
    try:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2, ensure_ascii=False)
        print(f"✓ Cache saved successfully")
    except Exception as e:
        print(f"Warning: Could not save cache file: {e}")


def get_cached_clips(filename, detection_type, session_id):
    """
    Retrieve cached clips for a footage
    Returns None if no cache exists or cache is invalid
    """
    if not should_cache_footage(filename):
        return None
    
    cache_key = get_cache_key(filename, detection_type)
    cache = load_cache()
    
    if cache_key not in cache:
        print(f"  No cache found for {filename} ({detection_type})")
        return None
    
    cached_data = cache[cache_key]
    
    # Check if clips still exist
    clips_exist = all(
        Path(clip['path']).exists() 
        for clip in cached_data.get('clips_data', [])
    )
    
    if not clips_exist:
        print(f"  Cache invalid - clips missing for {filename}")
        return None
    
    print(f"  ✓ Cache HIT for {filename} ({detection_type})")
    print(f"  Adding {CACHE_DELAY_SECONDS}s delay to simulate processing...")
    time.sleep(CACHE_DELAY_SECONDS)
    
    # Copy clips to new session directory
    new_clips = []
    session_dir = Path(__file__).parent.parent / 'storage' / 'clips' / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    
    for clip in cached_data['clips_data']:
        old_path = Path(clip['path'])
        if old_path.exists():
            new_filename = f"{detection_type}_clip_{len(new_clips) + 1}.mp4"
            new_path = session_dir / new_filename
            shutil.copy2(old_path, new_path)
            
            new_clip = clip.copy()
            new_clip['path'] = str(new_path)
            new_clip['filename'] = new_filename
            new_clips.append(new_clip)
    
    return {
        'clips_data': new_clips,
        'total_clips': len(new_clips)
    }


def get_cached_gemini_verification(filename, detection_type, session_data):
    """
    Retrieve cached Gemini verification results
    Returns None if no cache exists
    """
    if not should_cache_footage(filename):
        return None
    
    cache_key = get_cache_key(filename, detection_type)
    cache = load_cache()
    
    if cache_key not in cache or 'gemini_results' not in cache[cache_key]:
        print(f"  No Gemini cache found for {filename} ({detection_type})")
        return None
    
    print(f"  ✓ Gemini cache HIT for {filename} ({detection_type})")
    print(f"  Adding {CACHE_DELAY_SECONDS}s delay to simulate verification...")
    time.sleep(CACHE_DELAY_SECONDS)
    
    cached_gemini = cache[cache_key]['gemini_results']
    
    # Map cached results to current session clips
    results = []
    clips_data = session_data.get('clips_data', [])
    
    for idx, (clip, cached_result) in enumerate(zip(clips_data, cached_gemini), 1):
        result = cached_result.copy()
        result['clip_number'] = idx
        result['filename'] = clip['filename']
        result['clip_url'] = f"/clips/{session_data['session_id']}/{clip['filename']}"
        result['timestamp'] = clip['timestamp']
        
        # Update confidence based on detection type
        if detection_type == 'accident':
            result['cnn_confidence'] = clip.get('confidence', 0)
        else:
            result['yolo_confidence'] = clip.get('confidence', 0)
        
        results.append(result)
    
    return results


def cache_detection_results(filename, detection_type, clips_data):
    """
    Cache detection results (clips) for a footage
    """
    if not should_cache_footage(filename):
        return
    
    print(f"\n  [CACHE] Starting to cache results...")
    print(f"    Filename: {filename}")
    print(f"    Detection Type: {detection_type}")
    print(f"    Number of clips: {len(clips_data)}")
    
    cache_key = get_cache_key(filename, detection_type)
    cache = load_cache()
    
    # Create dedicated cache directory for this footage
    cache_clips_dir = Path(__file__).parent.parent / 'storage' / 'cache' / cache_key
    print(f"    Cache directory: {cache_clips_dir}")
    cache_clips_dir.mkdir(parents=True, exist_ok=True)
    
    # Copy clips to cache directory
    cached_clips = []
    for idx, clip in enumerate(clips_data, 1):
        original_path = Path(clip['path'])
        if original_path.exists():
            cache_filename = f"clip_{idx}.mp4"
            cache_path = cache_clips_dir / cache_filename
            shutil.copy2(original_path, cache_path)
            
            cached_clip = clip.copy()
            cached_clip['path'] = str(cache_path)
            cached_clip['filename'] = cache_filename
            cached_clips.append(cached_clip)
    
    cache[cache_key] = {
        'filename': filename,
        'detection_type': detection_type,
        'cached_at': datetime.now().isoformat(),
        'clips_data': cached_clips,
        'total_clips': len(cached_clips)
    }
    
    save_cache(cache)
    print(f"  ✓ Cached {len(cached_clips)} clip(s) for {filename} ({detection_type})")


def cache_gemini_results(filename, detection_type, gemini_results, verified_count):
    """
    Cache Gemini verification results for a footage
    """
    if not should_cache_footage(filename):
        return
    
    cache_key = get_cache_key(filename, detection_type)
    cache = load_cache()
    
    if cache_key not in cache:
        print(f"  Warning: Cannot cache Gemini results - no detection cache exists for {filename}")
        return
    
    # Store only the Gemini-specific fields (without clip URLs and numbers that change)
    simplified_results = []
    for result in gemini_results:
        simplified = {}
        
        # Common fields
        if 'verification_status' in result:
            simplified['verification_status'] = result['verification_status']
        if 'DESCRIPTION' in result:
            simplified['DESCRIPTION'] = result['DESCRIPTION']
        
        # Type-specific fields
        if detection_type == 'weapon':
            simplified['is_weapon_incident'] = result.get('is_weapon_incident', False)
            simplified['WEAPON_DETECTED'] = result.get('WEAPON_DETECTED', 'UNKNOWN')
            simplified['THREAT_LEVEL'] = result.get('THREAT_LEVEL', 'UNKNOWN')
            simplified['detected_classes'] = result.get('detected_classes', [])
        elif detection_type == 'explosion':
            simplified['is_explosion'] = result.get('is_explosion', False)
            simplified['EXPLOSION_DETECTED'] = result.get('EXPLOSION_DETECTED', 'UNKNOWN')
            simplified['SEVERITY'] = result.get('SEVERITY', 'UNKNOWN')
            simplified['detected_classes'] = result.get('detected_classes', [])
        elif detection_type == 'violence':
            simplified['is_violence'] = result.get('is_violence', False)
            simplified['VIOLENCE_DETECTED'] = result.get('VIOLENCE_DETECTED', 'UNKNOWN')
            simplified['SEVERITY'] = result.get('SEVERITY', 'UNKNOWN')
        elif detection_type == 'accident':
            simplified['is_accident'] = result.get('is_accident', False)
            simplified['ACCIDENT'] = result.get('ACCIDENT', 'UNKNOWN')
            simplified['SEVERITY'] = result.get('SEVERITY', 'UNKNOWN')
        
        simplified_results.append(simplified)
    
    cache[cache_key]['gemini_results'] = simplified_results
    cache[cache_key]['verified_count'] = verified_count
    cache[cache_key]['gemini_cached_at'] = datetime.now().isoformat()
    
    save_cache(cache)
    print(f"  ✓ Cached Gemini verification for {filename} ({detection_type})")


def get_cache_info():
    """Get information about cached footages"""
    cache = load_cache()
    
    info = {
        'cached_footages': len(cache),
        'cache_file': str(CACHE_FILE),
        'cache_entries': []
    }
    
    for key, data in cache.items():
        entry = {
            'cache_key': key,
            'filename': data.get('filename'),
            'detection_type': data.get('detection_type'),
            'clips_count': data.get('total_clips', 0),
            'has_gemini_cache': 'gemini_results' in data,
            'cached_at': data.get('cached_at'),
            'gemini_cached_at': data.get('gemini_cached_at')
        }
        info['cache_entries'].append(entry)
    
    return info


def clear_cache(filename=None, detection_type=None):
    """Clear cache for specific footage or all cache"""
    cache = load_cache()
    
    if filename and detection_type:
        cache_key = get_cache_key(filename, detection_type)
        if cache_key in cache:
            # Remove cache directory
            cache_dir = Path(__file__).parent.parent / 'storage' / 'cache' / cache_key
            if cache_dir.exists():
                shutil.rmtree(cache_dir)
            del cache[cache_key]
            save_cache(cache)
            print(f"✓ Cache cleared for {filename} ({detection_type})")
        else:
            print(f"No cache found for {filename} ({detection_type})")
    else:
        # Clear all cache
        cache_base_dir = Path(__file__).parent.parent / 'storage' / 'cache'
        if cache_base_dir.exists():
            shutil.rmtree(cache_base_dir)
        if CACHE_FILE.exists():
            os.remove(CACHE_FILE)
        print("✓ All cache cleared")
