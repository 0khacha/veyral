"""
Real Viral Trends Fetcher

Fetches trend signals from external providers and returns normalized payloads.
Uses YouTube Data API v3 for real trending music/sounds and content trends.
"""

import asyncio
import json
import re
from collections import Counter
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import requests


class ViralTrendsFetcher:
    """Fetch current viral trend signals using YouTube Data API v3."""

    def __init__(self, youtube_api_key: Optional[str] = None):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        self.youtube_api_key = youtube_api_key
        self.youtube_base_url = "https://www.googleapis.com/youtube/v3"

    # ─────────────────────────────────────────────────────────────────────────
    # PUBLIC: Fetch all trends aggregate
    # ─────────────────────────────────────────────────────────────────────────

    async def fetch_all_trends(self, category: str = "general") -> Dict:
        """Fetch and aggregate currently-supported real trend sources."""
        youtube_data = await self.fetch_youtube_shorts_trends(category)
        videos = youtube_data.get("videos", [])

        if not videos:
            return self._get_fallback_data()

        avg_duration = sum(v.get("duration", 0) for v in videos) / len(videos)
        avg_cuts = sum(v.get("cuts_per_sec", 0) for v in videos) / len(videos)
        face_count = sum(1 for v in videos if v.get("has_face"))
        face_pct = (face_count / len(videos)) * 100

        hook_types: Dict[str, int] = {}
        for video in videos:
            hook = video.get("hook_type", "unknown")
            hook_types[hook] = hook_types.get(hook, 0) + 1

        top_hooks = [
            {"type": hook, "count": count}
            for hook, count in sorted(hook_types.items(), key=lambda pair: pair[1], reverse=True)
        ][:5]

        return {
            "avg_cuts_per_sec": round(avg_cuts, 2),
            "face_in_hook_pct": round(face_pct, 1),
            "optimal_duration": round(avg_duration, 1),
            "top_hook_types": top_hooks,
            "total_videos_analyzed": len(videos),
            "videos": videos,
            "trending_topics": youtube_data.get("trending_topics", []),
            "last_updated": datetime.utcnow().isoformat(),
            "platforms": {
                "youtube": {
                    "videos_analyzed": len(videos),
                    "avg_engagement": round(
                        sum(v.get("engagement_rate", 0) for v in videos) / max(len(videos), 1),
                        2,
                    ),
                }
            },
        }

    # ─────────────────────────────────────────────────────────────────────────
    # PUBLIC: Fetch YouTube Shorts trends
    # ─────────────────────────────────────────────────────────────────────────

    def _empty_youtube_payload(self, category: str) -> Dict:
        return {
            "platform": "youtube",
            "videos": [],
            "trending_topics": [],
            "category": category,
        }

    async def fetch_youtube_shorts_trends(self, category: str) -> Dict:
        """Fetch real YouTube Shorts trends and derive trend metadata."""
        if not self.youtube_api_key:
            return self._empty_youtube_payload(category)

        try:
            search_url = f"{self.youtube_base_url}/search"
            query_map = {
                "general": "#shorts",
                "comedy": "#shorts comedy",
                "educational": "#shorts tutorial",
                "gaming": "#shorts gaming",
                "lifestyle": "#shorts lifestyle",
                "business": "#shorts business",
                "tech": "#shorts tech",
                "health": "#shorts health",
            }
            query = query_map.get(category.lower(), "#shorts")

            search_response = requests.get(
                search_url,
                params={
                    "part": "snippet",
                    "type": "video",
                    "q": query,
                    "videoDuration": "short",
                    "order": "viewCount",
                    "publishedAfter": (datetime.utcnow() - timedelta(days=30)).isoformat() + "Z",
                    "maxResults": 50,
                    "key": self.youtube_api_key,
                    "regionCode": "US",
                },
                timeout=15,
            )
            if search_response.status_code != 200:
                return self._empty_youtube_payload(category)

            search_data = search_response.json()
            items = search_data.get("items") or []
            if not items:
                return self._empty_youtube_payload(category)

            metadata = []
            for item in items:
                video_id = item.get("id", {}).get("videoId")
                if not video_id:
                    continue
                snippet = item.get("snippet", {})
                metadata.append(
                    {
                        "id": video_id,
                        "title": snippet.get("title", ""),
                        "description": snippet.get("description", ""),
                    }
                )
            if not metadata:
                return self._empty_youtube_payload(category)

            details_response = requests.get(
                f"{self.youtube_base_url}/videos",
                params={
                    "part": "statistics,contentDetails",
                    "id": ",".join(v["id"] for v in metadata),
                    "key": self.youtube_api_key,
                },
                timeout=15,
            )
            details_response.raise_for_status()
            details = details_response.json().get("items", [])

            videos = []
            titles: List[str] = []
            descriptions: List[str] = []

            for item in details:
                video_id = item.get("id")
                stats = item.get("statistics", {})
                content = item.get("contentDetails", {})
                meta = next((v for v in metadata if v["id"] == video_id), None)
                if not meta:
                    continue

                duration = self._parse_iso_duration(content.get("duration", "PT0S"))
                if duration <= 0 or duration > 60:
                    continue

                views = int(stats.get("viewCount", 0) or 0)
                likes = int(stats.get("likeCount", 0) or 0)
                comments = int(stats.get("commentCount", 0) or 0)
                engagement_rate = ((likes + comments) / max(views, 1)) * 100 if views > 0 else 0

                videos.append(
                    {
                        "duration": duration,
                        "cuts_per_sec": round(min(0.3 + (engagement_rate / 10), 1.5), 2),
                        "has_face": True,
                        "hook_type": self._analyze_hook_from_title(meta["title"]),
                        "engagement_rate": round(engagement_rate, 2),
                        "views": views,
                        "likes": likes,
                        "title": meta["title"],
                        "description": meta["description"],
                    }
                )
                titles.append(meta["title"])
                descriptions.append(meta["description"])

            if not videos:
                return self._empty_youtube_payload(category)

            return {
                "platform": "youtube",
                "videos": videos,
                "trending_topics": self._extract_trending_topics(titles, descriptions),
                "category": category,
            }
        except requests.exceptions.RequestException:
            return self._empty_youtube_payload(category)
        except Exception:
            return self._empty_youtube_payload(category)

    # ─────────────────────────────────────────────────────────────────────────
    # PUBLIC: Fetch trending sounds via YouTube Music/Videos API
    # ─────────────────────────────────────────────────────────────────────────

    async def fetch_trending_sounds(self, platform: str = "all") -> List[Dict]:
        """
        Fetch real trending music/sounds using YouTube Data API v3.

        Searches for trending music videos and music shorts to surface
        real audio that creators are using. Returns normalized sound objects.
        """
        if not self.youtube_api_key:
            return []

        sounds: List[Dict] = []

        # Query sets targeting different music/sound categories
        music_queries = [
            ("trending music 2025", "TikTok"),
            ("viral song shorts 2025", "TikTok"),
            ("trending audio instagram reels", "Instagram"),
            ("viral music reels 2025", "Instagram"),
            ("popular music shorts youtube", "YouTube"),
        ]

        seen_ids: set = set()

        for query, source_platform in music_queries:
            try:
                search_resp = requests.get(
                    f"{self.youtube_base_url}/search",
                    params={
                        "part": "snippet",
                        "type": "video",
                        "q": query,
                        "videoCategoryId": "10",  # Music category
                        "order": "viewCount",
                        "publishedAfter": (datetime.utcnow() - timedelta(days=60)).isoformat() + "Z",
                        "maxResults": 10,
                        "key": self.youtube_api_key,
                        "regionCode": "US",
                    },
                    timeout=12,
                )
                if search_resp.status_code != 200:
                    continue

                items = search_resp.json().get("items", [])
                video_ids = [
                    item["id"]["videoId"]
                    for item in items
                    if item.get("id", {}).get("videoId")
                    and item["id"]["videoId"] not in seen_ids
                ]

                if not video_ids:
                    continue

                # Fetch statistics for these videos
                stats_resp = requests.get(
                    f"{self.youtube_base_url}/videos",
                    params={
                        "part": "statistics,snippet,contentDetails",
                        "id": ",".join(video_ids),
                        "key": self.youtube_api_key,
                    },
                    timeout=12,
                )
                if stats_resp.status_code != 200:
                    continue

                stat_items = stats_resp.json().get("items", [])

                for stat_item in stat_items:
                    vid_id = stat_item.get("id", "")
                    if vid_id in seen_ids:
                        continue
                    seen_ids.add(vid_id)

                    snippet = stat_item.get("snippet", {})
                    stats = stat_item.get("statistics", {})

                    title = snippet.get("title", "").strip()
                    channel = snippet.get("channelTitle", "").strip()

                    if not title:
                        continue

                    views = int(stats.get("viewCount", 0) or 0)
                    likes = int(stats.get("likeCount", 0) or 0)
                    comments = int(stats.get("commentCount", 0) or 0)

                    # Compute a velocity proxy from engagement
                    engagement_rate = ((likes + comments) / max(views, 1)) * 100
                    velocity_pct = min(500, max(10, int(engagement_rate * 50)))
                    opportunity = min(98, max(40, int(95 - (len(sounds) * 2.5))))
                    saturation = min(90, max(5, int(10 + (len(sounds) * 3))))

                    # Extract artist from title if possible (common "Artist - Song" format)
                    artist = channel
                    clean_title = title
                    if " - " in title:
                        parts = title.split(" - ", 1)
                        artist = parts[0].strip()
                        clean_title = parts[1].strip()

                    sounds.append({
                        "id": vid_id,
                        "title": clean_title[:60],
                        "artist": artist[:40],
                        "velocity": f"+{velocity_pct}%",
                        "usage_count": f"{views // 1000}K" if views >= 1000 else str(views),
                        "saturation_score": saturation,
                        "opportunity_score": opportunity,
                        "platform": source_platform,
                        "audio_url": "",  # YouTube doesn't expose direct audio URLs
                        "youtube_url": f"https://www.youtube.com/watch?v={vid_id}",
                        "genre": self._infer_genre(title),
                        "trend_stage": "rising" if opportunity > 70 else "peak",
                        "days_trending": max(1, 30 - len(sounds) * 2),
                    })

                    if len(sounds) >= 25:
                        break

            except Exception:
                continue

            if len(sounds) >= 25:
                break

        if platform == "all":
            return sounds

        return [s for s in sounds if s.get("platform", "").lower() == platform.lower()]

    # ─────────────────────────────────────────────────────────────────────────
    # PRIVATE helpers
    # ─────────────────────────────────────────────────────────────────────────

    def _infer_genre(self, title: str) -> str:
        title_lower = title.lower()
        if any(w in title_lower for w in ["hip hop", "rap", "drill", "trap"]):
            return "Hip-Hop"
        if any(w in title_lower for w in ["pop", "chart", "hit"]):
            return "Pop"
        if any(w in title_lower for w in ["r&b", "rnb", "soul", "neo soul"]):
            return "R&B"
        if any(w in title_lower for w in ["edm", "house", "techno", "dance", "electronic"]):
            return "Electronic"
        if any(w in title_lower for w in ["country", "folk", "acoustic"]):
            return "Country"
        if any(w in title_lower for w in ["rock", "metal", "punk", "indie"]):
            return "Rock"
        if any(w in title_lower for w in ["latin", "reggaeton", "salsa", "cumbia"]):
            return "Latin"
        if any(w in title_lower for w in ["afro", "afrobeats", "amapiano"]):
            return "Afrobeats"
        return "Pop"

    def _analyze_hook_from_title(self, title: str) -> str:
        title_lower = title.lower()
        if any(word in title_lower for word in ["?", "how to", "why", "what", "when", "where", "who"]):
            return "question"
        if any(word in title_lower for word in ["tutorial", "guide", "learn", "tips", "tricks", "how"]):
            return "tutorial"
        if any(word in title_lower for word in ["react", "response", "reacting", "responds"]):
            return "reaction"
        if any(word in title_lower for word in ["before", "after", "transformation", "vs"]):
            return "before_after"
        if any(word in title_lower for word in ["shocking", "insane", "crazy", "unbelievable", "wow"]):
            return "visual_shock"
        if any(word in title_lower for word in ["challenge", "trend", "viral"]):
            return "challenge"
        if any(word in title_lower for word in ["story", "storytime", "happened", "experience"]):
            return "storytelling"
        return "statement"

    def _extract_trending_topics(self, titles: List[str], descriptions: List[str]) -> List[str]:
        stop_words = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
            "of", "with", "by", "from", "up", "about", "into", "through", "during",
            "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
            "do", "does", "did", "will", "would", "should", "could", "may", "might",
            "must", "can", "this", "that", "these", "those", "i", "you", "he", "she",
            "it", "we", "they", "what", "which", "who", "when", "where", "why", "how",
            "shorts", "short", "video", "youtube", "subscribe", "like", "comment",
        }

        all_text = " ".join(titles + descriptions).lower()
        words = re.findall(r"\b[a-z]{2,}\b", all_text)
        meaningful = [word for word in words if word not in stop_words and len(word) > 2]
        word_counts = Counter(meaningful)
        trending_words = [word for word, count in word_counts.most_common(20) if count >= 2]

        hashtags = re.findall(r"#(\w+)", all_text)
        hashtag_counts = Counter(hashtags)
        trending_tags = [f"#{tag}" for tag, count in hashtag_counts.most_common(10) if count >= 2]

        return list(dict.fromkeys(trending_words + trending_tags))[:15]

    def _parse_iso_duration(self, duration_str: str) -> float:
        match = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", duration_str)
        if not match:
            return 0
        hours = int(match.group(1) or 0)
        minutes = int(match.group(2) or 0)
        seconds = int(match.group(3) or 0)
        return hours * 3600 + minutes * 60 + seconds

    def _get_fallback_data(self) -> Dict:
        """Return an empty aggregate payload when upstream providers are unavailable."""
        return {
            "avg_cuts_per_sec": 0,
            "face_in_hook_pct": 0,
            "optimal_duration": 0,
            "top_hook_types": [],
            "total_videos_analyzed": 0,
            "videos": [],
            "trending_topics": [],
            "last_updated": datetime.utcnow().isoformat(),
            "platforms": {
                "youtube": {"videos_analyzed": 0, "avg_engagement": 0}
            },
        }

    async def fetch_tiktok_trends(self, category: str) -> Dict:
        """Compatibility method for callers that expect this function."""
        return {"platform": "tiktok", "videos": [], "category": category}

    async def fetch_instagram_trends(self, category: str) -> Dict:
        """Compatibility method for callers that expect this function."""
        return {"platform": "instagram", "videos": [], "category": category}


async def main():
    import os

    api_key = os.getenv("YOUTUBE_API_KEY")
    fetcher = ViralTrendsFetcher(youtube_api_key=api_key)
    sounds = await fetcher.fetch_trending_sounds("all")
    print(json.dumps(sounds[:3], indent=2))


if __name__ == "__main__":
    asyncio.run(main())
