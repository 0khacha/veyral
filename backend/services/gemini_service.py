"""gemini_service.py"""
import google.generativeai as genai
import os
import json
import asyncio
import time
from typing import Dict, Optional


from backend.config import settings

class GeminiAnalyzer:
    """
    Uses Gemini 1.5 Flash (FREE tier)
    Limits: 15 req/min, 1500 req/day, 1M tokens/day
    
    HARDENED WITH TIMEOUTS:
    - Video upload: 30 seconds max
    - Content generation: 120 seconds max  
    - File deletion: 10 seconds max
    """
    
    UPLOAD_TIMEOUT = 30
    GENERATION_TIMEOUT = 120
    DELETE_TIMEOUT = 10
    MAX_RETRIES = 2
    
    def __init__(self):
        api_key = settings.GEMINI_API_KEY
        self.api_key_available = bool(api_key)
        
        if not api_key:
            # For testing/dev without key, we want to fail gracefully with clear error
            print("WARNING: GEMINI_API_KEY not found in environment variables. AI features will be disabled.")
            print("   Get a free API key at: https://aistudio.google.com/app/apikey")
            self.model = None
            return
            
        try:
            genai.configure(api_key=api_key)
            # Use stable models for primary attempt
            self.model_name = 'gemini-2.5-flash'
            self.model = genai.GenerativeModel(self.model_name)
            print(f"Gemini API configured successfully with model: {self.model_name}")
            print(f"   API Key: {api_key[:10]}...{api_key[-4:]}")
            
            # Load Core Intelligence System Prompt
            try:
                prompt_path = "backend/prompts/core_intelligence.md"
                with open(prompt_path, "r", encoding="utf-8") as f:
                    self.core_system_prompt = f.read()
                print("✅ VEYRAL Core Intelligence Prompt loaded successfully")
            except Exception as e:
                print(f"⚠️ Failed to load Core Intelligence Prompt: {e}")
                self.core_system_prompt = "You are an expert video analyst."
                
        except Exception as e:
            print(f"Error configuring Gemini API: {e}")
            print(f"   API Key present: {bool(api_key)}")
            print(f"   Error type: {type(e).__name__}")
            self.model = None
            self.api_key_available = False
    
    async def analyze_video_semantically(
        self,
        video_path: str,
        user_metrics: dict,
        viral_benchmarks: dict
    ) -> dict:
        """
        Analyze video content semantically using Gemini's vision capabilities.
        WITH HARDENED TIMEOUTS AND ERROR RECOVERY.
        """
        if not self.model:
            return {'error': 'GEMINI_API_KEY not configured'}

        video_file = None
        try:
            # Upload video file to Gemini with timeout
            print(f"📤 Uploading video to Gemini (max {self.UPLOAD_TIMEOUT}s)...")
            try:
                video_file = await asyncio.wait_for(
                    asyncio.to_thread(genai.upload_file, path=video_path),
                    timeout=self.UPLOAD_TIMEOUT
                )
            except asyncio.TimeoutError:
                raise Exception(f"Video upload timeout (>{self.UPLOAD_TIMEOUT}s). File may be too large or network is slow.")
            
            # Wait for processing with timeout
            print(f"⏳ Processing video (max {self.UPLOAD_TIMEOUT}s)...")
            start_time = time.time()
            while video_file.state.name == "PROCESSING":
                if time.time() - start_time > self.UPLOAD_TIMEOUT:
                    raise Exception(f"Video processing timeout (>{self.UPLOAD_TIMEOUT}s)")
                await asyncio.sleep(2)
                try:
                    video_file = await asyncio.wait_for(
                        asyncio.to_thread(genai.get_file, video_file.name),
                        timeout=10
                    )
                except asyncio.TimeoutError:
                    raise Exception("Timeout checking video processing status")
            
            if video_file.state.name == "FAILED":
                raise Exception("Video processing failed on Gemini API side")
            
            print(f"Video ready for analysis")
            
            # Build comprehensive prompt
            prompt = self._build_analysis_prompt(user_metrics, viral_benchmarks)
            
            # Generate analysis with structured JSON output
            # Updated model hierarchy for maximum reliability
            models_to_try = [
                'gemini-2.5-flash',      # Confirmed active & high quota
                'gemini-flash-latest',   # Stable alias
                'gemini-2.0-flash',      # Backup
                'gemini-pro-latest'
            ]
            
            result_text = None
            last_error = None
            successful_model = None
            
            for attempt, model_name in enumerate(models_to_try):
                try:
                    print(f"🔄 Attempting model {attempt+1}/{len(models_to_try)}: {model_name} (max {self.GENERATION_TIMEOUT}s)...")
                    temp_model = genai.GenerativeModel(model_name)
                    
                    # Add retry logic for rate limits
                    max_retries = 3
                    for retry in range(max_retries):
                        try:
                            result_text = await asyncio.wait_for(
                                asyncio.to_thread(
                                    self._generate_content_sync, 
                                    temp_model,
                                    video_file, 
                                    prompt
                                ),
                                timeout=self.GENERATION_TIMEOUT
                            )
                            break  # Success - exit retry loop
                        except Exception as retry_error:
                            error_str = str(retry_error)
                            # Check if it's a rate limit error
                            if 'RESOURCE_EXHAUSTED' in error_str or 'quota' in error_str.lower() or 'rate' in error_str.lower():
                                if retry < max_retries - 1:
                                    wait_time = (retry + 1) * 5  # 5s, 10s, 15s
                                    print(f"⏳ Rate limit hit, waiting {wait_time}s before retry {retry+2}/{max_retries}...")
                                    await asyncio.sleep(wait_time)
                                    continue
                                else:
                                    raise Exception(f"Rate limit exceeded after {max_retries} retries. Please wait a few minutes and try again.")
                            else:
                                # Not a rate limit error, don't retry
                                raise
                    
                    successful_model = model_name
                    print(f"Success with model: {model_name}")
                    break
                    
                except asyncio.TimeoutError:
                    error_msg = f"Model timeout (>{self.GENERATION_TIMEOUT}s)"
                    print(f"⏱️ {error_msg} for {model_name}")
                    last_error = Exception(error_msg)
                    continue
                    
                except Exception as e:
                    error_msg = str(e)
                    print(f"Failed with model {model_name}: {error_msg}")
                    last_error = e
                    
                    # If it's an API key error, don't try other models
                    if 'API_KEY' in error_msg.upper() or 'PERMISSION' in error_msg.upper() or 'UNAUTHENTICATED' in error_msg.upper():
                        print("   API key issue detected, stopping retries")
                        break
                    continue

            
            if not result_text:
                error_detail = str(last_error) if last_error else "All models failed"
                raise Exception(f"Gemini API failed: {error_detail}")
            
            # Parse response
            try:
                result = json.loads(result_text)
            except json.JSONDecodeError:
                # Fallback if valid JSON wasn't returned
                print(f"Gemini returned invalid JSON: {result_text[:100]}...")
                return {
                    'error': 'Invalid JSON response from AI',
                    'raw_response': result_text
                }
            
            # MAP NEW SCHEMA TO OLD KEYS FOR BACKWARD COMPATIBILITY
            # while keeping the new rich data
            
            # Extract scores
            vrs = result.get('viral_readiness_score', {})
            hook = result.get('hook_intelligence', {})
            
            # Map recommendations
            growth = result.get('growth_strategy', {})
            recommendations = []
            if growth.get('quick_win'):
                recommendations.append({'category': 'Quick Win', 'suggestion': growth['quick_win']})
            for issue in growth.get('critical_issues', []):
                recommendations.append({'category': 'Critical Issue', 'suggestion': issue})
            for opp in growth.get('optimization_opportunities', []):
                recommendations.append({'category': 'Optimization', 'suggestion': opp})
            
            # Map for Auto-Editor
            hook_rewrites = hook.get('specific_rewrites', [])
            hook_options = [{'text': r.get('option', ''), 'why': r.get('rationale', '')} for r in hook_rewrites]
            
            algo_opt = result.get('algorithmic_optimization', {})
            
            return {
                # --- NEW CORE INTELLIGENCE DATA ---
                'viral_readiness_score': vrs,
                'hook_intelligence': hook,
                'retention_engineering': result.get('retention_engineering', {}),
                'viral_dna': result.get('viral_dna', {}),
                'growth_strategy': growth,
                'algorithmic_optimization': algo_opt,
                
                # --- AUTO-EDITOR COMPATIBILITY MAPPINGS ---
                'hook_generator': {
                    'options': hook_options,
                    'visual_guide': {} 
                },
                'editing_blueprint': {
                    'total_cuts_needed': result.get('retention_engineering', {}).get('estimated_cuts', 0),
                    'current_cuts': int(user_metrics.get('cuts_per_second', 0) * user_metrics.get('duration', 0))
                },
                'hashtag_caption_strategy': {
                    'optimized_caption': algo_opt.get('caption_structure', ''),
                    'hashtag_mix': {'primary': algo_opt.get('hashtags', [])}
                },
                
                # --- LEGACY MAPPINGS (for DB columns and Frontend) ---
                'semantic_analysis': result.get('content_summary', ''),
                
                # hook_evaluation -> hook_intelligence
                'hook_evaluation': {
                    'score': hook.get('strength', 0),
                    'strengths': [hook.get('hook_type', '')],
                    'weaknesses': [],
                    'specific_feedback': hook.get('analysis', '')
                },
                
                'ai_recommendations': recommendations,
                
                # content_quality_score -> viral_readiness_score.total_score
                'content_quality_score': vrs.get('total_score', 0),
                
                # trend_alignment -> viral_dna.trend_velocity
                'trend_alignment': result.get('viral_dna', {}).get('trend_velocity', 'unknown'),
                
                # viral_potential -> viral_dna.viral_potential
                'viral_potential': result.get('viral_dna', {}).get('viral_potential', 'unknown'),
                
                # Optional extras
                'storytelling_score': vrs.get('retention', 0),
                'emotional_impact': 'See detailed analysis',
                'proprietary_metrics': result.get('proprietary_metrics', {
                    'algorithm_compatibility_index': vrs.get('total_score', 0),
                    'trend_alignment_rating': 50,
                    'growth_velocity_projection': 'Calculate based on optimizations'
                })
            }

            
        except Exception as e:
            error_msg = str(e)
            print(f"Gemini analysis error: {error_msg}")
            return {
                'error': error_msg,
                'semantic_analysis': f'Analysis failed: {error_msg}',
                'ai_recommendations': []
            }
            
        finally:
            # Cleanup uploaded file with timeout
            if video_file:
                try:
                    print(f"Cleaning up uploaded file (max {self.DELETE_TIMEOUT}s)...")
                    asyncio.create_task(
                        asyncio.wait_for(
                            asyncio.to_thread(genai.delete_file, video_file.name),
                            timeout=self.DELETE_TIMEOUT
                        )
                    )
                except Exception as e:
                    print(f"Failed to delete file {video_file.name}: {e}")
            
    def _generate_content_sync(self, model, video_file, prompt):
        """Synchronous wrapper for generation to run in thread"""
        try:
            response = model.generate_content(
                [video_file, prompt],
                generation_config=genai.GenerationConfig(
                    temperature=0.7,
                    response_mime_type="application/json"
                ),
                request_options={"timeout": 120}  # 2 minute timeout
            )
            return response.text
        except Exception as e:
            # Add more context to errors
            raise Exception(f"Content generation failed: {str(e)}")
    
    def _build_analysis_prompt(self, user_metrics: dict, viral_benchmarks: dict) -> str:
        """Build actionable, copy-paste ready analysis prompt using Core Intelligence"""
        
        category = user_metrics.get('category', 'general')
        duration = user_metrics.get('duration', 0)
        cps = user_metrics.get('cuts_per_second', 0)
        has_face = user_metrics.get('has_face', False)
        has_text = user_metrics.get('has_text', False)
        
        viral_cps = viral_benchmarks.get('avg_cuts_per_sec', 0.4)
        viral_duration = viral_benchmarks.get('optimal_duration', 30)
        viral_face_pct = viral_benchmarks.get('face_in_hook_pct', 90)
        top_hooks = viral_benchmarks.get('top_hook_types', [])
        
        # Define Schema (Must match the one EnhancedGeminiAnalyzer uses for consistency)
        schema = {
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
                "estimated_cuts": "integer",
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
        
        return f"""
{self.core_system_prompt}

--------------------------------------------------------------------------------
CONTEXT FOR THIS ANALYSIS:

📊 USER'S VIDEO METRICS:
- Category: {category}
- Duration: {duration:.1f} seconds
- Cuts per second: {cps:.2f}
- Face in first 3s: {has_face}
- Text overlay: {has_text}
- Motion intensity: {user_metrics.get('motion_score', 0)}/100

🔥 VIRAL BENCHMARKS ({category}):
- Average pacing: {viral_cps:.1f} CPS
- Face in hook: {viral_face_pct:.0f}% of videos
- Optimal duration: {viral_duration:.0f}s
- Top hook types: {', '.join([h['type'] for h in top_hooks[:3]])}

🎯 YOUR TASK: Analyze this video using the VEYRAL Core Intelligence framework.

RETURN THIS EXACT JSON STRUCTURE:
{json.dumps(schema, indent=2)}
"""
    
    async def get_coaching_chat(
        self,
        video_path: str,
        user_question: str,
        previous_analysis: dict
    ) -> str:
        """Interactive Q&A about the video with timeout protection"""
        if not self.model:
            return "Gemini API not configured"
        
        video_file = None
        try:
            print(f"📤 Uploading video for chat (max {self.UPLOAD_TIMEOUT}s)...")
            try:
                video_file = await asyncio.wait_for(
                    asyncio.to_thread(genai.upload_file, path=video_path),
                    timeout=self.UPLOAD_TIMEOUT
                )
            except asyncio.TimeoutError:
                raise Exception(f"Video upload timeout (>{self.UPLOAD_TIMEOUT}s)")
            
            # Wait for processing
            print(f"⏳ Processing video for chat (max {self.UPLOAD_TIMEOUT}s)...")
            start_time = time.time()
            while video_file.state.name == "PROCESSING":
                if time.time() - start_time > self.UPLOAD_TIMEOUT:
                    raise Exception(f"Video processing timeout (>{self.UPLOAD_TIMEOUT}s)")
                await asyncio.sleep(2)
                try:
                    video_file = await asyncio.wait_for(
                        asyncio.to_thread(genai.get_file, video_file.name),
                        timeout=10
                    )
                except asyncio.TimeoutError:
                    raise Exception("Timeout checking video status")
            
            prompt = f"""
{self.core_system_prompt}

--------------------------------------------------------------------------------
CONTEXT FOR THIS COACHING SESSION:

You previously analyzed this video. Here's your analysis:
{json.dumps(previous_analysis, indent=2)}

The creator is asking: "{user_question}"

Provide a helpful, specific answer that:
1. References the actual video content
2. Gives actionable advice
3. Is conversational but professional
4. Cites specific moments/timestamps when relevant

Keep response under 200 words.
"""
            
            # Generate response with timeout
            print(f"💬 Generating response (max {self.GENERATION_TIMEOUT}s)...")
            response = await asyncio.wait_for(
                asyncio.to_thread(
                    self.model.generate_content,
                    [video_file, prompt]
                ),
                timeout=self.GENERATION_TIMEOUT
            )
            
            return response.text
            
        except asyncio.TimeoutError:
            return f"Sorry, the AI response took too long. Please try again."
        except Exception as e:
            return f"Sorry, I couldn't process that question. Error: {str(e)}"
        
        finally:
            if video_file:
                try:
                    asyncio.create_task(
                        asyncio.wait_for(
                            asyncio.to_thread(genai.delete_file, video_file.name),
                            timeout=self.DELETE_TIMEOUT
                        )
                    )
                except:
                    pass
