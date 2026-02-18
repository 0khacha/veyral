"""
Video Processor Module

This module handles core video processing operations:
- Loading video files
- Extracting frames (especially first 3 seconds)
- Face detection using OpenCV Haar Cascades
- Motion intensity calculation
- Frame analysis and metrics extraction

Author: Viral Video Optimizer Team
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VideoProcessor:
    """
    Main class for processing video files and extracting analysis metrics.
    """
    
    def __init__(self, video_path: str):
        """
        Initialize the VideoProcessor with a video file.
        
        Args:
            video_path: Path to the video file
            
        Raises:
            FileNotFoundError: If video file doesn't exist
            ValueError: If video file cannot be opened or has invalid duration
        """
        self.video_path = Path(video_path)
        
        if not self.video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")
        
        self.cap = cv2.VideoCapture(str(self.video_path))
        
        if not self.cap.isOpened():
            raise ValueError(f"Cannot open video file: {video_path}")
        
        # Get video properties
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.duration = self.total_frames / self.fps if self.fps > 0 else 0
        
        # Validate duration - if OpenCV failed, try moviepy fallback
        if self.duration <= 0:
            logger.warning(f"OpenCV returned invalid duration ({self.duration}s), trying moviepy fallback...")
            try:
                from moviepy.editor import VideoFileClip
                
                with VideoFileClip(str(self.video_path)) as clip:
                    fallback_duration = clip.duration
                    fallback_fps = clip.fps
                    
                    if fallback_duration and fallback_duration > 0:
                        self.duration = fallback_duration
                        # Update fps if it was also invalid
                        if self.fps <= 0 and fallback_fps:
                            self.fps = fallback_fps
                        # Recalculate total_frames based on corrected values
                        self.total_frames = int(self.duration * self.fps)
                        logger.info(f"Successfully recovered video metadata using moviepy")
                    else:
                        raise ValueError("Moviepy also returned invalid duration")
                        
            except Exception as e:
                logger.error(f"Moviepy fallback failed: {e}")
                raise ValueError(
                    f"Unable to read video file '{self.video_path.name}'. "
                    "The file may be corrupted, have an unsupported codec, or be in an incompatible format. "
                    "Please try converting your video to MP4 (H.264 codec) and upload again. "
                    f"Technical details: OpenCV duration={self.duration}s, fps={self.fps}, frames={self.total_frames}"
                )
        
        # Final validation
        if self.duration <= 0 or self.fps <= 0:
            raise ValueError(
                f"Invalid video metadata detected for '{self.video_path.name}'. "
                f"Duration: {self.duration}s, FPS: {self.fps}, Frames: {self.total_frames}. "
                "Please ensure the video file is valid and not corrupted."
            )
        
        # Load face detection cascade
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        logger.info(f"Video loaded: {self.video_path.name}")
        logger.info(f"Duration: {self.duration:.2f}s, FPS: {self.fps:.2f}, Resolution: {self.width}x{self.height}")
    
    def extract_frames(self, start_time: float = 0, end_time: Optional[float] = None, 
                      sample_rate: int = 1, target_width: Optional[int] = None) -> List[np.ndarray]:
        """
        Extract frames from the video between start_time and end_time.
        
        Args:
            start_time: Start time in seconds (default: 0)
            end_time: End time in seconds (default: None = entire video)
            sample_rate: Extract every Nth frame (default: 1 = every frame)
            target_width: Optional target width to resize frames (maintains aspect ratio)
            
        Returns:
            List of frames as numpy arrays (BGR format)
        """
        if end_time is None:
            end_time = self.duration
        
        start_frame = int(start_time * self.fps)
        end_frame = int(end_time * self.fps)
        
        # Pre-calculate resize dimensions if needed
        dim = None
        if target_width and self.width > target_width:
            ratio = target_width / self.width
            dim = (target_width, int(self.height * ratio))
        
        frames = []
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        
        current_frame = start_frame
        while current_frame < end_frame:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            if (current_frame - start_frame) % sample_rate == 0:
                if dim:
                    frame = cv2.resize(frame, dim, interpolation=cv2.INTER_AREA)
                frames.append(frame)
            
            current_frame += 1
        
        logger.info(f"Extracted {len(frames)} frames from {start_time:.2f}s to {end_time:.2f}s")
        return frames
    
    def extract_first_n_seconds(self, n_seconds: int = 3, target_width: Optional[int] = None) -> List[np.ndarray]:
        """
        Extract all frames from the first N seconds of the video.
        
        Args:
            n_seconds: Number of seconds to extract (default: 3)
            target_width: Optional target width to resize frames
            
        Returns:
            List of frames from the first N seconds
        """
        return self.extract_frames(start_time=0, end_time=min(n_seconds, self.duration), target_width=target_width)
    
    def detect_faces(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect faces in a single frame using Haar Cascade.
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            List of face bounding boxes as (x, y, width, height) tuples
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        return faces.tolist() if len(faces) > 0 else []
    
    def calculate_motion_intensity(self, frames: List[np.ndarray]) -> float:
        """
        Calculate average motion intensity across a sequence of frames.
        Uses frame differencing to measure motion.
        
        Args:
            frames: List of frames to analyze
            
        Returns:
            Average motion intensity (0-100 scale)
        """
        if len(frames) < 2:
            return 0.0
        
        motion_scores = []
        
        for i in range(len(frames) - 1):
            # Convert to grayscale
            gray1 = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(frames[i + 1], cv2.COLOR_BGR2GRAY)
            
            # Calculate absolute difference
            diff = cv2.absdiff(gray1, gray2)
            
            # Calculate mean difference (normalized to 0-100)
            motion_score = np.mean(diff) / 255.0 * 100
            motion_scores.append(motion_score)
        
        avg_motion = np.mean(motion_scores)
        return float(avg_motion)
    
    def analyze_hook(self) -> Dict:
        """
        Analyze the first 3 seconds (hook) of the video.
        
        Returns:
            Dictionary containing hook analysis metrics:
            - has_face: Whether a face is detected
            - face_count: Number of faces detected
            - face_positions: List of face bounding boxes
            - motion_intensity: Average motion in first 3 seconds (0-100)
            - frame_count: Number of frames analyzed
        """
        logger.info("Analyzing hook (first 3 seconds)...")
        
        # Extract first 3 seconds
        hook_frames = self.extract_first_n_seconds(3)
        
        if not hook_frames:
            logger.warning("No frames extracted from hook")
            return {
                'has_face': False,
                'face_count': 0,
                'face_positions': [],
                'motion_intensity': 0.0,
                'frame_count': 0
            }
        
        # Detect faces in the first frame
        faces = self.detect_faces(hook_frames[0])
        
        # Calculate motion intensity
        motion = self.calculate_motion_intensity(hook_frames)
        
        result = {
            'has_face': len(faces) > 0,
            'face_count': len(faces),
            'face_positions': faces,
            'motion_intensity': motion,
            'frame_count': len(hook_frames)
        }
        
        logger.info(f"Hook analysis complete: {result['face_count']} faces, "
                   f"motion={result['motion_intensity']:.2f}")
        
        return result
    
    def get_video_info(self) -> Dict:
        """
        Get basic video information.
        
        Returns:
            Dictionary with video metadata
        """
        return {
            'filename': self.video_path.name,
            'duration': self.duration,
            'fps': self.fps,
            'total_frames': self.total_frames,
            'width': self.width,
            'height': self.height,
            'resolution': f"{self.width}x{self.height}"
        }
    
    def close(self):
        """Release video capture resources."""
        if self.cap:
            self.cap.release()
            logger.info("Video processor closed")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


def process_video(video_path: str) -> Dict:
    """
    Convenience function to process a video and return hook analysis.
    
    Args:
        video_path: Path to video file
        
    Returns:
        Dictionary containing video info and hook analysis
    """
    with VideoProcessor(video_path) as processor:
        video_info = processor.get_video_info()
        hook_analysis = processor.analyze_hook()
        
        return {
            'video_info': video_info,
            'hook_analysis': hook_analysis
        }


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python video_processor.py <path_to_video>")
        sys.exit(1)
    
    video_path = sys.argv[1]
    
    try:
        result = process_video(video_path)
        
        print("\n" + "="*50)
        print("VIDEO ANALYSIS RESULTS")
        print("="*50)
        print(f"\nVideo: {result['video_info']['filename']}")
        print(f"Duration: {result['video_info']['duration']:.2f}s")
        print(f"Resolution: {result['video_info']['resolution']}")
        print(f"FPS: {result['video_info']['fps']:.2f}")
        
        print("\n--- HOOK ANALYSIS (First 3 seconds) ---")
        hook = result['hook_analysis']
        print(f"Face detected: {hook['has_face']}")
        print(f"Number of faces: {hook['face_count']}")
        print(f"Motion intensity: {hook['motion_intensity']:.2f}/100")
        print(f"Frames analyzed: {hook['frame_count']}")
        print("="*50 + "\n")
        
    except Exception as e:
        logger.error(f"Error processing video: {e}")
        sys.exit(1)
