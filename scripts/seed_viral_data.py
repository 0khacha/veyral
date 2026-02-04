import sys
import asyncio
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from api.models.database import SessionLocal, ViralPattern
from api.services.viral_trends_fetcher import ViralTrendsFetcher

async def seed_trends():
    db = SessionLocal()
    fetcher = ViralTrendsFetcher()
    
    print("🧹 Cleaning old manual patterns...")
    try:
        db.query(ViralPattern).filter(ViralPattern.manually_curated == True).delete()
        db.commit()
    except Exception as e:
        print(f"⚠️ Error cleaning patterns: {e}")
        db.rollback()
    
    categories = ['general', 'comedy', 'educational', 'gaming']
    all_videos = []
    
    print("🌍 Fetching real-time trends using ViralTrendsFetcher...")
    
    for cat in categories:
        print(f"  - Fetching {cat} trends...")
        
        # Fetch from platforms directly to maintain structure
        try:
             t_data = await fetcher.fetch_tiktok_trends(cat)
             i_data = await fetcher.fetch_instagram_trends(cat)
             y_data = await fetcher.fetch_youtube_shorts_trends(cat)
        except Exception as e:
             print(f"❌ Error fetching for {cat}: {e}")
             continue
        
        def process(data, platform):
            for i, vid in enumerate(data.get('videos', [])):
                vp = ViralPattern(
                    platform=platform,
                    video_id=f"trend_{cat}_{platform}_{i}",
                    category=cat,
                    niche=f"{cat}_{platform}_trending",
                    
                    # Metrics from Fetcher
                    duration=vid.get('duration'),
                    avg_cuts_per_sec=vid.get('cuts_per_sec'),
                    engagement_rate=vid.get('engagement_rate'),
                    hook_type=vid.get('hook_type'),
                    has_face_in_hook=vid.get('has_face'),
                    
                    # Calculated/Derived
                    views=int(vid.get('engagement_rate', 0) * 100000), 
                    likes=int(vid.get('engagement_rate', 0) * 10000),
                    has_text_overlay=True,  # Default assumption
                    
                    manually_curated=True,
                    user_contributed=False,
                    notes=f"Fetched via ViralTrendsFetcher ({platform})"
                )
                all_videos.append(vp)
        
        process(t_data, 'tiktok')
        process(i_data, 'instagram')
        process(y_data, 'youtube_shorts')
        
    try:
        db.add_all(all_videos)
        db.commit()
        print(f"✅ Successfully seeded {len(all_videos)} trending videos from ViralTrendsFetcher")
    except Exception as e:
        print(f"❌ Database commit failed: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(seed_trends())
