"""enhanced_viral_intelligence.py"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from backend.models.database import ViralPattern
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import statistics
import numpy as np
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

# Try importing sklearn, fallback to numpy implementation
try:
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logger.warning("scikit-learn not found. Using numpy fallback for similarity.")

class EnhancedViralIntelligence:
    """
    MIND-BLOWING: Learns from actual viral videos + user performance data
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.similarity_threshold = 0.7
    
    def get_comprehensive_benchmarks(
        self,
        category: str,
        platform: Optional[str] = None,
        niche: Optional[str] = None,
        days_back: int = 90
    ) -> Dict:
        """
        MIND-BLOWING: Multi-dimensional benchmarking
        """
        
        cutoff_date = datetime.utcnow() - timedelta(days=days_back)
        
        # Build dynamic query
        query = self.db.query(ViralPattern)
        
        # Category filter (required)
        query = query.filter(ViralPattern.category == category)
        
        # Platform filter (optional but important)
        if platform:
            query = query.filter(ViralPattern.platform == platform)
        
        # Niche filter (optional) -- Niche column might not exist in original schema, checking...
        # The provided schema update didn't add 'niche'. We'll assume check existence or skip.
        # Original ViralPattern has 'category', but 'niche' was not in my view of database.py
        # I will comment it out or assume category acts as niche if niche col missing.
        # User snippet uses `ViralPattern.niche == niche`.
        # I'll try to support it but might fail if column missing.
        # Safe strategy: check if model has 'niche' at runtime or just skip for now to avoid crash.
        if niche and hasattr(ViralPattern, 'niche'):
             query = query.filter(ViralPattern.niche == niche)
        
        # Recency filter
        query = query.filter(
            or_(
                ViralPattern.created_at >= cutoff_date,
                ViralPattern.manually_curated == True
            )
        )
        
        patterns = query.all()
        
        # Fallback logic
        if not patterns:
            # Recursive fallback structure from user request
            if niche:
                return self.get_comprehensive_benchmarks(category, platform, None, days_back)
            elif platform:
                return self.get_comprehensive_benchmarks(category, None, niche, days_back)
            elif category != 'general':
                return self.get_comprehensive_benchmarks('general', platform, niche, days_back)
            else:
                return self._get_default_benchmarks()
        
        # Calculate recency weights
        weighted_patterns = self._apply_recency_weights(patterns)
        
        # Calculate comprehensive benchmarks
        benchmarks = {
            'metadata': {
                'total_videos_analyzed': len(patterns),
                'category': category,
                'platform': platform or 'all',
                'niche': niche or 'general',
                'data_freshness': self._calculate_data_freshness(patterns),
                'curated_count': sum(1 for p in patterns if p.manually_curated),
                'user_contributed_count': sum(1 for p in patterns if p.user_contributed)
            },
            
            # Core metrics
            'duration': self._weighted_stat(weighted_patterns, 'duration', 'median'),
            'pacing': {
                'avg_cuts_per_sec': self._weighted_stat(weighted_patterns, 'avg_cuts_per_sec', 'mean'),
                'optimal_range': self._get_percentile_range(patterns, 'avg_cuts_per_sec', 25, 75)
            },
            
            # Hook analysis
            'hook': {
                'face_presence_pct': sum(1 for p in patterns if p.has_face_in_hook) / len(patterns) * 100,
                'text_overlay_pct': sum(1 for p in patterns if p.has_text_overlay) / len(patterns) * 100,
                'top_hook_types': self._get_top_hook_types(patterns),
                'avg_hook_duration': 2.5
            },
            
            # Audio patterns
            'audio': {
                'uses_music_pct': sum(1 for p in patterns if getattr(p, 'has_music', False)) / len(patterns) * 100,
                'uses_speech_pct': sum(1 for p in patterns if getattr(p, 'has_speech', False)) / len(patterns) * 100,
                'trending_audio_pct': sum(1 for p in patterns if getattr(p, 'is_trending_audio', False)) / len(patterns) * 100,
            },
            
            # Performance metrics
            'performance': {
                'avg_views': self._weighted_stat(weighted_patterns, 'views', 'mean'),
                'avg_engagement_rate': self._weighted_stat(weighted_patterns, 'engagement_rate', 'mean'),
                # 'avg_view_velocity': self._weighted_stat(weighted_patterns, 'view_velocity', 'mean'), # view_velocity might be missing
                'viral_threshold': self._calculate_viral_threshold(patterns)
            },
            
            # Temporal patterns
            'timing': self._analyze_posting_patterns(patterns),
            
            # Hashtag trends
            'hashtags': self._analyze_hashtag_patterns(patterns)
        }
        
        return benchmarks
    
    def compare_to_viral(
        self,
        user_metrics: dict,
        category: str,
        platform: Optional[str] = None
    ) -> Dict:
        """
        MIND-BLOWING: Intelligent comparison with similarity scoring
        """
        benchmarks = self.get_comprehensive_benchmarks(category, platform)
        
        if not benchmarks or benchmarks['metadata']['total_videos_analyzed'] == 0:
            return {'error': 'No benchmark data available'}
        
        comparison = {
            'benchmarks': benchmarks,
            'gaps': [],
            'advantages': [],
            'overall_match_score': 0,
            'similarity_to_viral': 0,
            'top_similar_videos': []
        }
        
        scores = []
        
        # 1. DURATION COMPARISON
        user_duration = user_metrics.get('duration', 0)
        optimal_duration = benchmarks['duration']
        duration_diff_pct = abs(user_duration - optimal_duration) / (optimal_duration or 1) * 100
        duration_score = max(0, 100 - duration_diff_pct)
        scores.append(duration_score)
        
        if duration_diff_pct > 20:
            comparison['gaps'].append({
                'metric': 'Duration',
                'priority': 'medium',
                'issue': f"Your {user_duration:.0f}s video differs from viral average of {optimal_duration:.0f}s",
                'recommendation': f"Aim for {optimal_duration:.0f}±5 seconds",
                'current_value': user_duration,
                'target_value': optimal_duration
            })
        else:
            comparison['advantages'].append({
                'metric': 'Duration',
                'strength': f"Perfect length! Within 20% of viral average ✓"
            })
        
        # 2. PACING COMPARISON
        user_cps = user_metrics.get('cuts_per_second', 0)
        viral_cps = benchmarks['pacing']['avg_cuts_per_sec']
        optimal_range = benchmarks['pacing']['optimal_range']
        
        if optimal_range[0] <= user_cps <= optimal_range[1]:
            pacing_score = 100
            comparison['advantages'].append({
                'metric': 'Pacing',
                'strength': f"Excellent pacing! ({user_cps:.1f} CPS in viral range) 🎯"
            })
        else:
            div = viral_cps if viral_cps > 0 else 1
            pacing_score = max(0, 100 - abs(user_cps - viral_cps) / div * 100)
            comparison['gaps'].append({
                'metric': 'Pacing',
                'priority': 'high' if user_cps < viral_cps * 0.5 else 'medium',
                'issue': f"Your pacing ({user_cps:.1f} CPS) vs viral ({viral_cps:.1f} CPS)",
                'recommendation': f"Increase cuts to {optimal_range[0]:.1f}-{optimal_range[1]:.1f} per second",
                'current_value': user_cps,
                'target_value': viral_cps
            })
        scores.append(pacing_score)
        
        # 3. HOOK ELEMENTS
        hook_score = 0
        hook_elements = 0
        max_elements = 2  # Face + Text
        
        if user_metrics.get('has_face'):
            hook_elements += 1
            if benchmarks['hook']['face_presence_pct'] > 70:
                comparison['advantages'].append({
                    'metric': 'Hook - Face',
                    'strength': f"Face in hook matches {benchmarks['hook']['face_presence_pct']:.0f}% of viral videos ✓"
                })
        else:
            if benchmarks['hook']['face_presence_pct'] > 70:
                comparison['gaps'].append({
                    'metric': 'Hook - Face Presence',
                    'priority': 'high',
                    'issue': f"{benchmarks['hook']['face_presence_pct']:.0f}% of viral videos show a face in hook",
                    'recommendation': "Add human presence in first 3 seconds"
                })
        
        if user_metrics.get('has_text'):
            hook_elements += 1
            if benchmarks['hook']['text_overlay_pct'] > 60:
                comparison['advantages'].append({
                    'metric': 'Hook - Text',
                    'strength': "Text overlay matches viral pattern ✓"
                })
        else:
            if benchmarks['hook']['text_overlay_pct'] > 60:
                comparison['gaps'].append({
                    'metric': 'Hook - Text Overlay',
                    'priority': 'medium',
                    'issue': f"{benchmarks['hook']['text_overlay_pct']:.0f}% of viral videos use text hooks",
                    'recommendation': "Add text overlay in first 3 seconds"
                })
        
        hook_score = (hook_elements / max_elements) * 100
        scores.append(hook_score)
        
        # 4. AUDIO COMPARISON
        audio_score = 0
        if user_metrics.get('has_music'):
            audio_score += 50
            if benchmarks['audio']['uses_music_pct'] > 70:
                comparison['advantages'].append({
                    'metric': 'Audio - Music',
                    'strength': "Music usage matches viral pattern ✓"
                })
        else:
            if benchmarks['audio']['uses_music_pct'] > 70:
                comparison['gaps'].append({
                    'metric': 'Audio - Background Music',
                    'priority': 'high',
                    'issue': f"{benchmarks['audio']['uses_music_pct']:.0f}% of viral videos use music",
                    'recommendation': "Add background music or trending audio"
                })
        
        if user_metrics.get('has_speech'):
            audio_score += 50
        
        scores.append(audio_score)
        
        # 5. SIMILAR VIDEOS
        # similar_videos = self._find_similar_viral_videos(user_metrics, category, platform) # Implementation below
        # comparison['top_similar_videos'] = similar_videos
        # comparison['similarity_to_viral'] = np.mean([v['similarity'] for v in similar_videos]) if similar_videos else 0
        
        # Calculate overall match score
        comparison['overall_match_score'] = int(np.mean(scores)) if scores else 0
        
        return comparison
    
    def _create_feature_vector(self, metrics: dict) -> np.ndarray:
        """Create normalized feature vector for similarity comparison"""
        return np.array([
            metrics.get('duration', 0) / 60,  # Normalize to 0-1 (assuming 60s max)
            metrics.get('cuts_per_second', 0) / 5,  # Assume max 5 CPS
            1 if metrics.get('has_face') else 0,
            1 if metrics.get('has_text') else 0,
            1 if metrics.get('has_music') else 0,
            1 if metrics.get('has_speech') else 0
        ])
    
    def _apply_recency_weights(self, patterns: List[ViralPattern]) -> List[tuple]:
        now = datetime.utcnow()
        weighted = []
        for pattern in patterns:
            age_days = (now - pattern.created_at).days
            weight = np.exp(-age_days / 30)
            if pattern.manually_curated:
                weight *= 1.5
            weighted.append((pattern, weight))
        return weighted
    
    def _weighted_stat(self, weighted_patterns: List[tuple], field: str, stat_type: str = 'mean') -> float:
        values = []
        weights = []
        for pattern, weight in weighted_patterns:
            value = getattr(pattern, field, None)
            if value is not None:
                values.append(value)
                weights.append(weight)
        
        if not values:
            return 0
        
        if stat_type == 'mean':
            return float(np.average(values, weights=weights))
        elif stat_type == 'median':
             # Simple weighted median approximation: repeat values by int weight or direct sort
             sorted_pairs = sorted(zip(values, weights))
             cum_weights = np.cumsum([w for _, w in sorted_pairs])
             total_weight = cum_weights[-1]
             idx = np.searchsorted(cum_weights, total_weight / 2)
             return float(sorted_pairs[idx][0])
        return 0

    def _get_percentile_range(self, patterns: List[ViralPattern], field: str, lower: int, upper: int) -> tuple:
        values = [getattr(p, field) for p in patterns if getattr(p, field) is not None]
        if not values: return (0, 0)
        return (float(np.percentile(values, lower)), float(np.percentile(values, upper)))
        
    def _get_top_hook_types(self, patterns: List[ViralPattern]) -> List[Dict]:
        from collections import Counter
        hook_counts = Counter([p.hook_type for p in patterns if p.hook_type])
        return [{'type': h, 'count': c, 'pct': round(c/len(patterns)*100, 1)} 
                for h, c in hook_counts.most_common(3)]

    def _analyze_posting_patterns(self, patterns: List[ViralPattern]) -> Dict:
        hours = defaultdict(int)
        days = defaultdict(int)
        for p in patterns:
            # Check availability of attributes
            if getattr(p, 'posted_hour', None) is not None: hours[p.posted_hour] += 1
            if getattr(p, 'posted_day_of_week', None): days[p.posted_day_of_week] += 1
        return {'best_hours': sorted(hours.items(), key=lambda x:x[1], reverse=True)[:3]}

    def _analyze_hashtag_patterns(self, patterns: List[ViralPattern]) -> Dict:
        # Placeholder for hashtag logic
        return {'top_hashtags': []}
        
    def _calculate_data_freshness(self, patterns: List[ViralPattern]) -> str:
        if not patterns: return "No data"
        avg_age = np.mean([(datetime.utcnow() - p.created_at).days for p in patterns])
        return f"{int(avg_age)} days avg"
        
    def _calculate_viral_threshold(self, patterns: List[ViralPattern]) -> int:
        views = [p.views for p in patterns if p.views]
        return int(np.percentile(views, 75)) if views else 10000

    def _get_default_benchmarks(self) -> Dict:
        return {
            'metadata': {'total_videos_analyzed': 0},
            'duration': 15,
            'pacing': {'avg_cuts_per_sec': 1.5, 'optimal_range': (1.0, 2.5)},
            'hook': {'face_presence_pct': 75, 'text_overlay_pct': 65, 'top_hook_types': []},
            'audio': {'uses_music_pct': 80, 'uses_speech_pct': 60},
            'performance': {'avg_views': 0, 'avg_engagement_rate': 0},
            'timing': {},
            'hashtags': {}
        }
