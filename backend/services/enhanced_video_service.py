"""enhanced_video_service.py"""
from typing import Dict, Optional, List, Any
import asyncio
from concurrent.futures import ThreadPoolExecutor
import logging
import json
import numpy as np
from sqlalchemy.orm import Session
from datetime import datetime

# Import enhanced services
from backend.services.enhanced_gemini_service import EnhancedGeminiAnalyzer
from backend.services.metadata_extractor import MetadataExtractor
from backend.services.audio_analyzer import AudioAnalyzer
from backend.services.emotion_analyzer import EmotionAnalyzer
from backend.services.enhanced_viral_intelligence import EnhancedViralIntelligence

# Import backend analyzers
from backend.core.video_processor import VideoProcessor
from backend.core.hook_analyzer import HookAnalyzer
from backend.core.pacing_analyzer import PacingAnalyzer
from backend.core.caption_analyzer import CaptionAnalyzer

from backend.models.database import Video, Analysis, User

logger = logging.getLogger(__name__)


def make_json_serializable(obj: Any) -> Any:
    """
    Convert numpy types and other non-JSON-serializable types to JSON-compatible types.
    """
    if isinstance(obj, (np.integer, np.int64, np.int32)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32)):
        return float(obj)
    elif isinstance(obj, (np.ndarray,)):
        return obj.tolist()
    elif isinstance(obj, (np.bool_,)):
        return bool(obj)
    elif isinstance(obj, dict):
        return {key: make_json_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [make_json_serializable(item) for item in obj]
    elif isinstance(obj, bool):
        return bool(obj)  # Ensure Python bool, not numpy.bool_
    elif obj is None or isinstance(obj, (str, int, float)):
        return obj
    else:
        # For other types, try to convert to string
        try:
            return str(obj)
        except:
            return None


class EnhancedVideoAnalyzer:
    """
    MIND-BLOWING: Parallel, multi-stage analysis pipeline
    """
    
    def __init__(self):
        self.gemini = EnhancedGeminiAnalyzer()
        self.metadata_extractor = MetadataExtractor()
        self.audio_analyzer = AudioAnalyzer()
        self.emotion_analyzer = EmotionAnalyzer()
        
        # Thread pool for parallel processing
        self.executor = ThreadPoolExecutor(max_workers=4)
    
    async def analyze_video_complete(
        self,
        db: Session,
        video: Video,
        user: User,
        enable_ai: bool = True
    ) -> Analysis:
        """
        MIND-BLOWING: Complete multi-modal analysis with parallel processing
        """
        
        logger.info(f" Starting complete analysis for {video.filename}...")
        
        try:
            # Update status
            video.status = "processing"
            db.commit()
            
            # STAGE 1 & 2: Parallel execution
            # We launch metadata extraction and technical analysis concurrently
            
            logger.info("📊 and  Stages 1 & 2: Running parallel analysis...")
            
            # Create tasks
            metadata_task = asyncio.create_task(
                self._extract_metadata_async(video.file_path)
            )
            
            technical_tasks_future = self._run_technical_analysis_parallel(video)
            
            # Wait for both
            full_metadata = await metadata_task
            technical_results = await technical_tasks_future
            
            # Update video with metadata
            self._update_video_metadata(video, full_metadata, db)
            
            # STAGE 3: Viral benchmarking
            logger.info("🔥 Stage 3: Viral benchmarking...")
            viral_intel = EnhancedViralIntelligence(db)
            benchmarks = viral_intel.get_comprehensive_benchmarks(
                category=video.video_category or 'general', # Ensure video has category or default
                platform=video.target_platform,
                niche=video.video_niche if hasattr(video, 'video_niche') else None
            )
            
            comparison = viral_intel.compare_to_viral(
                user_metrics=technical_results['combined_metrics'],
                category=video.video_category or 'general',
                platform=video.target_platform
            )
            
            # STAGE 4: Calculate scores
            logger.info(" Stage 4: Calculating scores...")
            scores = self._calculate_enhanced_scores(
                technical_results,
                comparison
            )
            
            # STAGE 5: AI Analysis (optional)
            ai_insights = {}
            if enable_ai and user.ai_credits > 0:
                logger.info("🤖 Stage 5: AI deep analysis...")
                
                # Get creator history
                creator_history = self._get_creator_history(db, user.id, limit=5)
                
                ai_insights = await self.gemini.analyze_video_with_full_context(
                    video=video,
                    analysis=Analysis(overall_score=scores['overall_score'], 
                                      hook_score=scores['hook_score'],
                                      pacing_score=scores['pacing_score'],
                                      caption_score=scores['caption_score']), # Preliminary object for context
                    metadata=full_metadata,
                    audio_analysis=technical_results.get('audio'),
                    emotion_analysis=technical_results.get('emotion'),
                    viral_benchmarks=benchmarks,
                    creator_history=creator_history
                )
                
                # Deduct credit
                user.ai_credits -= 1
                user.ai_credits_used_total = (user.ai_credits_used_total or 0) + 1
                db.commit()
            
            # STAGE 6: Generate recommendations
            logger.info("💡 Stage 6: Generating recommendations...")
            recommendations = self._generate_enhanced_recommendations(
                scores=scores,
                comparison=comparison,
                ai_insights=ai_insights,
                video=video
            )
            
            # Create comprehensive analysis record
            # Handle potential missing columns if DB wasn't fully migrated (graceful fallback inside dicts) / 
            # But here we write to DB object. We added columns to model in previous step.
            
            analysis = Analysis(
                video_id=video.id,
                overall_score=float(scores['overall_score']),
                hook_score=float(scores['hook_score']),
                pacing_score=float(scores['pacing_score']),
                caption_score=float(scores['caption_score']),
                
                # NEW: Additional scores
                audio_score=float(scores.get('audio_score', 0)),
                emotion_score=float(technical_results.get('emotion', {}).get('emotion_variety_score', 0)),
                trend_alignment_score=float(comparison.get('overall_match_score', 0)),
                
                # Predictions
                viral_prediction=self._calculate_viral_prediction(scores, comparison),
                predicted_view_range=self._predict_view_range(scores, comparison, benchmarks),
                confidence_score=int(ai_insights.get('meta', {}).get('confidence_score', 50)),
                
                # Recommendations
                recommendations=recommendations,
                re_edit_suggestions=ai_insights.get('retention_engineering', {}).get('re_edit_suggestions', []),
                
                # Metadata - ensure all data is JSON serializable
                analysis_metadata=make_json_serializable({
                    'technical_analysis': technical_results,
                    'viral_comparison': comparison,
                    'benchmarks': benchmarks,
                    'ai_insights': ai_insights,
                    'video_metadata': full_metadata
                }),
                
                ai_insights_ready=bool(ai_insights),
                ai_insights_requested=bool(enable_ai)
            )
            
            # Check if analysis exists, if so update, else add (though usually 1:1)
            existing = db.query(Analysis).filter(Analysis.video_id == video.id).first()
            if existing:
                db.delete(existing)
                db.commit()
                
            db.add(analysis)
            
            video.status = "completed"
            db.commit()
            db.refresh(analysis)
            
            logger.info(f"Analysis complete! Score: {scores['overall_score']:.0f}/100")
            
            return analysis
            
        except Exception as e:
            db.rollback()
            video.status = "failed"
            video.error_message = str(e)[:500]
            db.commit()
            logger.error(f"Analysis failed: {e}", exc_info=True)
            raise
    
    async def _extract_metadata_async(self, video_path: str) -> dict:
        """Extract metadata asynchronously"""
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(
            self.executor,
            self.metadata_extractor.extract_all_metadata,
            video_path
        )
    
    async def _run_technical_analysis_parallel(self, video: Video) -> dict:
        """
        MIND-BLOWING: Run all technical analyses in parallel
        """
        # Create tasks
        # Note: _analyze_hook_async and others now implement full extraction logic
        tasks = {
            'hook': asyncio.create_task(self._analyze_hook_async(video.file_path)),
            'pacing': asyncio.create_task(self._analyze_pacing_async(video.file_path)),
            'caption': asyncio.create_task(self._analyze_caption_async(video.file_path)),
            'audio': asyncio.create_task(self._analyze_audio_async(video.file_path)),
            'emotion': asyncio.create_task(self._analyze_emotion_async(video.file_path)),
        }
        
        # Wait for all tasks
        results = {}
        for key, task in tasks.items():
            try:
                results[key] = await task
            except Exception as e:
                logger.error(f"{key} analysis failed: {e}")
                results[key] = {}
        
        # Combine metrics
        results['combined_metrics'] = self._combine_metrics(results)
        
        return results
    
    def _combine_metrics(self, results: dict) -> dict:
        """Combine all metrics into unified dict for viral comparison"""
        # Ensure all boolean values are JSON-serializable
        return {
            'duration': float(results.get('hook', {}).get('duration', results.get('pacing', {}).get('duration', 0))),
            'cuts_per_second': float(results.get('pacing', {}).get('fps', 0) / 5 if results.get('pacing', {}).get('avg_shot_duration', 0) == 0 else 1/results.get('pacing', {}).get('avg_shot_duration', 1)),
            'has_face': bool(results.get('hook', {}).get('breakdown', {}).get('face_score', 0) > 0),
            'has_text': bool(results.get('caption', {}).get('caption_score', 0) > 0),
            'motion_score': float(results.get('hook', {}).get('breakdown', {}).get('motion_score', 0) * 5),
            'has_music': bool(results.get('audio', {}).get('has_music', False)),
            'has_speech': bool(results.get('audio', {}).get('has_speech', False)),
            'dominant_emotion': str(results.get('emotion', {}).get('dominant_emotion', 'unknown')),
        }
    
    def _calculate_enhanced_scores(
        self,
        technical: dict,
        comparison: dict
    ) -> dict:
        """
        MIND-BLOWING: Weighted scoring with platform-specific adjustments
        """
        # Base scores
        hook_score = technical.get('hook', {}).get('hook_score', 0)
        pacing_score = technical.get('pacing', {}).get('pacing_score', 0)
        caption_score = technical.get('caption', {}).get('caption_score', 0)
        audio_score = technical.get('audio', {}).get('audio_score', 0)
        
        # Benchmark match score
        benchmark_score = comparison.get('overall_match_score', 50)
        
        # Dynamic weights based on what matters for this video
        weights = {
            'hook': 0.30,      # Always critical
            'pacing': 0.20,
            'caption': 0.15,
            'audio': 0.20,     # NEW: Audio matters!
            'benchmark': 0.15  # NEW: Viral pattern matching
        }
        
        overall = (
            hook_score * weights['hook'] +
            pacing_score * weights['pacing'] +
            caption_score * weights['caption'] +
            audio_score * weights['audio'] +
            benchmark_score * weights['benchmark']
        )
        
        return {
            'overall_score': overall,
            'hook_score': hook_score,
            'pacing_score': pacing_score,
            'caption_score': caption_score,
            'audio_score': audio_score,
            'benchmark_match_score': benchmark_score,
            'breakdown': weights
        }
    
    def _generate_enhanced_recommendations(
        self,
        scores: dict,
        comparison: dict,
        ai_insights: dict,
        video: Video
    ) -> List[dict]:
        """
        MIND-BLOWING: Priority-ranked, actionable recommendations
        """
        recommendations = []
        
        # Add AI recommendations first (highest quality)
        if ai_insights.get('recommendations'):
            # Convert simple AI recommendations to full dict format if needed
            # Schema from Gemini service: { 'priority', 'category', 'suggestion', ... }
            recommendations.extend(ai_insights['recommendations'][:3])
        
        # Add benchmark-based recommendations
        for gap in comparison.get('gaps', []):
            recommendations.append({
                'priority': gap.get('priority', 'medium'),
                'category': 'benchmark_comparison',
                'issue': gap.get('issue', 'Gap identified'),
                'suggestion': gap.get('recommendation', 'Improve metric'),
                'expected_impact': 'Better alignment with viral patterns',
                'source': 'viral_benchmarks'
            })
        
        # Add score-based technical recommendations
        if scores['hook_score'] < 60:
            recommendations.append({
                'priority': 'high',
                'category': 'hook',
                'issue': 'Weak opening hook',
                'suggestion': 'Start with a face, text hook, or dramatic visual in first second',
                'expected_impact': f'+{60 - scores["hook_score"]:.0f} points potential',
                'source': 'technical_analysis'
            })
        
        if scores.get('audio_score', 0) < 40:
            recommendations.append({
                'priority': 'high',
                'category': 'audio',
                'issue': 'Weak audio presence',
                'suggestion': 'Add music, voiceover, or use a trending audio track',
                'expected_impact': 'Significantly improves engagement',
                'source': 'audio_analysis'
            })
        
        # Sort by priority
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        recommendations.sort(key=lambda x: priority_order.get(x.get('priority', 'medium'), 1))
        
        # Limit to top 8
        return recommendations[:8]
    
    def _calculate_viral_prediction(self, scores: dict, comparison: dict) -> str:
        """Predict viral potential"""
        overall = scores['overall_score']
        match = comparison.get('overall_match_score', 50)
        
        # Weighted: 60% overall score, 40% benchmark match
        combined = overall * 0.6 + match * 0.4
        
        if combined >= 80:
            return "Very High - Strong viral potential"
        elif combined >= 65:
            return "High - Good viral potential"
        elif combined >= 50:
            return "Medium - Needs optimization"
        else:
            return "Low - Significant improvements needed"
    
    def _predict_view_range(self, scores: dict, comparison: dict, benchmarks: Optional[dict]) -> str:
        """
        MIND-BLOWING: Predict view range based on score + benchmarks
        """
        overall = scores['overall_score']
        
        # Base view ranges (could be scaled by benchmark avg views)
        if overall >= 85:
            return "500K - 2M views"
        elif overall >= 75:
            return "200K - 800K views"
        elif overall >= 65:
            return "100K - 400K views"
        elif overall >= 50:
            return "30K - 150K views"
        else:
            return "5K - 50K views"
    
    def _get_creator_history(self, db: Session, user_id: int, limit: int = 5) -> List[dict]:
        """Get creator's previous analyses for personalization"""
        previous_analyses = db.query(Analysis).join(Video).filter(
            Video.user_id == user_id,
        ).order_by(Analysis.created_at.desc()).limit(limit).all()
        
        return [
            {
                'score': a.overall_score,
                'category': getattr(a.video, 'video_category', None),
                'created_at': a.created_at.isoformat()
            }
            for a in previous_analyses
        ]
    
    def _update_video_metadata(self, video: Video, metadata: dict, db: Session):
        """Update video record with extracted metadata"""
        if 'duration' in metadata:
            video.duration = metadata['duration']
        # Could update other fields if they existed in Video model
        db.commit()

    # --- Async Wrappers with Internal processing ---
    
    def _analyze_hook_sync(self, video_path: str) -> dict:
        try:
            with VideoProcessor(video_path) as processor:
                hook_frames = processor.extract_first_n_seconds(3)
                if not hook_frames: return {}
                
                faces = processor.detect_faces(hook_frames[0])
                motion = processor.calculate_motion_intensity(hook_frames)
                face_data = {
                    'has_face': len(faces)>0,
                    'face_count': len(faces),
                    'face_positions': faces,
                }
                return HookAnalyzer().analyze_hook(video_path, hook_frames, face_data, motion)
        except Exception as e:
            logger.error(f"Hook sync analysis failed: {e}")
            return {}

    async def _analyze_hook_async(self, video_path: str) -> dict:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(self.executor, self._analyze_hook_sync, video_path)
    
    def _analyze_pacing_sync(self, video_path: str) -> dict:
        try:
            with VideoProcessor(video_path) as processor:
                # Pacing needs more frames
                frames = processor.extract_frames(sample_rate=1, target_width=320)
                return PacingAnalyzer().analyze_pacing(frames, processor.fps, processor.duration)
        except Exception as e:
            logger.error(f"Pacing sync analysis failed: {e}")
            return {}

    async def _analyze_pacing_async(self, video_path: str) -> dict:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(self.executor, self._analyze_pacing_sync, video_path)
    
    def _analyze_caption_sync(self, video_path: str) -> dict:
        try:
            with VideoProcessor(video_path) as processor:
                 # Caption analysis on sample frames
                 frames = processor.extract_frames(sample_rate=int(processor.fps), target_width=640)
                 return CaptionAnalyzer().analyze_captions(frames, processor.fps)
        except Exception as e:
            logger.error(f"Caption sync analysis failed: {e}")
            return {}

    async def _analyze_caption_async(self, video_path: str) -> dict:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(self.executor, self._analyze_caption_sync, video_path)
    
    async def _analyze_audio_async(self, video_path: str) -> dict:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(
            self.executor,
            self.audio_analyzer.analyze_audio,
            video_path
        )
    
    async def _analyze_emotion_async(self, video_path: str) -> dict:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(
            self.executor,
            self.emotion_analyzer.analyze_emotion,
            video_path
        )
