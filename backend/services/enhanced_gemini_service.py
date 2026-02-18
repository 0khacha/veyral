"""enhanced_gemini_service.py"""
import google.generativeai as genai
import asyncio
import json
import hashlib
from typing import Dict, Optional, List
from datetime import datetime, timedelta
from functools import lru_cache
import numpy as np

from backend.config import settings
from backend.models.database import Video, Analysis, ViralPattern

class EnhancedGeminiAnalyzer:
    """
    Next-gen Gemini integration with:
    - Multimodal context (video + audio + metadata)
    - Adaptive prompting based on niche
    - Caching for cost optimization
    - Fallback models
    - Confidence scoring
    """
    
    def __init__(self):
        self.api_key_configured = False
        
        if not settings.GEMINI_API_KEY:
            print("GEMINI_API_KEY not set. AI features will be disabled.")
            return
            
        try:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.api_key_configured = True
            print("Enhanced Gemini API configured successfully")
        except Exception as e:
            print(f"Error configuring Enhanced Gemini API: {e}")
            self.api_key_configured = False
            return
        
        # Model hierarchy (fallback chain) - Optimized for reliability
        self.models = [
            'gemini-2.5-flash',             # Confirmed active & high quota
            'gemini-flash-latest',          # Points to latest stable flash
            'gemini-2.0-flash',             # Backup
            'gemini-pro-latest'              # High-power backup (for complex videos)
        ]
        
        # Cache for expensive operations
        self.analysis_cache = {}
        self.prompt_templates = self._load_niche_templates()
        
        # Load Core Intelligence System Prompt
        try:
            prompt_path = "backend/prompts/core_intelligence.md"
            with open(prompt_path, "r", encoding="utf-8") as f:
                self.core_system_prompt = f.read()
            print("✅ VEYRAL Core Intelligence Prompt loaded successfully")
        except Exception as e:
            print(f"⚠️ Failed to load Core Intelligence Prompt: {e}")
            self.core_system_prompt = "You are an expert video analyst."

    async def analyze_video_with_full_context(
        self,
        video: Video,
        analysis: Analysis,
        metadata: dict,
        audio_analysis: Optional[dict] = None,
        emotion_analysis: Optional[dict] = None,
        viral_benchmarks: Optional[dict] = None,
        creator_history: Optional[List[dict]] = None
    ) -> dict:
        """
        MIND-BLOWING: Uses ALL available context for intelligent analysis
        
        Args:
            video: Video database record with metadata
            analysis: Preliminary analysis results
            metadata: Technical video metadata
            audio_analysis: Speech + music analysis
            emotion_analysis: Facial emotion tracking
            viral_benchmarks: Niche-specific benchmarks
            creator_history: Previous videos from this creator
        """
        if not self.api_key_configured:
            return self._generate_fallback_analysis(analysis)
            
        # Generate cache key from video content hash
        cache_key = self._generate_cache_key(video, metadata)
        
        # Check cache (valid for 24 hours)
        if cache_key in self.analysis_cache:
            cached = self.analysis_cache[cache_key]
            if datetime.now() - cached['timestamp'] < timedelta(hours=24):
                print(f"Using cached analysis (saved ${self._estimate_cost()})")
                return cached['result']
        
        try:
            # Upload video with progress tracking
            print(f"📤 Uploading {video.filename} to Gemini...")
            video_file = await self._upload_with_retry(video.file_path)
            
            # Build context-rich prompt
            prompt = self._build_adaptive_prompt(
                video=video,
                analysis=analysis,
                metadata=metadata,
                audio=audio_analysis,
                emotion=emotion_analysis,
                benchmarks=viral_benchmarks,
                history=creator_history
            )
            
            # Generate with structured output
            result = await self._generate_with_fallback(
                video_file=video_file,
                prompt=prompt,
                expected_schema=self._get_analysis_schema()
            )
            
            # Validate and enhance result
            validated_result = self._validate_and_enhance(result, analysis)
            
            # Cache result
            self.analysis_cache[cache_key] = {
                'timestamp': datetime.now(),
                'result': validated_result
            }
            
            # Cleanup
            await self._cleanup_file(video_file)
            
            return validated_result
            
        except Exception as e:
            print(f"Enhanced analysis failed: {e}")
            return self._generate_fallback_analysis(analysis)
    
    def _build_adaptive_prompt(
        self,
        video: Video,
        analysis: Analysis,
        metadata: dict,
        audio: Optional[dict],
        emotion: Optional[dict],
        benchmarks: Optional[dict],
        history: Optional[List[dict]]
    ) -> str:
        """
        MIND-BLOWING: Constructs niche-specific, context-aware prompts
        """
        
        # Select template based on category
        # Safe access to video attributes in case they are None
        category = getattr(video, 'video_category', None) or 'general'
        niche = getattr(video, 'video_niche', None) or 'general'
        platform = getattr(video, 'target_platform', None) or 'social media'
        
        template = self.prompt_templates.get(category, self.prompt_templates['general'])
        
        # Build comprehensive context sections
        sections = []
        
        # 1. VIDEO METADATA SECTION
        duration_str = f"{video.duration:.1f}s" if video.duration else 'Unknown'
        sections.append(f"""
📹 VIDEO METADATA:
- Platform: {platform}
- Category: {category}
- Niche: {niche}
- Duration: {duration_str}
- Resolution: {metadata.get('resolution', 'Unknown')}
- Caption: "{getattr(video, 'user_caption', '') or 'N/A'}"
""")
        
        # 2. TECHNICAL ANALYSIS SECTION
        sections.append(f"""
⚙️ TECHNICAL ANALYSIS:
- Hook Score: {analysis.hook_score or 0:.0f}/100
- Pacing Score: {analysis.pacing_score or 0:.0f}/100
- Caption Score: {analysis.caption_score or 0:.0f}/100
- Overall Score: {analysis.overall_score or 0:.0f}/100
- Cuts per second: {metadata.get('cuts_per_second', 0):.2f}
- Face detected: {metadata.get('has_face', False)}
- Text overlay: {metadata.get('has_text', False)}
""")
        
        # 3. AUDIO ANALYSIS SECTION (if available)
        if audio:
            sections.append(f"""
🔊 AUDIO ANALYSIS:
- Transcript: "{audio.get('transcript', 'N/A')[:200]}..."
- Has music: {audio.get('has_music', False)}
- Music energy: {audio.get('music_energy', 0):.0f}/100
- Speech energy: {audio.get('speech_energy', 0):.0f}/100
""")
        
        # 4. EMOTION ANALYSIS SECTION (if available)
        if emotion:
            emotional_arc = emotion.get('emotional_journey', [])
            sections.append(f"""
😊 EMOTION ANALYSIS:
- Dominant emotion: {emotion.get('dominant_emotion', 'unknown')}
- Emotional variety: {emotion.get('emotion_variety_score', 0):.0f}/100
- Arc: {' → '.join([e.get('emotion', 'unknown') for e in emotional_arc[:5]])}
""")
        
        # 5. VIRAL BENCHMARKS SECTION (if available)
        if benchmarks:
            sections.append(f"""
🔥 VIRAL BENCHMARKS ({category} category):
- Based on {benchmarks.get('total_videos_analyzed', 0)} viral videos
- Avg pacing: {benchmarks.get('avg_cuts_per_sec', 0):.1f} cuts/sec
- Optimal duration: {benchmarks.get('optimal_duration', 0):.0f}s
""")
        
        # 6. CREATOR HISTORY SECTION (if available)
        if history and len(history) > 0:
            avg_score = np.mean([h.get('score', 0) for h in history])
            sections.append(f"""
📊 CREATOR HISTORY:
- Previous videos analyzed: {len(history)}
- Average score: {avg_score:.0f}/100
""")
        
        # Build final prompt
        context = '\\n'.join(sections)
        
        prompt = f"""
{self.core_system_prompt}

--------------------------------------------------------------------------------
CONTEXT FOR THIS ANALYSIS:

You are analyzing a {category} video for {platform} in the {niche} niche.

{context}

{template}

CRITICAL INSTRUCTIONS:
1. Watch the ENTIRE video carefully before analyzing
2. Reference specific moments with timestamps (e.g., "at 0:03 when...")
3. Compare against the viral benchmarks provided
4. If creator history is provided, note patterns and improvements
5. Be specific and actionable - no generic advice
6. Consider the target platform's algorithm preferences

Return your analysis in the specific JSON structure below. ensure valid JSON:
{json.dumps(self._get_analysis_schema(), indent=2)}
"""
        
        return prompt
    
    def _load_niche_templates(self) -> Dict[str, str]:
        """
        MIND-BLOWING: Niche-specific analysis templates
        """
        return {
            'comedy': """
🎭 COMEDY VIDEO ANALYSIS FOCUS:
- Does the hook deliver a laugh or strong reaction in first 3 seconds?
- Is the punchline clear and well-timed?
- Does the pacing match the joke structure?
- Are facial expressions exaggerated enough for mobile viewing?
- Does it have rewatchability/sharability?
            """,
            
            'educational': """
📚 EDUCATIONAL VIDEO ANALYSIS FOCUS:
- Is the value proposition clear in the first 3 seconds?
- Does it follow a clear structure (problem → solution)?
- Are complex concepts simplified effectively?
- Is the pacing appropriate for information retention?
- Does it leave viewers wanting more (knowledge gap)?
            """,
            
            'general': """
🎥 GENERAL VIDEO ANALYSIS FOCUS:
- Does the hook create curiosity or emotion in 3 seconds?
- Is there a clear narrative or message?
- Does it hold attention throughout?
- Is it shareable/relatable?
- Does it deliver on the hook's promise?
            """
        }
    
    def _get_analysis_schema(self) -> dict:
        """Define expected JSON structure"""
        return {
            "content_summary": "string - Brief 1-2 sentence summary of video content",
            "viral_readiness_score": {
                "total_score": "integer (0-100)",
                "hook": "integer (0-100)",
                "retention": "integer (0-100)", 
                "engagement": "integer (0-100)",
                "shareability": "integer (0-100)"
            },
            "hook_intelligence": {
                "hook_type": "string - e.g., 'Visual Shock', 'Curiosity Gap'",
                "strength": "integer (0-100)", 
                "analysis": "string - Detailed analysis of the first 3 seconds",
                "specific_rewrites": [
                    {
                        "option": "string",
                        "rationale": "string"
                    }
                ],
                "stop_scroll_impact": "string - Predicted impact of improvements"
            },
            "retention_engineering": {
                "drop_off_points": [
                    {
                        "timestamp": "string",
                        "reason": "string",
                        "fix": "string"
                    }
                ],
                "pacing_analysis": "string",
                "engagement_triggers_missed": ["string"],
                "re_edit_suggestions": [
                    {
                        "action": "string (cut/reorder/add_broll/speed_up)",
                        "timestamp": "string",
                        "description": "string",
                        "expected_impact": "string"
                    }
                ]
            },
            "viral_dna": {
                "score": "integer (0-100)",
                "viral_potential": "low/medium/high/very_high",
                "trend_velocity": "rising/peaking/declining/unknown",
                "niche_patterns_detected": ["string"],
                "cross_platform_tips": ["string"]
            },
            "algorithmic_optimization": {
                "caption_structure": "string - Suggested caption text",
                "hashtags": ["string"],
                "posting_time": "string"
            },
            "growth_strategy": {
                "quick_win": "string - The ONE most important change",
                "critical_issues": ["string"],
                "optimization_opportunities": ["string"],
                "projected_impact": "string"
            },
            "proprietary_metrics": {
                "algorithm_compatibility_index": "integer (0-100) - How well it fits the platform algorithm",
                "trend_alignment_rating": "integer (0-100) - Alignment with current trends",
                "growth_velocity_projection": "string - Estimated view potential (e.g., '10k-50k views')"
            }
        }
    
    async def _generate_with_fallback(
        self,
        video_file,
        prompt: str,
        expected_schema: dict
    ) -> dict:
        """
        MIND-BLOWING: Try multiple models with intelligent fallback
        """
        last_error = None
        
        for model_name in self.models:
            try:
                print(f"🔄 Attempting analysis with {model_name}...")
                
                model = genai.GenerativeModel(model_name)
                
                # Run sync generation in a thread to keep async loop unblocked
                response = await asyncio.to_thread(
                    model.generate_content,
                    [video_file, prompt],
                    generation_config=genai.GenerationConfig(
                        temperature=0.4,
                        response_mime_type="application/json"
                    )
                )
                
                # Parse and validate
                try:
                    result = json.loads(response.text)
                except json.JSONDecodeError:
                    print(f"{model_name} returned invalid JSON")
                    continue
                
                # Validate structure
                if self._validate_schema(result, expected_schema):
                    print(f"Success with {model_name}")
                    return result
                else:
                    print(f"{model_name} returned invalid schema, trying next...")
                    continue
                    
            except Exception as e:
                print(f"{model_name} failed: {e}")
                last_error = e
                continue
        
        raise Exception(f"All models failed. Last error: {last_error}")
    
    def _validate_and_enhance(self, result: dict, analysis: Analysis) -> dict:
        """
        MIND-BLOWING: Validate AI output and add confidence scores
        """
        # Calculate confidence based on consistency
        # Use viral_dna.viral_potential map to score
        potential_map = {'low': 25, 'medium': 50, 'high': 75, 'very_high': 95}
        ai_score = 0
        viral_potential = result.get('viral_dna', {}).get('viral_potential', 'low')
        if viral_potential in potential_map:
            ai_score = potential_map[viral_potential]
            
        technical_score = analysis.overall_score or 50
        
        # If AI and technical scores diverge significantly, lower confidence
        score_diff = abs(ai_score - technical_score)
        confidence_penalty = min(score_diff / 2, 30)  # Max 30 point penalty
        
        adjusted_confidence = max(0, 85 - confidence_penalty) # Base confidence 85
        
        # Enhance with meta-information
        if 'meta' not in result:
            result['meta'] = {}
            
        result['meta'].update({
            'analysis_timestamp': datetime.now().isoformat(),
            'confidence_score': adjusted_confidence,
            'technical_score': technical_score,
            'ai_score': ai_score
        })
        
        # Backward compatibility mapping for old frontend
        # Map new schema to old expected fields if needed by frontend
        result['hook_quality'] = result.get('hook_intelligence', {})
        result['recommendations'] = [
            {'category': 'Quick Win', 'suggestion': result.get('growth_strategy', {}).get('quick_win', '')},
            {'category': 'Optimization', 'suggestion': 'Check retention engineering section'}
        ]
        
        # Ensure proprietary_metrics exists for frontend safety
        if 'proprietary_metrics' not in result:
             # Fallback calculation if AI missed it
             result['proprietary_metrics'] = {
                'algorithm_compatibility_index': result.get('viral_readiness_score', {}).get('total_score', 0),
                'trend_alignment_rating': 50, # Default average
                'growth_velocity_projection': 'Calculate based on optimizations'
             }

        return result
    
    def _validate_schema(self, result: dict, expected_schema: dict) -> bool:
        """Validate that result matches expected structure keys"""
        # Simple key check - check top level keys
        required_keys = ['viral_readiness_score', 'hook_intelligence', 'retention_engineering', 'growth_strategy']
        return all(key in result for key in required_keys)
    
    def _generate_cache_key(self, video: Video, metadata: dict) -> str:
        """Generate unique cache key from video content"""
        # Use filename, modification time, or checking file hash would be improved in future
        # Here we use path + duration + cuts as a proxy for content uniqueness
        content = f"{video.file_path}_{video.duration}_{metadata.get('cuts_per_second', 0)}"
        return hashlib.md5(content.encode()).hexdigest()
    
    async def _upload_with_retry(self, video_path: str, max_retries: int = 3):
        """Upload with exponential backoff"""
        for attempt in range(max_retries):
            try:
                # Use to_thread for blocking upload
                video_file = await asyncio.to_thread(
                    genai.upload_file,
                    path=video_path
                )
                
                # Wait for processing
                while video_file.state.name == "PROCESSING":
                    await asyncio.sleep(2)
                    video_file = await asyncio.to_thread(
                        genai.get_file,
                        video_file.name
                    )
                
                if video_file.state.name == "FAILED":
                    raise Exception("Video processing failed")
                
                return video_file
                
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                wait_time = 2 ** attempt
                print(f"Upload failed, retrying in {wait_time}s...")
                await asyncio.sleep(wait_time)
    
    async def _cleanup_file(self, video_file):
        """Cleanup with error handling"""
        try:
            await asyncio.to_thread(genai.delete_file, video_file.name)
        except Exception as e:
            print(f"Failed to cleanup {video_file.name}: {e}")
    
    def _generate_fallback_analysis(self, analysis: Analysis) -> dict:
        """Return basic analysis if AI fails"""
        return {
            'content_summary': 'Analysis temporarily unavailable',
            'viral_readiness_score': {'total_score': int(analysis.overall_score or 0)},
            'hook_intelligence': {'score': int(analysis.hook_score or 0)},
            'growth_strategy': {'quick_win': 'Reduce text in first 3 seconds'},
            'meta': {'error': 'AI analysis failed, showing technical scores only'}
        }
    
    def _estimate_cost(self) -> float:
        """Estimate API cost saved by caching"""
        # Gemini Flash pricing (approximate) - $0.075 / 1M input tokens
        # Video is expensive in tokens, roughly 2000-3000 tokens per minute?
        return 0.002
    
    async def interactive_coaching(
        self,
        video: Video,
        question: str,
        previous_analysis: dict,
        conversation_history: List[dict] = None
    ) -> str:
        """
        MIND-BLOWING: Multi-turn coaching with memory
        """
        if not self.api_key_configured:
            return "AI services are not configured."

        try:
            video_file = await self._upload_with_retry(video.file_path)
            
            # Build conversation context
            messages = conversation_history or []
            messages.append({
                'role': 'user',
                'content': question
            })
            
            prompt = f"""
{self.core_system_prompt}

--------------------------------------------------------------------------------
CONTEXT FOR THIS COACHING SESSION:

You are coaching this creator. Previous analysis:
{json.dumps(previous_analysis, indent=2)}

Conversation history:
{json.dumps(messages[:-1], indent=2)}

Creator asks: "{question}"

Provide a helpful, specific answer that:
1. References the actual video content with timestamps
2. Gives actionable, step-by-step advice
3. Explains WHY your suggestion will help
4. Provides examples or comparisons to viral videos
5. Keeps response under 250 words

Be conversational but professional. Act like an experienced mentor."""
            
            model = genai.GenerativeModel(self.models[0])
            response = await asyncio.to_thread(
                model.generate_content,
                [video_file, prompt]
            )
            
            await self._cleanup_file(video_file)
            
            return response.text
            
        except Exception as e:
            return f"I'm having trouble processing that question. Error: {str(e)}"
