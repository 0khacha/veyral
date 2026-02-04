# Veyral - Video Analysis Modules

This directory contains the core video analysis modules used by the Veyral API.

## Overview

These modules are imported and used by the API services to perform detailed video analysis. They are not meant to be run directly but are integrated into the FastAPI backend.

## Modules

### Core Analysis
- **`video_processor.py`** - Video loading, frame extraction, face detection, motion analysis
- **`hook_analyzer.py`** - Hook analysis (first 3 seconds): text detection, composition, scoring
- **`pacing_analyzer.py`** - Pacing analysis: scene changes, cuts per second, retention metrics
- **`caption_analyzer.py`** - Caption analysis: OCR, hashtags, emojis, keywords extraction
- **`recommender.py`** - Recommendation engine: generates actionable suggestions

### Configuration & Utilities
- **`config.py`** - Configuration constants and analysis thresholds
- **`utils.py`** - Utility functions for data processing

## Integration

These modules are imported by:
- `api/services/video_service.py`
- `api/services/enhanced_video_service.py`
- `api/services/metadata_extractor.py`

Example usage in API:
```python
from backend.video_processor import VideoProcessor
from backend.hook_analyzer import HookAnalyzer
from backend.pacing_analyzer import PacingAnalyzer
from backend.caption_analyzer import CaptionAnalyzer
from backend.recommender import RecommendationEngine
```

## Module Dependencies

```
API Services
├── video_processor.py (base video processing)
├── hook_analyzer.py (first 3 seconds analysis)
├── pacing_analyzer.py (scene changes, cuts)
├── caption_analyzer.py (OCR, text extraction)
├── recommender.py (actionable insights)
├── config.py (thresholds and constants)
└── utils.py (helper functions)
```

## Analysis Output

These modules generate structured data including:
- Overall viral score (0-100)
- Individual component scores (hook, pacing, caption)
- Detailed metrics for each category
- Prioritized recommendations
- Viral potential prediction

## Technologies

- **OpenCV** - Video processing and frame extraction
- **EasyOCR** - Text detection and extraction
- **NumPy** - Numerical computations
- **MoviePy** - Video manipulation
- **Face Recognition** - Face detection in videos

