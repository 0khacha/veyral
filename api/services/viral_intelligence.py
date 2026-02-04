"""viral_intelligence.py"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from api.models.database import ViralPattern
from datetime import datetime, timedelta
from typing import Dict, List
import statistics

class ViralIntelligence:
    """Compare user videos against viral patterns (using manual + user data)"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_benchmarks(self, category: str, days_back: int = 90) -> Dict:
        """
        Get viral benchmarks from manually curated + user-contributed data
        """
        try:
            # BRUTE FORCE: Fetch all patterns to debug/ensure visibility
            all_patterns = self.db.query(ViralPattern).all()
            print(f"📊 SYSTEM DEBUG: Total patterns loaded: {len(all_patterns)}")
            
            cutoff_date = datetime.utcnow() - timedelta(days=days_back)
            
            # Filter for category + constraints
            patterns = []
            for p in all_patterns:
                # Normalize string comparison
                p_cat = (p.category or "").lower().strip()
                req_cat = (category or "").lower().strip()
                
                if p_cat == req_cat:
                   if (p.created_at >= cutoff_date) or (p.manually_curated is True):
                       patterns.append(p)
            
            print(f"📊 SYSTEM DEBUG: Patterns for '{category}': {len(patterns)}")
            
            # Fallback
            if not patterns:
                print(f"⚠️ SYSTEM DEBUG: Fallback to general")
                for p in all_patterns:
                    p_cat = (p.category or "").lower().strip()
                    if p_cat == "general":
                         if (p.created_at >= cutoff_date) or (p.manually_curated is True):
                             patterns.append(p)
                print(f"📊 SYSTEM DEBUG: Fallback count: {len(patterns)}")

            if not patterns:
                return None
            
            # Calculate benchmarks
            avg_cuts = [p.avg_cuts_per_sec for p in patterns if p.avg_cuts_per_sec is not None]
            durations = [p.duration for p in patterns if p.duration is not None]
            engagement_rates = [p.engagement_rate for p in patterns if p.engagement_rate is not None]
            views = [p.views for p in patterns if p.views is not None]
            
            # Extract trending topics from notes
            trending_topics = self._extract_trending_topics_from_patterns(patterns)
            
            benchmarks = {
                'total_videos_analyzed': len(patterns),
                'data_source': 'Global Viral Analysis (TikTok/Reels/Shorts) - This Week',
                'avg_cuts_per_sec': float(statistics.mean(avg_cuts)) if avg_cuts else 0,
                'optimal_duration': float(statistics.median(durations)) if durations else 0,
                'face_in_hook_pct': sum(1 for p in patterns if p.has_face_in_hook) / max(len(patterns), 1) * 100,
                'text_overlay_pct': sum(1 for p in patterns if p.has_text_overlay) / max(len(patterns), 1) * 100,
                'top_hook_types': self._get_top_hook_types(patterns),
                'avg_engagement_rate': float(statistics.mean(engagement_rates)) if engagement_rates else 0,
                'avg_views': int(statistics.mean(views)) if views else 0,
                'manually_curated_count': sum(1 for p in patterns if p.manually_curated),
                'user_contributed_count': sum(1 for p in patterns if p.user_contributed),
                'trending_topics': trending_topics  # NEW: Real trending topics
            }
            
            return benchmarks
            
        except Exception as e:
            print(f"❌ SYSTEM ERROR in get_benchmarks: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _get_top_hook_types(self, patterns: List[ViralPattern]) -> List[Dict]:
        """Find most common hook types"""
        from collections import Counter
        
        hook_counts = Counter([p.hook_type for p in patterns if p.hook_type])
        return [
            {
                'type': hook,
                'count': count,
                'percentage': round(count/len(patterns)*100, 1)
            }
            for hook, count in hook_counts.most_common(5)
        ]
    
    def _extract_trending_topics_from_patterns(self, patterns: List[ViralPattern]) -> List[Dict]:
        """Extract trending topics from pattern notes and titles"""
        from collections import Counter
        import re
        
        all_topics = []
        
        # Extract topics from notes field (where we stored "Trending topics: ...")
        for p in patterns:
            if p.notes and 'Trending topics:' in p.notes:
                # Extract the topics part
                topics_part = p.notes.split('Trending topics:')[1]
                # Clean and split
                topics = [t.strip() for t in topics_part.split(',')]
                all_topics.extend(topics[:10])  # Take first 10 from each
        
        # Count frequency
        topic_counts = Counter(all_topics)
        
        # Return top 15 with counts
        return [
            {
                'topic': topic,
                'count': count,
                'percentage': round(count / max(len(patterns), 1) * 100, 1)
            }
            for topic, count in topic_counts.most_common(15)
            if count >= 2  # Only topics that appear at least twice
        ]
    
    def compare_to_viral(self, user_metrics: dict, category: str) -> Dict:
        """Compare user's video to viral benchmarks"""
        
        benchmarks = self.get_benchmarks(category)
        
        if not benchmarks:
            return {
                'error': f'No viral data available for {category} category yet',
                'suggestion': 'Try "general" category or contribute your viral videos!'
            }
        
        comparison = {
            'benchmarks': benchmarks,
            'gaps': [],
            'advantages': [],
            'overall_match_score': 0
        }
        
        scores = []
        
        # Compare pacing
        user_cps = user_metrics.get('cuts_per_second', 0)
        viral_cps = benchmarks['avg_cuts_per_sec']
        
        pacing_score = min(user_cps / viral_cps, viral_cps / user_cps) * 100 if user_cps > 0 and viral_cps > 0 else 0
        scores.append(pacing_score)
        
        if user_cps < viral_cps * 0.7:
            comparison['gaps'].append({
                'metric': 'Pacing',
                'issue': f"Your video has {user_cps:.1f} cuts/sec, viral videos average {viral_cps:.1f}",
                'recommendation': f"Increase editing pace by {((viral_cps/max(user_cps, 0.1) - 1) * 100):.0f}%",
                'priority': 'high' if user_cps < viral_cps * 0.5 else 'medium'
            })
        elif user_cps >= viral_cps * 0.9:
            comparison['advantages'].append({
                'metric': 'Pacing',
                'strength': f"Your pacing ({user_cps:.1f} CPS) matches viral content perfectly! \U0001f3af"
            })
        
        # Compare hook (face presence)
        has_face = user_metrics.get('has_face', False)
        if not has_face and benchmarks['face_in_hook_pct'] > 70:
            comparison['gaps'].append({
                'metric': 'Hook - Face Presence',
                'issue': f"{benchmarks['face_in_hook_pct']:.0f}% of viral videos show a face in the first 3 seconds",
                'recommendation': "Start with a close-up of yourself or another person for emotional connection",
                'priority': 'high'
            })
            scores.append(0)
        elif has_face:
            comparison['advantages'].append({
                'metric': 'Hook - Face Presence',
                'strength': "Great! You're using face presence like most viral videos \u2705"
            })
            scores.append(100)
        else:
            scores.append(50)
        
        # Compare text overlay
        has_text = user_metrics.get('has_text', False)
        if not has_text and benchmarks['text_overlay_pct'] > 60:
            comparison['gaps'].append({
                'metric': 'Text Overlay',
                'issue': f"{benchmarks['text_overlay_pct']:.0f}% of viral videos use text overlays",
                'recommendation': "Add captions or text hooks in the first 3 seconds",
                'priority': 'medium'
            })
            scores.append(0)
        elif has_text:
            comparison['advantages'].append({
                'metric': 'Text Overlay',
                'strength': "Using text overlays like viral content! \U0001f4dd"
            })
            scores.append(100)
        else:
            scores.append(50)
        
        # Compare duration
        user_duration = user_metrics.get('duration', 0)
        optimal_duration = benchmarks['optimal_duration']
        
        duration_diff = abs(user_duration - optimal_duration)
        duration_score = max(0, 100 - (duration_diff / optimal_duration * 100))
        scores.append(duration_score)
        
        if duration_diff > 5:
            comparison['gaps'].append({
                'metric': 'Duration',
                'issue': f"Your video is {user_duration:.0f}s, viral videos in this niche average {optimal_duration:.0f}s",
                'recommendation': f"{'Trim' if user_duration > optimal_duration else 'Extend'} to around {optimal_duration:.0f} seconds",
                'priority': 'low' if duration_diff < 10 else 'medium'
            })
        
        # Calculate overall match score
        comparison['overall_match_score'] = int(statistics.mean(scores)) if scores else 0
        
        return comparison
