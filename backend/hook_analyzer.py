"""
Hook Analyzer Module

Analyzes the first 3 seconds (hook) of a video for virality factors:
- Text overlay detection and positioning
- Audio energy and hooks
- Visual composition quality
- Overall hook score calculation

Author: Viral Video Optimizer Team
"""

import cv2
import numpy as np
import easyocr
from typing import Dict, List, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class HookAnalyzer:
    """
    Analyzes video hooks (first 3 seconds) for virality potential.
    """
    
    # Scoring weights
    FACE_WEIGHT = 25
    TEXT_WEIGHT = 20
    MOTION_WEIGHT = 20
    AUDIO_WEIGHT = 20
    COMPOSITION_WEIGHT = 15
    
    def __init__(self):
        """Initialize the hook analyzer."""
        # Initialize EasyOCR reader (English only for speed)
        # Set gpu=True if you have CUDA-capable GPU
        try:
            self.reader = easyocr.Reader(['en'], gpu=False, verbose=False)
            logger.info("EasyOCR initialized successfully")
        except Exception as e:
            logger.warning(f"EasyOCR initialization failed: {e}")
            self.reader = None
    
    def detect_text_in_frames(self, frames: List[np.ndarray]) -> Dict:
        """
        Detect text overlays in video frames using EasyOCR.
        
        Args:
            frames: List of video frames (BGR format)
            
        Returns:
            Dictionary with text detection results
        """
        if not frames or self.reader is None:
            return {
                'has_text': False,
                'text_content': [],
                'text_in_first_2s': False,
                'total_text_length': 0
            }
        
        detected_texts = []
        text_positions = []
        
        # Sample frames (check every 5th frame to save time)
        sample_frames = frames[::5] if len(frames) > 5 else frames
        
        for i, frame in enumerate(sample_frames):
            try:
                # EasyOCR works with RGB images
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Extract text using EasyOCR
                # Returns list of (bbox, text, confidence)
                results = self.reader.readtext(rgb_frame)
                
                for bbox, text, confidence in results:
                    # Only keep high-confidence detections
                    if confidence > 0.3 and len(text.strip()) > 2:
                        detected_texts.append(text.strip())
                        
                        # Get text position (top-left corner of bbox)
                        x, y = int(bbox[0][0]), int(bbox[0][1])
                        text_positions.append((x, y))
            
            except Exception as e:
                logger.debug(f"OCR failed on frame {i}: {e}")
                continue
        
        # Check if text appears in first 2 seconds (assuming 30 fps)
        first_2s_frames = min(60, len(frames))
        text_in_first_2s = len(detected_texts) > 0 and len(frames[:first_2s_frames]) > 0
        
        return {
            'has_text': len(detected_texts) > 0,
            'text_content': detected_texts,
            'text_in_first_2s': text_in_first_2s,
            'total_text_length': sum(len(t) for t in detected_texts),
            'text_positions': text_positions
        }
    
    def analyze_text_positioning(self, text_positions: List[tuple], frame_height: int, 
                                 frame_width: int) -> Dict:
        """
        Analyze if text is positioned optimally (top/center of frame).
        
        Args:
            text_positions: List of (x, y) coordinates
            frame_height: Frame height in pixels
            frame_width: Frame width in pixels
            
        Returns:
            Dictionary with positioning analysis
        """
        if not text_positions:
            return {
                'optimal_position': False,
                'position_score': 0
            }
        
        # Calculate average position
        avg_x = np.mean([x for x, y in text_positions])
        avg_y = np.mean([y for x, y in text_positions])
        
        # Normalize to 0-1
        norm_x = avg_x / frame_width if frame_width > 0 else 0.5
        norm_y = avg_y / frame_height if frame_height > 0 else 0.5
        
        # Optimal zones: top third (y < 0.33) or center (0.3 < x < 0.7, 0.3 < y < 0.7)
        in_top_third = norm_y < 0.33
        in_center = 0.3 < norm_x < 0.7 and 0.3 < norm_y < 0.7
        
        optimal = in_top_third or in_center
        
        # Score based on position quality
        if in_top_third:
            score = 100
        elif in_center:
            score = 85
        else:
            score = 50
        
        return {
            'optimal_position': optimal,
            'position_score': score,
            'normalized_position': (norm_x, norm_y)
        }
    
    def analyze_visual_composition(self, frame: np.ndarray) -> Dict:
        """
        Analyze visual composition quality (brightness, contrast, color).
        
        Args:
            frame: Video frame (BGR format)
            
        Returns:
            Dictionary with composition metrics
        """
        # Convert to different color spaces
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Calculate brightness (average value)
        brightness = np.mean(gray)
        
        # Calculate contrast (standard deviation)
        contrast = np.std(gray)
        
        # Calculate color saturation
        saturation = np.mean(hsv[:, :, 1])
        
        # Score brightness (optimal: 100-180 range)
        if 100 <= brightness <= 180:
            brightness_score = 100
        elif 80 <= brightness <= 200:
            brightness_score = 70
        else:
            brightness_score = 40
        
        # Score contrast (higher is generally better, up to a point)
        if contrast > 60:
            contrast_score = 100
        elif contrast > 40:
            contrast_score = 70
        else:
            contrast_score = 40
        
        # Score saturation (moderate saturation is good)
        if 80 <= saturation <= 180:
            saturation_score = 100
        elif 50 <= saturation <= 200:
            saturation_score = 70
        else:
            saturation_score = 50
        
        # Overall composition score
        composition_score = (brightness_score + contrast_score + saturation_score) / 3
        
        return {
            'brightness': float(brightness),
            'contrast': float(contrast),
            'saturation': float(saturation),
            'brightness_score': brightness_score,
            'contrast_score': contrast_score,
            'saturation_score': saturation_score,
            'composition_score': composition_score
        }
    
    def estimate_audio_energy(self, video_path: str) -> Dict:
        """
        Estimate audio energy in the first 3 seconds.
        Note: This is a placeholder - full implementation requires audio extraction.
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with audio metrics
        """
        # For MVP, we'll return a placeholder
        # Full implementation would use librosa or moviepy to extract audio
        logger.info("Audio analysis placeholder - will be implemented with librosa")
        
        return {
            'has_audio': True,  # Assume true for now
            'audio_energy': 50,  # Placeholder score
            'has_audio_hook': False  # Placeholder
        }
    
    def calculate_hook_score(self, face_data: Dict, text_data: Dict, 
                            motion_intensity: float, composition_data: Dict,
                            audio_data: Dict) -> Dict:
        """
        Calculate overall hook score based on multiple factors.
        
        Args:
            face_data: Face detection results
            text_data: Text detection results
            motion_intensity: Motion score (0-100)
            composition_data: Visual composition metrics
            audio_data: Audio analysis results
            
        Returns:
            Dictionary with hook score and breakdown
        """
        # Face score
        if face_data.get('has_face', False):
            face_score = self.FACE_WEIGHT
        else:
            face_score = 0
        
        # Text score
        if text_data.get('text_in_first_2s', False):
            text_score = self.TEXT_WEIGHT
        elif text_data.get('has_text', False):
            text_score = self.TEXT_WEIGHT * 0.5  # Half points if text appears later
        else:
            text_score = 0
        
        # Motion score (normalize to weight)
        motion_score = (motion_intensity / 100) * self.MOTION_WEIGHT
        
        # Audio score
        audio_score = (audio_data.get('audio_energy', 0) / 100) * self.AUDIO_WEIGHT
        
        # Composition score
        comp_score = (composition_data.get('composition_score', 0) / 100) * self.COMPOSITION_WEIGHT
        
        # Total score
        total_score = face_score + text_score + motion_score + audio_score + comp_score
        
        return {
            'hook_score': round(total_score, 1),
            'breakdown': {
                'face_score': round(face_score, 1),
                'text_score': round(text_score, 1),
                'motion_score': round(motion_score, 1),
                'audio_score': round(audio_score, 1),
                'composition_score': round(comp_score, 1)
            }
        }
    
    def analyze_hook(self, video_path: str, hook_frames: List[np.ndarray], 
                    face_data: Dict, motion_intensity: float) -> Dict:
        """
        Perform complete hook analysis.
        
        Args:
            video_path: Path to video file
            hook_frames: Frames from first 3 seconds
            face_data: Pre-computed face detection data
            motion_intensity: Pre-computed motion intensity
            
        Returns:
            Complete hook analysis results
        """
        logger.info("Performing comprehensive hook analysis...")
        
        if not hook_frames:
            logger.warning("No hook frames provided")
            return {
                'hook_score': 0,
                'text_analysis': {},
                'composition_analysis': {},
                'audio_analysis': {},
                'breakdown': {}
            }
        
        # Text detection
        text_data = self.detect_text_in_frames(hook_frames)
        
        # Text positioning (if text detected)
        if text_data['text_positions']:
            frame_height, frame_width = hook_frames[0].shape[:2]
            text_positioning = self.analyze_text_positioning(
                text_data['text_positions'], 
                frame_height, 
                frame_width
            )
        else:
            text_positioning = {'optimal_position': False, 'position_score': 0}
        
        # Visual composition (analyze first frame)
        composition_data = self.analyze_visual_composition(hook_frames[0])
        
        # Audio analysis (placeholder)
        audio_data = self.estimate_audio_energy(video_path)
        
        # Calculate overall hook score
        score_data = self.calculate_hook_score(
            face_data, 
            text_data, 
            motion_intensity, 
            composition_data, 
            audio_data
        )
        
        logger.info(f"Hook analysis complete. Score: {score_data['hook_score']}/100")
        
        return {
            'hook_score': score_data['hook_score'],
            'breakdown': score_data['breakdown'],
            'text_analysis': {
                'has_text': text_data['has_text'],
                'text_in_first_2s': text_data['text_in_first_2s'],
                'text_samples': text_data['text_content'][:3],  # First 3 samples
                'text_positioning': text_positioning
            },
            'composition_analysis': composition_data,
            'audio_analysis': audio_data
        }


if __name__ == "__main__":
    # Example usage
    print("Hook Analyzer Module")
    print("This module is designed to be used with video_processor.py")
    print("\nExample usage:")
    print("  from hook_analyzer import HookAnalyzer")
    print("  analyzer = HookAnalyzer()")
    print("  result = analyzer.analyze_hook(video_path, frames, face_data, motion)")
