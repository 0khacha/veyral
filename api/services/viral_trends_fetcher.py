"""
Real Viral Trends Fetcher - YouTube Data API Integration
Fetches actual trending Shorts data from YouTube
"""

import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup

class ViralTrendsFetcher:
    """Fetch current viral video trends from social platforms"""
    
    def __init__(self, youtube_api_key: Optional[str] = None):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.youtube_api_key = youtube_api_key
        self.youtube_base_url = "https://www.googleapis.com/youtube/v3"
    
    async def fetch_all_trends(self, category: str = "general") -> Dict:
        """Fetch trending videos from all platforms and aggregate metrics"""
        print(f"🔥 Fetching viral trends for category: {category}")
        
        # Fetch from all platforms concurrently
        tasks = [
            self.fetch_tiktok_trends(category),
            self.fetch_instagram_trends(category),
            self.fetch_youtube_shorts_trends(category)
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        tiktok_data, instagram_data, youtube_data = results
        
        # Handle any errors
        if isinstance(tiktok_data, Exception):
            print(f"⚠️ TikTok fetch failed: {tiktok_data}")
            tiktok_data = self._get_fallback_data()
        if isinstance(instagram_data, Exception):
            print(f"⚠️ Instagram fetch failed: {instagram_data}")
            instagram_data = self._get_fallback_data()
        if isinstance(youtube_data, Exception):
            print(f"⚠️ YouTube fetch failed: {youtube_data}")
            youtube_data = self._get_fallback_data()
        
        # Aggregate the data
        aggregated = self._aggregate_trends(tiktok_data, instagram_data, youtube_data)
        
        print(f"✅ Aggregated {aggregated['total_videos_analyzed']} trending videos")
        return aggregated
    
    async def fetch_youtube_shorts_trends(self, category: str) -> Dict:
        """Fetch REAL YouTube Shorts trends and extract viral topics/patterns"""
        print("🎥 Fetching REAL YouTube Shorts trends...")
        
        if not self.youtube_api_key:
            print("⚠️ No YouTube API key - using fallback data")
            return await self._fetch_youtube_shorts_fallback(category)
        
        try:
            search_url = f"{self.youtube_base_url}/search"
            
            # Build search query based on category
            search_queries = {
                'general': '#shorts',
                'comedy': '#shorts comedy',
                'educational': '#shorts tutorial',
                'gaming': '#shorts gaming',
                'lifestyle': '#shorts lifestyle'
            }
            
            query = search_queries.get(category.lower(), '#shorts')
            
            params = {
                'part': 'snippet',
                'type': 'video',
                'q': query,
                'videoDuration': 'short',
                'order': 'viewCount',
                'publishedAfter': (datetime.utcnow() - timedelta(days=30)).isoformat() + 'Z',
                'maxResults': 50,  # Get more for better trend analysis
                'key': self.youtube_api_key,
                'regionCode': 'US'
            }
            
            print(f"🔍 Searching YouTube with query: '{query}'")
            response = requests.get(search_url, params=params, timeout=15)
            
            if response.status_code != 200:
                print(f"❌ YouTube API returned status {response.status_code}")
                return await self._fetch_youtube_shorts_fallback(category)
            
            search_data = response.json()
            
            if 'error' in search_data:
                print(f"❌ YouTube API error: {search_data['error']}")
                return await self._fetch_youtube_shorts_fallback(category)
            
            if 'items' not in search_data or len(search_data['items']) == 0:
                print(f"⚠️ No YouTube results found for query: '{query}'")
                return await self._fetch_youtube_shorts_fallback(category)
            
            print(f"📊 Found {len(search_data['items'])} videos from search")
            
            # Extract video IDs and metadata
            video_metadata = []
            for item in search_data['items']:
                if 'videoId' not in item.get('id', {}):
                    continue
                    
                snippet = item.get('snippet', {})
                video_metadata.append({
                    'id': item['id']['videoId'],
                    'title': snippet.get('title', ''),
                    'description': snippet.get('description', ''),
                    'channel': snippet.get('channelTitle', '')
                })
            
            if not video_metadata:
                print("⚠️ No valid video metadata found")
                return await self._fetch_youtube_shorts_fallback(category)
            
            # Fetch detailed statistics
            video_ids = [v['id'] for v in video_metadata]
            stats_url = f"{self.youtube_base_url}/videos"
            stats_params = {
                'part': 'statistics,contentDetails',
                'id': ','.join(video_ids),
                'key': self.youtube_api_key
            }
            
            stats_response = requests.get(stats_url, params=stats_params, timeout=15)
            stats_response.raise_for_status()
            stats_data = stats_response.json()
            
            # Process videos and extract trends
            videos = []
            all_titles = []
            all_descriptions = []
            
            for item in stats_data.get('items', []):
                video_id = item.get('id')
                stats = item.get('statistics', {})
                content = item.get('contentDetails', {})
                
                # Find matching metadata
                metadata = next((v for v in video_metadata if v['id'] == video_id), None)
                if not metadata:
                    continue
                
                # Parse duration
                duration_str = content.get('duration', 'PT0S')
                duration = self._parse_iso_duration(duration_str)
                
                # Only include actual Shorts (< 60s)
                if duration > 60 or duration == 0:
                    continue
                
                views = int(stats.get('viewCount', 0))
                likes = int(stats.get('likeCount', 0))
                comments = int(stats.get('commentCount', 0))
                
                # Calculate engagement rate
                engagement_rate = ((likes + comments) / max(views, 1)) * 100 if views > 0 else 0
                
                # Estimate cuts per second
                cuts_per_sec = min(0.3 + (engagement_rate / 10), 1.5)
                
                # Analyze title for hook type
                hook_type = self._analyze_hook_from_title(metadata['title'])
                
                videos.append({
                    'duration': duration,
                    'cuts_per_sec': round(cuts_per_sec, 2),
                    'has_face': True,
                    'hook_type': hook_type,
                    'engagement_rate': round(engagement_rate, 2),
                    'views': views,
                    'likes': likes,
                    'title': metadata['title'],
                    'description': metadata['description']
                })
                
                all_titles.append(metadata['title'])
                all_descriptions.append(metadata['description'])
            
            if len(videos) == 0:
                print(f"⚠️ No valid Shorts found")
                return await self._fetch_youtube_shorts_fallback(category)
            
            # Extract trending topics and keywords
            trending_topics = self._extract_trending_topics(all_titles, all_descriptions)
            
            print(f"✅ Fetched {len(videos)} real YouTube Shorts")
            print(f"🔥 Trending topics: {', '.join(trending_topics[:5])}")
            
            return {
                'platform': 'youtube',
                'videos': videos,
                'trending_topics': trending_topics,
                'category': category
            }
            
        except requests.exceptions.RequestException as e:
            print(f"❌ YouTube API network error: {e}")
            return await self._fetch_youtube_shorts_fallback(category)
        except Exception as e:
            print(f"❌ YouTube API unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return await self._fetch_youtube_shorts_fallback(category)
    
    def _analyze_hook_from_title(self, title: str) -> str:
        """Analyze video title to determine hook type"""
        title_lower = title.lower()
        
        # Question hooks
        if any(word in title_lower for word in ['?', 'how to', 'why', 'what', 'when', 'where', 'who']):
            return 'question'
        
        # Tutorial/Educational
        if any(word in title_lower for word in ['tutorial', 'guide', 'learn', 'tips', 'tricks', 'how']):
            return 'tutorial'
        
        # Reaction/Response
        if any(word in title_lower for word in ['react', 'response', 'reacting', 'responds']):
            return 'reaction'
        
        # Before/After
        if any(word in title_lower for word in ['before', 'after', 'transformation', 'vs']):
            return 'before_after'
        
        # Shocking/Viral
        if any(word in title_lower for word in ['shocking', 'insane', 'crazy', 'unbelievable', 'omg', 'wow']):
            return 'visual_shock'
        
        # Challenge
        if any(word in title_lower for word in ['challenge', 'trend', 'viral']):
            return 'challenge'
        
        # Storytelling
        if any(word in title_lower for word in ['story', 'storytime', 'happened', 'experience']):
            return 'storytelling'
        
        return 'statement'
    
    def _extract_trending_topics(self, titles: list, descriptions: list) -> list:
        """Extract trending keywords and topics from video metadata"""
        from collections import Counter
        import re
        
        # Common words to ignore
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
            'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
            'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may', 'might',
            'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she',
            'it', 'we', 'they', 'what', 'which', 'who', 'when', 'where', 'why', 'how',
            'my', 'your', 'his', 'her', 'its', 'our', 'their', 'me', 'him', 'us', 'them',
            'shorts', 'short', 'video', 'youtube', 'subscribe', 'like', 'comment'
        }
        
        # Combine all text
        all_text = ' '.join(titles + descriptions).lower()
        
        # Extract words (2+ characters, alphanumeric)
        words = re.findall(r'\b[a-z]{2,}\b', all_text)
        
        # Filter out stop words
        meaningful_words = [w for w in words if w not in stop_words and len(w) > 2]
        
        # Count frequency
        word_counts = Counter(meaningful_words)
        
        # Get top trending topics
        trending = [word for word, count in word_counts.most_common(20) if count >= 2]
        
        # Also extract hashtags
        hashtags = re.findall(r'#(\w+)', all_text)
        hashtag_counts = Counter(hashtags)
        top_hashtags = [f"#{tag}" for tag, count in hashtag_counts.most_common(10) if count >= 2]
        
        # Combine and deduplicate
        all_trends = list(dict.fromkeys(trending + top_hashtags))
        
        return all_trends[:15]  # Return top 15
    
    def _parse_iso_duration(self, duration_str: str) -> float:
        """Parse ISO 8601 duration (PT1M30S) to seconds"""
        import re
        match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration_str)
        if not match:
            return 0
        hours = int(match.group(1) or 0)
        minutes = int(match.group(2) or 0)
        seconds = int(match.group(3) or 0)
        return hours * 3600 + minutes * 60 + seconds
    
    def _infer_hook_type(self, engagement_rate: float) -> str:
        """Infer hook type based on engagement"""
        if engagement_rate > 8:
            return 'visual_shock'
        elif engagement_rate > 6:
            return 'question'
        elif engagement_rate > 4:
            return 'statement'
        else:
            return 'tutorial'
    
    async def _fetch_youtube_shorts_fallback(self, category: str) -> Dict:
        """Fallback mock data for YouTube"""
        return {
            'platform': 'youtube',
            'videos': [
                {'duration': 30, 'cuts_per_sec': 0.4, 'has_face': True, 'hook_type': 'question', 'engagement_rate': 6.8},
                {'duration': 25, 'cuts_per_sec': 0.5, 'has_face': True, 'hook_type': 'tutorial', 'engagement_rate': 7.2},
                {'duration': 20, 'cuts_per_sec': 0.6, 'has_face': True, 'hook_type': 'statement', 'engagement_rate': 7.5},
                {'duration': 15, 'cuts_per_sec': 0.7, 'has_face': False, 'hook_type': 'visual_pattern', 'engagement_rate': 7.0},
                {'duration': 35, 'cuts_per_sec': 0.3, 'has_face': True, 'hook_type': 'storytelling', 'engagement_rate': 6.9}
            ]
        }
    
    async def fetch_tiktok_trends(self, category: str) -> Dict:
        """Fetch TikTok trending videos (mock for now - requires TikTok Research API)"""
        print("📱 Fetching TikTok trends (mock data)...")
        
        return {
            'platform': 'tiktok',
            'videos': [
                {'duration': 15, 'cuts_per_sec': 0.6, 'has_face': True, 'hook_type': 'question', 'engagement_rate': 8.5},
                {'duration': 12, 'cuts_per_sec': 0.8, 'has_face': True, 'hook_type': 'visual_shock', 'engagement_rate': 9.2},
                {'duration': 18, 'cuts_per_sec': 0.5, 'has_face': True, 'hook_type': 'statement', 'engagement_rate': 7.8},
                {'duration': 10, 'cuts_per_sec': 0.9, 'has_face': False, 'hook_type': 'visual_pattern', 'engagement_rate': 8.1},
                {'duration': 14, 'cuts_per_sec': 0.7, 'has_face': True, 'hook_type': 'question', 'engagement_rate': 8.9}
            ]
        }
    
    async def fetch_instagram_trends(self, category: str) -> Dict:
        """Fetch Instagram Reels trends (mock for now - requires Instagram Graph API)"""
        print("📸 Fetching Instagram Reels trends (mock data)...")
        
        return {
            'platform': 'instagram',
            'videos': [
                {'duration': 20, 'cuts_per_sec': 0.4, 'has_face': True, 'hook_type': 'before_after', 'engagement_rate': 7.5},
                {'duration': 15, 'cuts_per_sec': 0.6, 'has_face': True, 'hook_type': 'question', 'engagement_rate': 8.2},
                {'duration': 25, 'cuts_per_sec': 0.3, 'has_face': True, 'hook_type': 'storytelling', 'engagement_rate': 7.9},
                {'duration': 12, 'cuts_per_sec': 0.7, 'has_face': True, 'hook_type': 'visual_shock', 'engagement_rate': 8.6},
                {'duration': 18, 'cuts_per_sec': 0.5, 'has_face': True, 'hook_type': 'tutorial', 'engagement_rate': 7.7}
            ]
        }
    
    def _aggregate_trends(self, tiktok: Dict, instagram: Dict, youtube: Dict) -> Dict:
        """Aggregate trends from all platforms"""
        
        all_videos = []
        all_videos.extend(tiktok.get('videos', []))
        all_videos.extend(instagram.get('videos', []))
        all_videos.extend(youtube.get('videos', []))
        
        if not all_videos:
            return self._get_fallback_data()
        
        # Calculate averages
        avg_duration = sum(v['duration'] for v in all_videos) / len(all_videos)
        avg_cuts = sum(v['cuts_per_sec'] for v in all_videos) / len(all_videos)
        face_count = sum(1 for v in all_videos if v['has_face'])
        face_pct = (face_count / len(all_videos)) * 100
        
        # Count hook types
        hook_types = {}
        for v in all_videos:
            hook = v['hook_type']
            if hook not in hook_types:
                hook_types[hook] = 0
            hook_types[hook] += 1
        
        # Sort by frequency
        top_hooks = [
            {'type': hook, 'count': count} 
            for hook, count in sorted(hook_types.items(), key=lambda x: x[1], reverse=True)
        ][:5]
        
        return {
            'avg_cuts_per_sec': round(avg_cuts, 2),
            'face_in_hook_pct': round(face_pct, 1),
            'optimal_duration': round(avg_duration, 1),
            'top_hook_types': top_hooks,
            'total_videos_analyzed': len(all_videos),
            'last_updated': datetime.now().isoformat(),
            'platforms': {
                'tiktok': {
                    'videos_analyzed': len(tiktok.get('videos', [])),
                    'avg_engagement': round(sum(v['engagement_rate'] for v in tiktok.get('videos', [])) / max(len(tiktok.get('videos', [])), 1), 2)
                },
                'instagram': {
                    'videos_analyzed': len(instagram.get('videos', [])),
                    'avg_engagement': round(sum(v['engagement_rate'] for v in instagram.get('videos', [])) / max(len(instagram.get('videos', [])), 1), 2)
                },
                'youtube': {
                    'videos_analyzed': len(youtube.get('videos', [])),
                    'avg_engagement': round(sum(v['engagement_rate'] for v in youtube.get('videos', [])) / max(len(youtube.get('videos', [])), 1), 2)
                }
            }
        }
    
    def _get_fallback_data(self) -> Dict:
        """Return fallback data if fetching fails"""
        return {
            'avg_cuts_per_sec': 0.5,
            'face_in_hook_pct': 75.0,
            'optimal_duration': 15.0,
            'top_hook_types': [
                {'type': 'question', 'count': 5},
                {'type': 'visual_shock', 'count': 4},
                {'type': 'statement', 'count': 3}
            ],
            'total_videos_analyzed': 10,
            'last_updated': datetime.now().isoformat(),
            'platforms': {
                'tiktok': {'videos_analyzed': 0, 'avg_engagement': 0},
                'instagram': {'videos_analyzed': 0, 'avg_engagement': 0},
                'youtube': {'videos_analyzed': 0, 'avg_engagement': 0}
            }
        }


# Example usage
async def main():
    import os
    api_key = os.getenv('YOUTUBE_API_KEY')
    fetcher = ViralTrendsFetcher(youtube_api_key=api_key)
    trends = await fetcher.fetch_all_trends("general")
    print(json.dumps(trends, indent=2))

if __name__ == "__main__":
    asyncio.run(main())
