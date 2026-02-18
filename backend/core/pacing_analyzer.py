"""
Pacing Analyzer Module

Analyzes video pacing and retention factors:
- Scene change detection
- Cuts per second calculation
- Retention drop-off identification
- Optimal length analysis

Author: Viral Video Optimizer Team
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class PacingAnalyzer:
    """
    Analyzes video pacing for optimal engagement and retention.
    """
    
    # Optimal ranges for short-form content
    OPTIMAL_CPS_MIN = 0.5  # Cuts per second (minimum)
    OPTIMAL_CPS_MAX = 2.0  # Cuts per second (maximum)
    OPTIMAL_LENGTH_MIN = 15  # Minimum video length (seconds)
    OPTIMAL_LENGTH_MAX = 60  # Maximum video length (seconds)
    
    # Scene change threshold (histogram difference)
    SCENE_CHANGE_THRESHOLD = 0.3
    
    def __init__(self):
        """Initialize the pacing analyzer."""
        pass
    
    def calculate_histogram(self, frame: np.ndarray) -> np.ndarray:
        """
        Calculate color histogram for a frame.
        
        Args:
            frame: Video frame (BGR format)
            
        Returns:
            Normalized histogram
        """
        # Convert to HSV for better color representation
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Calculate histogram for H and S channels
        hist_h = cv2.calcHist([hsv], [0], None, [50], [0, 180])
        hist_s = cv2.calcHist([hsv], [1], None, [60], [0, 256])
        
        # Normalize
        hist_h = cv2.normalize(hist_h, hist_h).flatten()
        hist_s = cv2.normalize(hist_s, hist_s).flatten()
        
        # Combine histograms
        hist = np.concatenate([hist_h, hist_s])
        
        return hist
    
    def detect_scene_changes(self, frames: List[np.ndarray], fps: float) -> Dict:
        """
        Detect scene changes using histogram comparison.
        
        Args:
            frames: List of video frames
            fps: Frames per second
            
        Returns:
            Dictionary with scene change data
        """
        if len(frames) < 2:
            return {
                'scene_changes': [],
                'total_scenes': 1,
                'cuts_per_second': 0
            }
        
        scene_changes = []
        prev_hist = self.calculate_histogram(frames[0])
        
        for i in range(1, len(frames)):
            curr_hist = self.calculate_histogram(frames[i])
            
            # Calculate histogram difference (correlation)
            correlation = cv2.compareHist(prev_hist, curr_hist, cv2.HISTCMP_CORREL)
            
            # If correlation is low, it's likely a scene change
            if correlation < (1 - self.SCENE_CHANGE_THRESHOLD):
                timestamp = i / fps
                scene_changes.append({
                    'frame': i,
                    'timestamp': round(timestamp, 2),
                    'difference': round(1 - correlation, 3)
                })
            
            prev_hist = curr_hist
        
        # Calculate cuts per second
        duration = len(frames) / fps
        cuts_per_second = len(scene_changes) / duration if duration > 0 else 0
        
        logger.info(f"Detected {len(scene_changes)} scene changes, "
                   f"CPS: {cuts_per_second:.2f}")
        
        return {
            'scene_changes': scene_changes,
            'total_scenes': len(scene_changes) + 1,
            'cuts_per_second': round(cuts_per_second, 2)
        }
    
    def analyze_retention_drops(self, frames: List[np.ndarray], fps: float) -> Dict:
        """
        Identify potential retention drop-off points (low motion/interest zones).
        
        Args:
            frames: List of video frames
            fps: Frames per second
            
        Returns:
            Dictionary with retention analysis
        """
        if len(frames) < 10:
            return {
                'drop_points': [],
                'average_engagement': 50
            }
        
        # Divide video into 5-second segments
        segment_duration = 5  # seconds
        segment_size = int(segment_duration * fps)
        
        engagement_scores = []
        drop_points = []
        
        for i in range(0, len(frames), segment_size):
            segment = frames[i:i + segment_size]
            
            if len(segment) < 2:
                continue
            
            # Calculate motion in this segment
            motion_scores = []
            for j in range(len(segment) - 1):
                gray1 = cv2.cvtColor(segment[j], cv2.COLOR_BGR2GRAY)
                gray2 = cv2.cvtColor(segment[j + 1], cv2.COLOR_BGR2GRAY)
                diff = cv2.absdiff(gray1, gray2)
                motion = np.mean(diff) / 255.0 * 100
                motion_scores.append(motion)
            
            avg_motion = np.mean(motion_scores) if motion_scores else 0
            engagement_scores.append(avg_motion)
            
            # If motion is very low, mark as potential drop point
            if avg_motion < 10:  # Threshold for "boring" segment
                timestamp_start = i / fps
                timestamp_end = min((i + segment_size) / fps, len(frames) / fps)
                drop_points.append({
                    'start_time': round(timestamp_start, 2),
                    'end_time': round(timestamp_end, 2),
                    'engagement_score': round(avg_motion, 2)
                })
        
        avg_engagement = np.mean(engagement_scores) if engagement_scores else 50
        
        logger.info(f"Found {len(drop_points)} potential retention drop points")
        
        return {
            'drop_points': drop_points,
            'average_engagement': round(avg_engagement, 2),
            'engagement_by_segment': [round(s, 2) for s in engagement_scores]
        }
    
    def analyze_video_length(self, duration: float, content_type: str = 'general') -> Dict:
        """
        Analyze if video length is optimal for the content type.
        
        Args:
            duration: Video duration in seconds
            content_type: Type of content (general, tutorial, comedy, etc.)
            
        Returns:
            Dictionary with length analysis
        """
        # Optimal lengths by content type
        optimal_ranges = {
            'general': (15, 60),
            'tutorial': (30, 90),
            'comedy': (10, 30),
            'educational': (30, 90),
            'entertainment': (15, 45)
        }
        
        min_len, max_len = optimal_ranges.get(content_type, (15, 60))
        
        # Calculate length score
        if min_len <= duration <= max_len:
            length_score = 100
            is_optimal = True
        elif duration < min_len:
            # Too short
            ratio = duration / min_len
            length_score = max(50, ratio * 100)
            is_optimal = False
        else:
            # Too long
            ratio = max_len / duration
            length_score = max(30, ratio * 100)
            is_optimal = False
        
        return {
            'duration': round(duration, 2),
            'optimal_range': (min_len, max_len),
            'is_optimal_length': is_optimal,
            'length_score': round(length_score, 1)
        }
    
    def calculate_pacing_score(self, cuts_per_second: float, duration: float,
                               drop_points: List[Dict], avg_engagement: float) -> Dict:
        """
        Calculate overall pacing score.
        
        Args:
            cuts_per_second: Editing frequency
            duration: Video duration
            drop_points: List of retention drop points
            avg_engagement: Average engagement score
            
        Returns:
            Dictionary with pacing score and breakdown
        """
        # Score cuts per second
        if self.OPTIMAL_CPS_MIN <= cuts_per_second <= self.OPTIMAL_CPS_MAX:
            cps_score = 100
        elif cuts_per_second < self.OPTIMAL_CPS_MIN:
            # Too slow
            ratio = cuts_per_second / self.OPTIMAL_CPS_MIN
            cps_score = max(40, ratio * 100)
        else:
            # Too fast (can be jarring)
            ratio = self.OPTIMAL_CPS_MAX / cuts_per_second
            cps_score = max(60, ratio * 100)
        
        # Score retention (penalize drop points)
        retention_penalty = len(drop_points) * 10
        retention_score = max(0, 100 - retention_penalty)
        
        # Score engagement
        engagement_score = min(100, avg_engagement * 2)  # Scale up
        
        # Overall pacing score (weighted average)
        pacing_score = (cps_score * 0.4 + retention_score * 0.3 + engagement_score * 0.3)
        
        return {
            'pacing_score': round(pacing_score, 1),
            'breakdown': {
                'cuts_score': round(cps_score, 1),
                'retention_score': round(retention_score, 1),
                'engagement_score': round(engagement_score, 1)
            }
        }
    
    def analyze_pacing(self, frames: List[np.ndarray], fps: float, 
                      duration: float, content_type: str = 'general') -> Dict:
        """
        Perform complete pacing analysis.
        
        Args:
            frames: List of video frames
            fps: Frames per second
            duration: Video duration in seconds
            content_type: Type of content
            
        Returns:
            Complete pacing analysis results
        """
        logger.info("Performing pacing analysis...")
        
        if not frames:
            logger.warning("No frames provided for pacing analysis")
            return {
                'pacing_score': 0,
                'scene_analysis': {},
                'retention_analysis': {},
                'length_analysis': {}
            }
        
        # Detect scene changes
        scene_data = self.detect_scene_changes(frames, fps)
        
        # Analyze retention
        retention_data = self.analyze_retention_drops(frames, fps)
        
        # Analyze video length
        length_data = self.analyze_video_length(duration, content_type)
        
        # Calculate overall pacing score
        score_data = self.calculate_pacing_score(
            scene_data['cuts_per_second'],
            duration,
            retention_data['drop_points'],
            retention_data['average_engagement']
        )
        
        logger.info(f"Pacing analysis complete. Score: {score_data['pacing_score']}/100")
        
        return {
            'pacing_score': score_data['pacing_score'],
            'breakdown': score_data['breakdown'],
            'scene_analysis': {
                'total_scenes': scene_data['total_scenes'],
                'cuts_per_second': scene_data['cuts_per_second'],
                'scene_changes': scene_data['scene_changes'][:5]  # First 5 changes
            },
            'retention_analysis': {
                'drop_points': retention_data['drop_points'],
                'average_engagement': retention_data['average_engagement']
            },
            'length_analysis': length_data
        }


if __name__ == "__main__":
    # Example usage
    print("Pacing Analyzer Module")
    print("This module is designed to be used with video_processor.py")
    print("\nExample usage:")
    print("  from pacing_analyzer import PacingAnalyzer")
    print("  analyzer = PacingAnalyzer()")
    print("  result = analyzer.analyze_pacing(frames, fps, duration)")
