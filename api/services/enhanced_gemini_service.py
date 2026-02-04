"""enhanced_gemini_service.py"""
import google.generativeai as genai
import asyncio
import json
import hashlib
from typing import Dict, Optional, List
from datetime import datetime, timedelta
from functools import lru_cache
import numpy as np

from api.config import settings
from api.models.database import Video, Analysis, ViralPattern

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
            print("⚠️ GEMINI_API_KEY not set. AI features will be disabled.")
            return
            
        try:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.api_key_configured = True
            print("✅ Enhanced Gemini API configured successfully")
        except Exception as e:
            print(f"❌ Error configuring Enhanced Gemini API: {e}")
            self.api_key_configured = False
            return
        
        # Model hierarchy (fallback chain)
        self.models = [
            'models/gemini-2.0-flash',      # Primary (fast + cheap) - Updated to 2.0
            'models/gemini-1.5-flash',      # Fallback 1
            'models/gemini-1.5-pro',        # Fallback 2 (slower but smarter)
        ]
        
        # Cache for expensive operations
        self.analysis_cache = {}
        self.prompt_templates = self._load_niche_templates()
    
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
                print(f"✅ Using cached analysis (saved ${self._estimate_cost()})")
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
            print(f"❌ Enhanced analysis failed: {e}")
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
🔍 TECHNICAL ANALYSIS:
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
🎵 AUDIO ANALYSIS:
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
        
        # Note: We need to escape braces in JSON examples inside f-strings using double braces {{ }} if necessary, 
        # but here json.dumps handles the JSON structure which is injected.
        # However, "json.dumps" output contains braces, which is fine as it's the specific value.
        # The prompt template itself doesn't have literal braces that conflict aside from the ones for f-string variables.
        
        prompt = f"""You are an elite short-form video strategist analyzing a {category} video for {platform}.

{context}

{template}

CRITICAL INSTRUCTIONS:
1. Watch the ENTIRE video carefully before analyzing
2. Reference specific moments with timestamps (e.g., "at 0:03 when...")
3. Compare against the viral benchmarks provided
4. If creator history is provided, note patterns and improvements
5. Be specific and actionable - no generic advice
6. Consider the target platform's algorithm preferences

Return your analysis in the following JSON structure:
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
            "content_summary": "string",
            "hook_quality": {
                "score": "integer (0-100)",
                "strengths": ["string"],
                "weaknesses": ["string"],
                "specific_timestamp_feedback": [
                    {"timestamp": "string", "feedback": "string"}
                ]
            },
            "recommendations": [
                {
                    "priority": "high/medium/low",
                    "category": "string",
                    "issue": "string",
                    "suggestion": "string",
                    "expected_impact": "string"
                }
            ],
            "viral_potential": {
                "probability": "low/medium/high/very_high",
                "confidence": "integer (0-100)",
                "explanation": "string"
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
                    print(f"⚠️ {model_name} returned invalid JSON")
                    continue
                
                # Validate structure
                if self._validate_schema(result, expected_schema):
                    print(f"✅ Success with {model_name}")
                    return result
                else:
                    print(f"⚠️ {model_name} returned invalid schema, trying next...")
                    continue
                    
            except Exception as e:
                print(f"❌ {model_name} failed: {e}")
                last_error = e
                continue
        
        raise Exception(f"All models failed. Last error: {last_error}")
    
    def _validate_and_enhance(self, result: dict, analysis: Analysis) -> dict:
        """
        MIND-BLOWING: Validate AI output and add confidence scores
        """
        # Calculate confidence based on consistency
        ai_score = result.get('viral_potential', {}).get('confidence', 0)
        technical_score = analysis.overall_score or 50
        
        # If AI and technical scores diverge significantly, lower confidence
        score_diff = abs(ai_score - technical_score)
        confidence_penalty = min(score_diff / 2, 30)  # Max 30 point penalty
        
        adjusted_confidence = max(0, ai_score - confidence_penalty)
        
        # Enhance with meta-information
        if 'meta' not in result:
            result['meta'] = {}
            
        result['meta'].update({
            'analysis_timestamp': datetime.now().isoformat(),
            'confidence_score': adjusted_confidence,
            'technical_score': technical_score,
            'ai_score': ai_score
        })
        
        return result
    
    def _validate_schema(self, result: dict, expected_schema: dict) -> bool:
        """Validate that result matches expected structure keys"""
        # Simple key check
        return all(key in result for key in expected_schema.keys())
    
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
                print(f"⚠️ Upload failed, retrying in {wait_time}s...")
                await asyncio.sleep(wait_time)
    
    async def _cleanup_file(self, video_file):
        """Cleanup with error handling"""
        try:
            await asyncio.to_thread(genai.delete_file, video_file.name)
        except Exception as e:
            print(f"⚠️ Failed to cleanup {video_file.name}: {e}")
    
    def _generate_fallback_analysis(self, analysis: Analysis) -> dict:
        """Return basic analysis if AI fails"""
        return {
            'content_summary': 'Analysis temporarily unavailable',
            'hook_quality': {'score': int(analysis.hook_score or 0)},
            'recommendations': [],
            'viral_potential': {'probability': 'unknown', 'confidence': 0},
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
            
            prompt = f"""You are coaching this creator. Previous analysis:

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
