"""
Trend Intelligence Engine

The heart of Phase 4. Discovers, clusters, and analyzes global trends
to provide market arbitrage and niche blueprints.
"""

import logging
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import google.generativeai as genai
from sqlalchemy.orm import Session
from sqlalchemy import desc

from backend.config import settings
from backend.models.database import get_db
from backend.models.trends import GlobalTrend, ViralHook, NicheMasterclass
from backend.services.viral_trends_fetcher import ViralTrendsFetcher

logger = logging.getLogger(__name__)

# Configure Gemini safely
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)


class TrendIntelligenceEngine:
    """
    Market Intelligence Engine
    
    Powers the Trend Discovery features.
    """
    
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        self.model_name = model_name
        self.model = None
        if settings.GEMINI_API_KEY:
            try:
                self.model = genai.GenerativeModel(model_name)
            except Exception as e:
                logger.warning(f"Failed to init Gemini model {model_name}: {e}")
        self.fetcher = ViralTrendsFetcher(youtube_api_key=settings.YOUTUBE_API_KEY)

    async def run_discovery_cycle(self, db: Session, category: str = "general"):
        """
        Run a full trend discovery cycle:
        1. Fetch raw data from fetcher
        2. Use AI to extract hooks and clusters
        3. Save to database
        """
        logger.info(f"🔍 Starting Trend Discovery Cycle for category: {category}")
        
        # 1. Fetch raw trends
        raw_data = await self.fetcher.fetch_all_trends(category=category)
        
        # 2. Extract hooks and topics via AI
        intelligence = await self._analyze_trends_with_ai(raw_data)
        
        # 3. Update Database
        self._save_trends_to_db(db, intelligence, category)
        
        return intelligence

    async def get_market_arbitrage(self, db: Session) -> List[Dict]:
        """
        Identify 'Market Arbitrage' opportunities.
        Trends exploding on one platform but missing on others.
        """
        trends = db.query(GlobalTrend).order_by(desc(GlobalTrend.velocity)).limit(50).all()
        
        arbitrage_ops = []
        for trend in trends:
            if trend.is_exploding_elsewhere and trend.platform_gaps:
                arbitrage_ops.append({
                    "trend": trend.name,
                    "exploding_on": trend.platform,
                    "gap_platforms": trend.platform_gaps,
                    "velocity": trend.velocity,
                    "niche": trend.primary_niche
                })
        
        return arbitrage_ops

    async def get_hook_masterclass(self, db: Session, niche: str = "all") -> List[Dict]:
        """
        Get the most effective hook structures for a niche.
        """
        query = db.query(ViralHook)
        if niche != "all":
            query = query.filter(ViralHook.niche == niche)
            
        hooks = query.order_by(desc(ViralHook.avg_viral_score)).limit(10).all()
        
        return [
            {
                "id": h.id,
                "structure": h.structure,
                "example": h.example_text,
                "type": h.hook_type,
                "score": h.avg_viral_score,
                "why": h.why_it_works
            } for h in hooks
        ]

    async def _analyze_trends_with_ai(self, raw_data: Dict) -> Dict:
        """Use Gemini to find patterns in raw video data."""
        
        # Prepare context
        video_titles = [v.get('title') for v in raw_data.get('videos', []) if v.get('title')]
        topics = raw_data.get('trending_topics', [])
        
        prompt = f"""
        ANALYZE THE FOLLOWING TREND DATA and extract strategic market intelligence.
        
        DATA:
        - Trending Topics: {json.dumps(topics)}
        - Top Video Titles: {json.dumps(video_titles[:15])}
        
        RETURN JSON ONLY with this structure:
        {{
            "clusters": [
                {{
                    "name": "Trend Cluster Name",
                    "niche": "Tech/Fitness/etc",
                    "velocity": 0-100,
                    "lifecycle": "emerging/exploding/mature",
                    "arbitrage_gap": ["YouTube", "Instagram"]
                }}
            ],
            "extracted_hooks": [
                {{
                    "structure": "The [Negative Constraint] that [Benefit]",
                    "example": "The 1 routine that doubled my views",
                    "niche": "Creator Economy",
                    "type": "negative_constraint",
                    "rationale": "Why it works..."
                }}
            ]
        }}
        """
        
        try:
            response = await self.model.generate_content_async(prompt)
            json_str = response.text.replace('```json', '').replace('```', '').strip()
            return json.loads(json_str)
        except Exception as e:
            logger.error(f"AI Trend Analysis failed: {e}")
            return {"clusters": [], "extracted_hooks": []}

    def _save_trends_to_db(self, db: Session, intel: Dict, category: str):
        """Persist discovery to DB."""
        # Save Clusters as GlobalTrends
        for cluster in intel.get('clusters', []):
            trend = GlobalTrend(
                name=cluster['name'],
                platform="Multi-Platform",
                trend_type="topic",
                velocity=cluster['velocity'],
                lifecycle_stage=cluster['lifecycle'],
                primary_niche=cluster['niche'],
                is_exploding_elsewhere=bool(cluster.get('arbitrage_gap')),
                platform_gaps=cluster.get('arbitrage_gap'),
                last_updated=datetime.utcnow()
            )
            db.add(trend)
            
        # Save Hooks
        for hook in intel.get('extracted_hooks', []):
            v_hook = ViralHook(
                structure=hook['structure'],
                example_text=hook['example'],
                hook_type=hook['type'],
                avg_viral_score=85.0, # Initial score
                why_it_works=hook['rationale'],
                niche=hook['niche']
            )
            db.add(v_hook)
            
        db.commit()


# Singleton
trend_intelligence = TrendIntelligenceEngine()
