"""
Configuration Module

Central configuration for the viral video optimizer.
Contains scoring weights, thresholds, and constants.

Author: Viral Video Optimizer Team
"""

# Video Processing Settings
DEFAULT_HOOK_DURATION = 3  # seconds
DEFAULT_SAMPLE_RATE = 10  # Process every Nth frame for OCR

# Scoring Weights (must sum to 100)
SCORE_WEIGHTS = {
    'hook': 40,      # Hook is most important (first 3 seconds)
    'pacing': 30,    # Pacing and retention
    'caption': 30    # Captions and text optimization
}

# Hook Analysis Thresholds
HOOK_THRESHOLDS = {
    'face_weight': 25,
    'text_weight': 20,
    'motion_weight': 20,
    'audio_weight': 20,
    'composition_weight': 15
}

# Pacing Analysis Thresholds
PACING_THRESHOLDS = {
    'optimal_cps_min': 0.5,   # Cuts per second minimum
    'optimal_cps_max': 2.0,   # Cuts per second maximum
    'scene_change_threshold': 0.3,  # Histogram correlation threshold
    'low_engagement_threshold': 10  # Motion score threshold for "boring" segments
}

# Caption Analysis Thresholds
CAPTION_THRESHOLDS = {
    'optimal_hashtag_min': 3,
    'optimal_hashtag_max': 5,
    'optimal_emoji_min': 1,
    'optimal_emoji_max': 3,
    'min_text_length': 3  # Minimum characters to consider as valid text
}

# Optimal Video Lengths by Content Type (in seconds)
OPTIMAL_LENGTHS = {
    'general': (15, 60),
    'tutorial': (30, 90),
    'comedy': (10, 30),
    'educational': (30, 90),
    'entertainment': (15, 45),
    'product_review': (20, 60),
    'storytelling': (30, 90)
}

# Trending Keywords (simplified - would be dynamic in production)
TRENDING_KEYWORDS = {
    'secret', 'hack', 'tip', 'trick', 'viral', 'crazy', 'insane', 'amazing',
    'shocking', 'unbelievable', 'must', 'watch', 'tutorial', 'how to', 'diy',
    'life-changing', 'game-changer', 'mind-blowing', 'you need', 'before',
    'after', 'transformation', 'results', 'proof', 'real', 'honest', 'review',
    'tested', 'works', 'easy', 'simple', 'quick', 'fast', 'best', 'worst'
}

# Viral Score Ranges
VIRAL_SCORE_RANGES = {
    'very_high': 80,  # 80+ = Very high viral potential
    'high': 65,       # 65-79 = High viral potential
    'medium': 50,     # 50-64 = Medium viral potential
    'low_medium': 35, # 35-49 = Low-medium viral potential
    'low': 0          # 0-34 = Low viral potential
}

# File Settings
SUPPORTED_VIDEO_FORMATS = ['.mp4', '.mov', '.avi', '.mkv', '.webm']
MAX_VIDEO_DURATION = 180  # Maximum 3 minutes
MIN_VIDEO_DURATION = 5    # Minimum 5 seconds

# EasyOCR Settings
EASYOCR_GPU = False  # Set to True if you have CUDA-capable GPU
EASYOCR_LANGUAGES = ['en']  # English only for speed

# Logging Settings
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
