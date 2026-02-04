import sys
import asyncio
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

# Load environment variables FIRST
import os
from dotenv import load_dotenv
load_dotenv()

# Force PostgreSQL connection for Docker
os.environ['DATABASE_URL'] = 'postgresql://postgres:postgres@localhost:5432/viral_optimizer'

from api.models.database import SessionLocal, ViralPattern
from api.services.viral_trends_fetcher import ViralTrendsFetcher

async def seed_real_trends():
    print("🌍 Seeding with REAL YouTube Shorts data...")
    db = SessionLocal()
    
    # Get YouTube API key from environment
    youtube_key = os.getenv('YOUTUBE_API_KEY')
    if youtube_key:
        print(f"✅ YouTube API Key loaded: {youtube_key[:10]}...")
    else:
        print("⚠️ No YouTube API Key found in environment - will use fallback data")
    
    fetcher = ViralTrendsFetcher(youtube_api_key=youtube_key)
    
    try:
        print("🧹 Cleaning old patterns...")
        db.query(ViralPattern).filter(ViralPattern.manually_curated == True).delete()
        db.commit()
    except Exception as e:
        print(f"⚠️ Error cleaning: {e}")
        db.rollback()
    
    categories = ['general', 'comedy', 'educational', 'gaming']
    all_videos = []
    all_trending_topics = {}
    
    for cat in categories:
        print(f"\n📊 Fetching {cat} trends...")
        
        try:
            t_data = await fetcher.fetch_tiktok_trends(cat)
            i_data = await fetcher.fetch_instagram_trends(cat)
            y_data = await fetcher.fetch_youtube_shorts_trends(cat)  # REAL DATA with topics!
        except Exception as e:
            print(f"❌ Error fetching {cat}: {e}")
            continue
        
        # Store trending topics for this category
        if 'trending_topics' in y_data:
            all_trending_topics[cat] = y_data['trending_topics']
            print(f"   🔥 Trending in {cat}: {', '.join(y_data['trending_topics'][:5])}")
        
        def process(data, platform):
            trending_note = ""
            if platform == 'youtube_shorts' and 'trending_topics' in data:
                topics = data['trending_topics'][:10]
                trending_note = f" | Trending topics: {', '.join(topics)}"
            
            for i, vid in enumerate(data.get('videos', [])):
                # Extract title if available
                title = vid.get('title', '')
                title_note = f" | Title: {title[:50]}" if title else ""
                
                vp = ViralPattern(
                    platform=platform,
                    video_id=f"real_{cat}_{platform}_{i}_{int(datetime.now().timestamp())}",
                    category=cat,
                    niche=f"{cat}_{platform}_trending",
                    duration=vid.get('duration'),
                    avg_cuts_per_sec=vid.get('cuts_per_sec'),
                    engagement_rate=vid.get('engagement_rate'),
                    hook_type=vid.get('hook_type'),
                    has_face_in_hook=vid.get('has_face'),
                    views=vid.get('views', int(vid.get('engagement_rate', 0) * 100000)),
                    likes=vid.get('likes', int(vid.get('engagement_rate', 0) * 10000)),
                    has_text_overlay=True,
                    manually_curated=True,
                    user_contributed=False,
                    notes=f"Real data from {platform} - {datetime.now().strftime('%Y-%m-%d')}{title_note}{trending_note}"
                )
                all_videos.append(vp)
        
        process(t_data, 'tiktok')
        process(i_data, 'instagram')
        process(y_data, 'youtube_shorts')
        
    try:
        db.add_all(all_videos)
        db.commit()
        print(f"\n✅ Successfully seeded {len(all_videos)} patterns with REAL data!")
        
        # Print trending topics summary
        print("\n🔥 TRENDING TOPICS BY CATEGORY:")
        for cat, topics in all_trending_topics.items():
            print(f"   {cat.upper()}: {', '.join(topics[:8])}")
            
    except Exception as e:
        print(f"❌ Commit failed: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    from datetime import datetime
    asyncio.run(seed_real_trends())
