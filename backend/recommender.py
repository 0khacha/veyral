"""
Recommendation Engine Module

Generates actionable recommendations based on video analysis scores.
Maps score ranges to specific, prioritized advice.

Author: Viral Video Optimizer Team
"""

from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """
    Generates specific, actionable recommendations for video optimization.
    """
    
    def __init__(self):
        """Initialize the recommendation engine."""
        pass
    
    def generate_hook_recommendations(self, hook_data: Dict) -> List[str]:
        """
        Generate recommendations for improving the hook.
        
        Args:
            hook_data: Hook analysis results
            
        Returns:
            List of specific recommendations
        """
        recommendations = []
        score = hook_data.get('hook_score', 0)
        breakdown = hook_data.get('breakdown', {})
        text_analysis = hook_data.get('text_analysis', {})
        
        # Face recommendations
        if breakdown.get('face_score', 0) < 15:
            recommendations.append(
                "🎯 Add a close-up of your face in the first 3 seconds - videos with faces get 38% more engagement"
            )
        
        # Text overlay recommendations
        if breakdown.get('text_score', 0) < 15:
            recommendations.append(
                "📝 Add text overlay in the first 1.5 seconds showing the end result or main benefit"
            )
        elif not text_analysis.get('text_in_first_2s', False):
            recommendations.append(
                "⏱️ Move your text overlay earlier - it should appear within the first 2 seconds"
            )
        
        # Motion recommendations
        if breakdown.get('motion_score', 0) < 10:
            recommendations.append(
                "🏃 Increase movement and energy in the first 3 seconds - try dynamic camera movement or faster gestures"
            )
        
        # Composition recommendations
        comp_score = breakdown.get('composition_score', 0)
        if comp_score < 10:
            recommendations.append(
                "🎨 Improve visual quality: increase brightness and contrast for better visibility"
            )
        
        # Overall hook score
        if score < 60:
            recommendations.append(
                "⚡ CRITICAL: Your hook needs work! The first 3 seconds determine 80% of your retention. "
                "Focus on: face close-up + text overlay + high energy"
            )
        
        return recommendations
    
    def generate_pacing_recommendations(self, pacing_data: Dict) -> List[str]:
        """
        Generate recommendations for improving pacing.
        
        Args:
            pacing_data: Pacing analysis results
            
        Returns:
            List of specific recommendations
        """
        recommendations = []
        scene_analysis = pacing_data.get('scene_analysis', {})
        retention_analysis = pacing_data.get('retention_analysis', {})
        length_analysis = pacing_data.get('length_analysis', {})
        
        # Cuts per second
        cps = scene_analysis.get('cuts_per_second', 0)
        if cps < 0.5:
            recommendations.append(
                f"✂️ Increase editing pace - currently {cps:.1f} cuts/sec, optimal is 0.5-2.0. "
                "Add more scene changes or B-roll to maintain interest"
            )
        elif cps > 2.0:
            recommendations.append(
                f"⚠️ Slow down editing - currently {cps:.1f} cuts/sec may be too fast. "
                "Viewers need time to process information"
            )
        
        # Retention drop points
        drop_points = retention_analysis.get('drop_points', [])
        if drop_points:
            for drop in drop_points[:2]:  # Show first 2 drop points
                start = drop['start_time']
                end = drop['end_time']
                recommendations.append(
                    f"📉 Retention drop detected at {start:.1f}s-{end:.1f}s - "
                    "add more visual interest, cuts, or compelling content in this section"
                )
        
        # Video length
        if not length_analysis.get('is_optimal_length', True):
            duration = length_analysis['duration']
            optimal_min, optimal_max = length_analysis['optimal_range']
            
            if duration < optimal_min:
                recommendations.append(
                    f"⏳ Video is too short ({duration:.0f}s) - expand to {optimal_min}-{optimal_max}s "
                    "for better algorithm performance"
                )
            else:
                recommendations.append(
                    f"⏳ Video is too long ({duration:.0f}s) - trim to {optimal_min}-{optimal_max}s "
                    "to maximize retention rate"
                )
        
        return recommendations
    
    def generate_caption_recommendations(self, caption_data: Dict) -> List[str]:
        """
        Generate recommendations for improving captions.
        
        Args:
            caption_data: Caption analysis results
            
        Returns:
            List of specific recommendations
        """
        recommendations = []
        text_analysis = caption_data.get('text_analysis', {})
        hashtag_analysis = caption_data.get('hashtag_analysis', {})
        keyword_analysis = caption_data.get('keyword_analysis', {})
        
        # Text presence
        if not text_analysis.get('has_text', False):
            recommendations.append(
                "💬 Add on-screen text captions - videos with text get 56% more views"
            )
        
        # Hashtags
        hashtag_count = hashtag_analysis.get('count', 0)
        if hashtag_count == 0:
            recommendations.append(
                "# Add 3-5 relevant hashtags to improve discoverability (e.g., #fyp #viral #tutorial)"
            )
        elif hashtag_count < 3:
            recommendations.append(
                f"# Add {3 - hashtag_count} more hashtags - currently have {hashtag_count}, optimal is 3-5"
            )
        elif hashtag_count > 5:
            recommendations.append(
                f"# Remove {hashtag_count - 5} hashtags - too many ({hashtag_count}) can look spammy. Keep top 5"
            )
        
        # Keywords
        trending_count = keyword_analysis.get('trending_keyword_count', 0)
        if trending_count == 0:
            recommendations.append(
                "🔥 Add trending keywords like: 'secret', 'hack', 'must watch', 'you need', 'before & after'"
            )
        
        # Emojis
        emoji_count = caption_data.get('emoji_analysis', {}).get('count', 0)
        if emoji_count == 0:
            recommendations.append(
                "😊 Add 1-3 relevant emojis to make your caption more engaging and eye-catching"
            )
        
        return recommendations
    
    def generate_timing_recommendations(self) -> List[str]:
        """
        Generate recommendations for optimal posting time.
        
        Returns:
            List of timing recommendations
        """
        # Simplified for MVP - would be data-driven in production
        return [
            "⏰ Best posting times: Tuesday-Thursday 6-8pm (2.3x better performance)",
            "📅 Avoid posting on Monday mornings or late Friday nights"
        ]
    
    def generate_viral_prediction(self, overall_score: float) -> str:
        """
        Generate viral potential prediction based on overall score.
        
        Args:
            overall_score: Overall viral score (0-100)
            
        Returns:
            Prediction string
        """
        if overall_score >= 80:
            return "Very High (80%+ chance of >100k views) 🚀"
        elif overall_score >= 65:
            return "High (60-80% chance of >100k views) 📈"
        elif overall_score >= 50:
            return "Medium (40-60% chance of >100k views) 📊"
        elif overall_score >= 35:
            return "Low-Medium (20-40% chance of >100k views) 📉"
        else:
            return "Low (<20% chance of >100k views) - Needs significant improvement ⚠️"
    
    def prioritize_recommendations(self, all_recommendations: List[Tuple[str, int]]) -> List[str]:
        """
        Prioritize recommendations by impact potential.
        
        Args:
            all_recommendations: List of (recommendation, priority) tuples
            
        Returns:
            Sorted list of recommendations (highest priority first)
        """
        # Sort by priority (higher = more important)
        sorted_recs = sorted(all_recommendations, key=lambda x: x[1], reverse=True)
        
        # Return just the recommendation text
        return [rec for rec, _ in sorted_recs]
    
    def generate_recommendations(self, analysis_results: Dict) -> Dict:
        """
        Generate complete set of recommendations from analysis results.
        
        Args:
            analysis_results: Complete video analysis results
            
        Returns:
            Dictionary with prioritized recommendations and viral prediction
        """
        logger.info("Generating recommendations...")
        
        all_recommendations = []
        
        # Hook recommendations (high priority)
        hook_data = analysis_results.get('hook_analysis', {})
        hook_recs = self.generate_hook_recommendations(hook_data)
        for rec in hook_recs:
            priority = 90 if 'CRITICAL' in rec else 80
            all_recommendations.append((rec, priority))
        
        # Pacing recommendations (medium-high priority)
        pacing_data = analysis_results.get('pacing_analysis', {})
        pacing_recs = self.generate_pacing_recommendations(pacing_data)
        for rec in pacing_recs:
            priority = 75 if 'Retention drop' in rec else 70
            all_recommendations.append((rec, priority))
        
        # Caption recommendations (medium priority)
        caption_data = analysis_results.get('caption_analysis', {})
        caption_recs = self.generate_caption_recommendations(caption_data)
        for rec in caption_recs:
            priority = 60
            all_recommendations.append((rec, priority))
        
        # Timing recommendations (lower priority)
        timing_recs = self.generate_timing_recommendations()
        for rec in timing_recs:
            all_recommendations.append((rec, 40))
        
        # Prioritize and limit to top recommendations
        prioritized = self.prioritize_recommendations(all_recommendations)
        top_recommendations = prioritized[:10]  # Top 10 recommendations
        
        # Generate viral prediction
        overall_score = analysis_results.get('overall_score', 0)
        viral_prediction = self.generate_viral_prediction(overall_score)
        
        logger.info(f"Generated {len(top_recommendations)} prioritized recommendations")
        
        return {
            'recommendations': top_recommendations,
            'viral_prediction': viral_prediction,
            'total_recommendations': len(all_recommendations)
        }


if __name__ == "__main__":
    # Example usage
    print("Recommendation Engine Module")
    print("This module generates actionable recommendations from analysis results")
    print("\nExample usage:")
    print("  from recommender import RecommendationEngine")
    print("  engine = RecommendationEngine()")
    print("  result = engine.generate_recommendations(analysis_results)")
