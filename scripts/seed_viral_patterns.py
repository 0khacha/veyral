import sys
import os
from datetime import datetime

# Add the project root to the python path so we can import api modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from api.models.database import ViralPattern, SessionLocal
from backend.scripts.curated_viral_examples import CURATED_VIRAL_VIDEOS

def seed_curated_patterns():
    """Load manually curated viral examples into database"""
    
    db = SessionLocal()
    
    total_added = 0
    
    for category, videos in CURATED_VIRAL_VIDEOS.items():
        print(f"\nSeeding {category} category...")
        
        for video in videos:
            # Check if already exists
            existing = db.query(ViralPattern).filter_by(
                video_id=video['video_id']
            ).first()
            
            if existing:
                print(f"  Skipping {video['video_id']} - already exists")
                continue
            
            # Calculate engagement rate
            engagement_rate = video['likes'] / video['views'] if video['views'] > 0 else 0
            
            # Create pattern
            pattern = ViralPattern(
                platform=video['platform'],
                video_id=video['video_id'],
                category=category,
                views=video['views'],
                likes=video['likes'],
                engagement_rate=engagement_rate,
                duration=video['duration'],
                hook_type=video['hook_type'],
                avg_cuts_per_sec=video['avg_cuts_per_sec'],
                has_face_in_hook=video['has_face_in_hook'],
                has_text_overlay=video['has_text_overlay'],
                manually_curated=True,
                user_contributed=False,
                notes=video.get('notes', '')
            )
            
            db.add(pattern)
            total_added += 1
            print(f"  Added {video['video_id']}")
    
    db.commit()
    db.close()
    
    print(f"\nSuccessfully added {total_added} viral patterns!")
    print(f"Tip: Update curated_viral_examples.py weekly with new trends")

if __name__ == "__main__":
    seed_curated_patterns()
