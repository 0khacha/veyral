"""
Caption Analyzer Module

Analyzes on-screen text, captions, and textual elements:
- OCR text extraction
- Keyword and hashtag detection
- Emoji analysis
- Text readability scoring

Author: Viral Video Optimizer Team
"""

import cv2
import numpy as np
import easyocr
import re
from typing import Dict, List, Set
from collections import Counter
import logging

logger = logging.getLogger(__name__)


class CaptionAnalyzer:
    """
    Analyzes captions and on-screen text for optimization.
    """
    
    # Trending keywords (simplified for MVP - would be dynamic in production)
    TRENDING_KEYWORDS = {
        'secret', 'hack', 'tip', 'trick', 'viral', 'crazy', 'insane', 'amazing',
        'shocking', 'unbelievable', 'must', 'watch', 'tutorial', 'how to', 'diy',
        'life-changing', 'game-changer', 'mind-blowing', 'you need', 'before',
        'after', 'transformation', 'results', 'proof', 'real', 'honest'
    }
    
    # Optimal ranges
    OPTIMAL_HASHTAG_MIN = 3
    OPTIMAL_HASHTAG_MAX = 5
    OPTIMAL_EMOJI_MIN = 1
    OPTIMAL_EMOJI_MAX = 3
    
    def __init__(self):
        """Initialize the caption analyzer."""
        # Initialize EasyOCR reader
        try:
            self.reader = easyocr.Reader(['en'], gpu=False, verbose=False)
            logger.info("EasyOCR initialized for caption analysis")
        except Exception as e:
            logger.warning(f"EasyOCR initialization failed: {e}")
            self.reader = None
    
    def extract_text_from_frames(self, frames: List[np.ndarray], 
                                 fps: float = 30.0) -> List[str]:
        """
        Extract all text from video frames using EasyOCR.
        
        Args:
            frames: List of video frames
            fps: Frames per second of the input frames
            
        Returns:
            List of detected text strings
        """
        if not frames or self.reader is None:
            return []
        
        detected_texts = []
        
        # Process approximately 1 frame per second
        # If frames are already downsampled, this stride will be relative to that
        sample_rate = max(1, int(fps))
        
        sample_frames = frames[::sample_rate]
        
        for i, frame in enumerate(sample_frames):
            try:
                # Convert to RGB for EasyOCR
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Extract text using EasyOCR
                results = self.reader.readtext(rgb_frame)
                
                for bbox, text, confidence in results:
                    # Only keep high-confidence detections
                    if confidence > 0.3 and len(text.strip()) > 2:
                        detected_texts.append(text.strip())
            
            except Exception as e:
                logger.debug(f"OCR failed on frame {i}: {e}")
                continue
        
        logger.info(f"Extracted text from {len(sample_frames)} frames (sampled from {len(frames)}), "
                   f"found {len(detected_texts)} text instances")
        
        return detected_texts
    
    def detect_hashtags(self, texts: List[str]) -> List[str]:
        """
        Detect hashtags in text.
        
        Args:
            texts: List of text strings
            
        Returns:
            List of unique hashtags
        """
        hashtags = set()
        
        for text in texts:
            # Find all hashtags (word starting with #)
            found = re.findall(r'#\w+', text, re.IGNORECASE)
            hashtags.update([h.lower() for h in found])
        
        return list(hashtags)
    
    def detect_emojis(self, texts: List[str]) -> List[str]:
        """
        Detect emojis in text (simplified detection).
        
        Args:
            texts: List of text strings
            
        Returns:
            List of detected emojis
        """
        # Simplified emoji detection using Unicode ranges
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # emoticons
            "\U0001F300-\U0001F5FF"  # symbols & pictographs
            "\U0001F680-\U0001F6FF"  # transport & map symbols
            "\U0001F1E0-\U0001F1FF"  # flags
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "]+",
            flags=re.UNICODE
        )
        
        emojis = []
        for text in texts:
            found = emoji_pattern.findall(text)
            emojis.extend(found)
        
        return emojis
    
    def analyze_keywords(self, texts: List[str]) -> Dict:
        """
        Analyze keyword usage and detect trending terms.
        
        Args:
            texts: List of text strings
            
        Returns:
            Dictionary with keyword analysis
        """
        # Combine all text
        combined_text = ' '.join(texts).lower()
        
        # Find trending keywords
        found_trending = []
        for keyword in self.TRENDING_KEYWORDS:
            if keyword in combined_text:
                found_trending.append(keyword)
        
        # Extract all words
        words = re.findall(r'\b\w+\b', combined_text)
        
        # Get word frequency
        word_freq = Counter(words)
        most_common = word_freq.most_common(10)
        
        # Calculate keyword density
        total_words = len(words)
        trending_count = len(found_trending)
        keyword_density = (trending_count / total_words * 100) if total_words > 0 else 0
        
        return {
            'trending_keywords_found': found_trending,
            'trending_keyword_count': trending_count,
            'keyword_density': round(keyword_density, 2),
            'most_common_words': most_common[:5],
            'total_words': total_words
        }
    
    def calculate_readability_score(self, texts: List[str]) -> float:
        """
        Calculate text readability score (simplified).
        
        Args:
            texts: List of text strings
            
        Returns:
            Readability score (0-100)
        """
        if not texts:
            return 0
        
        scores = []
        
        for text in texts:
            # Factors for readability:
            # 1. Text length (shorter is better for short-form)
            length_score = max(0, 100 - len(text))
            
            # 2. Word count (3-10 words is optimal)
            words = text.split()
            word_count = len(words)
            if 3 <= word_count <= 10:
                word_score = 100
            elif word_count < 3:
                word_score = 60
            else:
                word_score = max(40, 100 - (word_count - 10) * 5)
            
            # 3. Uppercase usage (some is good, all caps is bad)
            upper_ratio = sum(1 for c in text if c.isupper()) / len(text) if text else 0
            if 0.1 <= upper_ratio <= 0.5:
                case_score = 100
            elif upper_ratio > 0.8:
                case_score = 30  # All caps is hard to read
            else:
                case_score = 70
            
            # Combined score
            text_score = (length_score * 0.3 + word_score * 0.4 + case_score * 0.3)
            scores.append(text_score)
        
        avg_score = np.mean(scores) if scores else 0
        return round(avg_score, 1)
    
    def calculate_caption_score(self, keyword_data: Dict, hashtags: List[str],
                               emojis: List[str], readability: float) -> Dict:
        """
        Calculate overall caption score.
        
        Args:
            keyword_data: Keyword analysis results
            hashtags: List of hashtags
            emojis: List of emojis
            readability: Readability score
            
        Returns:
            Dictionary with caption score and breakdown
        """
        # Keyword score (based on trending keywords found)
        keyword_count = keyword_data['trending_keyword_count']
        if keyword_count >= 3:
            keyword_score = 100
        elif keyword_count >= 1:
            keyword_score = 70
        else:
            keyword_score = 30
        
        # Hashtag score
        hashtag_count = len(hashtags)
        if self.OPTIMAL_HASHTAG_MIN <= hashtag_count <= self.OPTIMAL_HASHTAG_MAX:
            hashtag_score = 100
        elif hashtag_count == 0:
            hashtag_score = 20
        elif hashtag_count < self.OPTIMAL_HASHTAG_MIN:
            hashtag_score = 60
        else:
            # Too many hashtags
            hashtag_score = max(40, 100 - (hashtag_count - self.OPTIMAL_HASHTAG_MAX) * 10)
        
        # Emoji score
        emoji_count = len(emojis)
        if self.OPTIMAL_EMOJI_MIN <= emoji_count <= self.OPTIMAL_EMOJI_MAX:
            emoji_score = 100
        elif emoji_count == 0:
            emoji_score = 50
        else:
            emoji_score = 70
        
        # Overall caption score (weighted average)
        caption_score = (
            keyword_score * 0.35 +
            hashtag_score * 0.25 +
            emoji_score * 0.15 +
            readability * 0.25
        )
        
        return {
            'caption_score': round(caption_score, 1),
            'breakdown': {
                'keyword_score': round(keyword_score, 1),
                'hashtag_score': round(hashtag_score, 1),
                'emoji_score': round(emoji_score, 1),
                'readability_score': round(readability, 1)
            }
        }
    
    def analyze_captions(self, frames: List[np.ndarray], fps: float = 30.0) -> Dict:
        """
        Perform complete caption analysis.
        
        Args:
            frames: List of video frames
            fps: Frames per second (used for sampling frequency)
            
        Returns:
            Complete caption analysis results
        """
        logger.info("Performing caption analysis...")
        
        if not frames:
            logger.warning("No frames provided for caption analysis")
            return {
                'caption_score': 0,
                'text_analysis': {},
                'hashtag_analysis': {},
                'emoji_analysis': {}
            }
        
        # Extract text from frames
        texts = self.extract_text_from_frames(frames, fps=fps)
        
        if not texts:
            logger.warning("No text detected in video")
            return {
                'caption_score': 0,
                'text_analysis': {
                    'has_text': False,
                    'text_count': 0
                },
                'hashtag_analysis': {'hashtags': [], 'count': 0},
                'emoji_analysis': {'emojis': [], 'count': 0},
                'keyword_analysis': {},
                'breakdown': {}
            }
        
        # Detect hashtags
        hashtags = self.detect_hashtags(texts)
        
        # Detect emojis
        emojis = self.detect_emojis(texts)
        
        # Analyze keywords
        keyword_data = self.analyze_keywords(texts)
        
        # Calculate readability
        readability = self.calculate_readability_score(texts)
        
        # Calculate overall caption score
        score_data = self.calculate_caption_score(keyword_data, hashtags, emojis, readability)
        
        logger.info(f"Caption analysis complete. Score: {score_data['caption_score']}/100")
        
        return {
            'caption_score': score_data['caption_score'],
            'breakdown': score_data['breakdown'],
            'text_analysis': {
                'has_text': True,
                'text_count': len(texts),
                'text_samples': texts[:3],  # First 3 samples
                'readability_score': readability
            },
            'hashtag_analysis': {
                'hashtags': hashtags,
                'count': len(hashtags)
            },
            'emoji_analysis': {
                'emojis': emojis[:5],  # First 5 emojis
                'count': len(emojis)
            },
            'keyword_analysis': keyword_data
        }


if __name__ == "__main__":
    # Example usage
    print("Caption Analyzer Module")
    print("This module is designed to be used with video_processor.py")
    print("\nExample usage:")
    print("  from caption_analyzer import CaptionAnalyzer")
    print("  analyzer = CaptionAnalyzer()")
    print("  result = analyzer.analyze_captions(frames)")
