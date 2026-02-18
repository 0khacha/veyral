"""metadata_extractor.py"""
import cv2
import numpy as np
from typing import Dict, List, Optional
import logging
from backend.core.video_processor import VideoProcessor

logger = logging.getLogger(__name__)

class MetadataExtractor:
    """
    Extracts technical metadata from video files.
    - Shot size/resolution
    - Cuts per second (pacing)
    - Face detection stats
    - Motion intensity
    - Text overlay detection
    """
    
    def extract_all_metadata(self, video_path: str) -> Dict:
        """
        Extract comprehensive metadata for AI analysis.
        """
        try:
            with VideoProcessor(video_path) as processor:
                # Basic info
                info = processor.get_video_info()
                
                # Extract frames for analysis (downsampled for speed)
                # Analyze every 5th frame for general stats, but we need more for cut detection
                frames = processor.extract_frames(sample_rate=5, target_width=320)
                
                # Calculate simple metrics
                motion_score = processor.calculate_motion_intensity(frames)
                
                # Face detection on a subset of frames (e.g., every 1 second)
                face_frames = processor.extract_frames(sample_rate=int(processor.fps), target_width=320)
                has_face = False
                for frame in face_frames:
                    if len(processor.detect_faces(frame)) > 0:
                        has_face = True
                        break
                        
                # Text detection (basic)
                has_text = self._detect_text_overlay(frames)
                
                # Cut detection (needs higher sampling or specific pass)
                # We'll do a separate pass or estimation
                cuts_per_second = self._estimate_cuts(processor)
                
                return {
                    'duration': info['duration'],
                    'resolution': info['resolution'],
                    'width': info['width'],
                    'height': info['height'],
                    'fps': info['fps'],
                    'cuts_per_second': cuts_per_second,
                    'has_face': has_face,
                    'has_text': has_text,
                    'motion_score': motion_score
                }
                
        except Exception as e:
            logger.error(f"Metadata extraction failed: {e}")
            return {
                'error': str(e),
                'cuts_per_second': 0,
                'motion_score': 0
            }

    def _detect_text_overlay(self, frames: List[np.ndarray]) -> bool:
        """
        Simple text detection heuristic.
        High contrast edges in specific regions often indicate text.
        For production, use OCR (Tesseract/EasyOCR) but this is slow.
        Here we use a fast edge density check.
        """
        if not frames:
            return False
            
        # Check a few random frames
        check_frames = [frames[i] for i in np.linspace(0, len(frames)-1, min(5, len(frames)), dtype=int)]
        
        for frame in check_frames:
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Canny edge detection
            edges = cv2.Canny(gray, 100, 200)
            
            # Calculate edge density
            density = np.sum(edges) / (edges.shape[0] * edges.shape[1])
            
            # Text usually creates high density local edges. 
            # This is a crude heuristic.
            if density > 0.05: # Threshold needs tuning
                return True
                
        return False

    def _estimate_cuts(self, processor: VideoProcessor) -> float:
        """
        Estimate number of cuts (scene changes).
        Uses histogram comparison between consecutive sampled frames.
        """
        # Extract frames at 5 FPS for cut detection
        try:
            sample_rate = max(1, int(processor.fps / 5))
            frames = processor.extract_frames(sample_rate=sample_rate, target_width=160)
            
            if len(frames) < 2:
                return 0.0
                
            cuts = 0
            prev_hist = None
            
            for frame in frames:
                # Calculate HSV histogram
                hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                hist = cv2.calcHist([hsv], [0, 1], None, [16, 16], [0, 180, 0, 256])
                cv2.normalize(hist, hist, 0, 1, cv2.NORM_MINMAX)
                
                if prev_hist is not None:
                    # Compare histograms
                    score = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL)
                    
                    # If correlation is low, likely a scene change
                    if score < 0.7:  # Threshold
                        cuts += 1
                        
                prev_hist = hist
                
            duration = processor.duration
            return cuts / duration if duration > 0 else 0
            
        except Exception as e:
            logger.warning(f"Cut estimation failed: {e}")
            return 0.0
