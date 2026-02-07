"""
Utility helper functions
"""
import os
import uuid
import shutil
from datetime import datetime
from pathlib import Path


def generate_session_id():
    """Generate unique session ID"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    return f"{timestamp}_{unique_id}"


def allowed_file(filename, allowed_extensions):
    """Check if file extension is allowed"""
    return Path(filename).suffix.lower() in allowed_extensions


def cleanup_temp_files(directory):
    """Clean up temporary files in directory"""
    try:
        if os.path.exists(directory):
            shutil.rmtree(directory)
            print(f"✓ Cleaned up: {directory}")
    except Exception as e:
        print(f"✗ Cleanup failed: {str(e)}")


def save_uploaded_file(upload_file, destination):
    """Save uploaded file to destination"""
    try:
        with open(destination, "wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)
        return True
    except Exception as e:
        print(f"Error saving file: {str(e)}")
        return False
