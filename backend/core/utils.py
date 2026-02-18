"""
Utility Functions Module

Helper functions for the viral video optimizer.

Author: Viral Video Optimizer Team
"""

import os
import sys
from pathlib import Path
from typing import Optional
import logging
import numpy as np

logger = logging.getLogger(__name__)


def validate_file_path(file_path: str, must_exist: bool = True) -> Optional[Path]:
    """
    Validate and return a Path object.
    
    Args:
        file_path: Path to validate
        must_exist: If True, file must exist
        
    Returns:
        Path object if valid, None otherwise
    """
    try:
        path = Path(file_path)
        
        if must_exist and not path.exists():
            logger.error(f"File not found: {file_path}")
            return None
        
        return path
    
    except Exception as e:
        logger.error(f"Invalid path: {e}")
        return None


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable string.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted string (e.g., "1:23" or "0:45")
    """
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes}:{secs:02d}"


def format_file_size(bytes_size: int) -> str:
    """
    Format file size in bytes to human-readable string.
    
    Args:
        bytes_size: Size in bytes
        
    Returns:
        Formatted string (e.g., "12.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} TB"


def create_progress_bar(current: int, total: int, width: int = 50) -> str:
    """
    Create a text-based progress bar.
    
    Args:
        current: Current progress
        total: Total items
        width: Width of progress bar
        
    Returns:
        Progress bar string
    """
    if total == 0:
        return "[" + "░" * width + "] 0%"
    
    percentage = current / total
    filled = int(width * percentage)
    bar = "█" * filled + "░" * (width - filled)
    percent = int(percentage * 100)
    
    return f"[{bar}] {percent}%"


def ensure_directory(directory: str) -> Path:
    """
    Ensure directory exists, create if it doesn't.
    
    Args:
        directory: Directory path
        
    Returns:
        Path object
    """
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_video_extension(file_path: str) -> str:
    """
    Get video file extension.
    
    Args:
        file_path: Path to video file
        
    Returns:
        File extension (lowercase, with dot)
    """
    return Path(file_path).suffix.lower()


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def setup_logging(verbose: bool = False, log_file: Optional[str] = None):
    """
    Setup logging configuration.
    
    Args:
        verbose: Enable debug logging
        log_file: Optional log file path
    """
    level = logging.DEBUG if verbose else logging.INFO
    
    handlers = [logging.StreamHandler(sys.stdout)]
    
    if log_file:
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=handlers
    )


def convert_numpy_types(obj):
    """
    Recursively convert numpy types to native Python types for JSON serialization.
    
    Args:
        obj: Object to convert (dict, list, or scalar)
        
    Returns:
        Converted object with native Python types
    """
    if isinstance(obj, dict):
        return {k: convert_numpy_types(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_types(v) for v in obj]
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, np.bool_):
        return bool(obj)
    else:
        return obj


def make_json_serializable(obj):
    """
    Make any object JSON-serializable by converting non-standard types.
    
    Handles:
    - Numpy types (int, float, array, bool)
    - Datetime objects
    - Sets
    - Custom objects with __dict__
    
    Args:
        obj: Object to convert
        
    Returns:
        JSON-serializable version of the object
    """
    from datetime import datetime, date
    
    if obj is None:
        return None
    elif isinstance(obj, (str, int, float, bool)):
        return obj
    elif isinstance(obj, dict):
        return {k: make_json_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [make_json_serializable(v) for v in obj]
    elif isinstance(obj, set):
        return list(obj)
    elif isinstance(obj, (datetime, date)):
        return obj.isoformat()
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif hasattr(obj, '__dict__'):
        return make_json_serializable(obj.__dict__)
    else:
        return str(obj)


def get_video_duration_fallback(video_path: str) -> tuple[float, str]:
    """
    Get video duration using multiple fallback methods.
    
    Tries OpenCV first (fast), then moviepy (more reliable) if OpenCV fails.
    
    Args:
        video_path: Path to video file
        
    Returns:
        tuple: (duration_in_seconds, method_used)
        
    Raises:
        ValueError: If all methods fail to get a valid duration
    """
    import cv2
    
    # Method 1: Try OpenCV (fastest)
    try:
        cap = cv2.VideoCapture(str(video_path))
        if cap.isOpened():
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            cap.release()
            
            if fps > 0 and frame_count > 0:
                duration = frame_count / fps
                if duration > 0:
                    logger.info(f"Video duration detected via OpenCV: {duration:.2f}s")
                    return (duration, "opencv")
        else:
            cap.release()
    except Exception as e:
        logger.warning(f"OpenCV failed to read video: {e}")
    
    # Method 2: Try moviepy (more reliable but slower)
    try:
        from moviepy.editor import VideoFileClip
        
        with VideoFileClip(str(video_path)) as clip:
            duration = clip.duration
            if duration and duration > 0:
                logger.info(f"Video duration detected via moviepy: {duration:.2f}s")
                return (duration, "moviepy")
    except Exception as e:
        logger.warning(f"Moviepy failed to read video: {e}")
    
    # All methods failed
    raise ValueError(
        "Unable to read video file. The file may be corrupted, have an unsupported codec, "
        "or be in an incompatible format. Please try converting your video to MP4 (H.264 codec) "
        "and upload again."
    )


if __name__ == "__main__":
    # Example usage
    print("Utility Functions Module")
    print("\nExample usage:")
    print(f"  Duration: {format_duration(125)}")
    print(f"  File size: {format_file_size(1536000)}")
    print(f"  Progress: {create_progress_bar(75, 100)}")
