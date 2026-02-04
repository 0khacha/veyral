"""gemini_service.py"""
import google.generativeai as genai
import os
import json
import asyncio
import time
from typing import Dict, Optional


from api.config import settings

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
            print("⚠️ WARNING: GEMINI_API_KEY not found in environment variables. AI features will be disabled.")
            print("   Get a free API key at: https://aistudio.google.com/app/apikey")
            self.model = None
            return
            
        try:
            genai.configure(api_key=api_key)
            # Use Gemini 2.5 Flash - Current stable model (as of 2024)
            # From API list: gemini-2.5-flash is the current recommended model
            self.model_name = 'gemini-2.5-flash'
            self.model = genai.GenerativeModel(self.model_name)
            print(f"✅ Gemini API configured successfully with model: {self.model_name}")
            print(f"   API Key: {api_key[:10]}...{api_key[-4:]}")
        except Exception as e:
            print(f"❌ Error configuring Gemini API: {e}")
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
            
            print(f"✅ Video ready for analysis")
            
            # Build comprehensive prompt
            prompt = self._build_analysis_prompt(user_metrics, viral_benchmarks)
            
            # Generate analysis with structured JSON output
            # Updated model names as of 2024 API changes - using stable production models
            models_to_try = [
                'gemini-2.5-flash',      # Primary: Latest stable flash model (recommended)
                'gemini-2.5-pro',        # Backup: More capable pro model
                'gemini-2.0-flash',      # Fallback: Older stable version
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
                    print(f"✅ Success with model: {model_name}")
                    break
                    
                except asyncio.TimeoutError:
                    error_msg = f"Model timeout (>{self.GENERATION_TIMEOUT}s)"
                    print(f"⏱️ {error_msg} for {model_name}")
                    last_error = Exception(error_msg)
                    continue
                    
                except Exception as e:
                    error_msg = str(e)
                    print(f"❌ Failed with model {model_name}: {error_msg}")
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
                print(f"❌ Gemini returned invalid JSON: {result_text[:100]}...")
                return {
                    'error': 'Invalid JSON response from AI',
                    'raw_response': result_text
                }
            
            
            return {
                # New actionable fields
                'instant_action_plan': result.get('instant_action_plan', []),
                'hook_generator': result.get('hook_generator', {}),
                'editing_blueprint': result.get('editing_blueprint', {}),
                'hashtag_caption_strategy': result.get('hashtag_caption_strategy', {}),
                'whats_working_now': result.get('whats_working_now', {}),
                'score_projection': result.get('score_projection', {}),
                'quick_wins_5min': result.get('quick_wins_5min', []),
                
                # Legacy fields (for backward compatibility)
                'semantic_analysis': result.get('content_summary', ''),
                'hook_evaluation': result.get('hook_quality', {}),
                'storytelling_score': result.get('storytelling_score', 0),
                'emotional_impact': result.get('emotional_impact', ''),
                'ai_recommendations': result.get('recommendations', []),
                'trend_alignment': result.get('trend_alignment', ''),
                'content_quality_score': result.get('quality_score', 0),
                'viral_potential': result.get('viral_potential', 'unknown')
            }

            
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Gemini analysis error: {error_msg}")
            return {
                'error': error_msg,
                'semantic_analysis': f'Analysis failed: {error_msg}',
                'ai_recommendations': []
            }
            
        finally:
            # Cleanup uploaded file with timeout
            if video_file:
                try:
                    print(f"🧹 Cleaning up uploaded file (max {self.DELETE_TIMEOUT}s)...")
                    asyncio.create_task(
                        asyncio.wait_for(
                            asyncio.to_thread(genai.delete_file, video_file.name),
                            timeout=self.DELETE_TIMEOUT
                        )
                    )
                except Exception as e:
                    print(f"⚠️ Failed to delete file {video_file.name}: {e}")
            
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
        """Build actionable, copy-paste ready analysis prompt"""
        
        category = user_metrics.get('category', 'general')
        duration = user_metrics.get('duration', 0)
        cps = user_metrics.get('cuts_per_second', 0)
        has_face = user_metrics.get('has_face', False)
        has_text = user_metrics.get('has_text', False)
        
        viral_cps = viral_benchmarks.get('avg_cuts_per_sec', 0.4)
        viral_duration = viral_benchmarks.get('optimal_duration', 30)
        viral_face_pct = viral_benchmarks.get('face_in_hook_pct', 90)
        top_hooks = viral_benchmarks.get('top_hook_types', [])
        
        return f"""You are a Viral Video Intelligence Agent that transforms data analysis into actionable, copy-paste solutions for content creators.

📊 USER'S VIDEO METRICS:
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

🎯 YOUR TASK: Generate a practical, action-oriented report with copy-paste ready solutions.

RETURN THIS EXACT JSON STRUCTURE:
{{
  "instant_action_plan": [
    {{
      "action": "Add Statement Hook in First Second",
      "time_required": "2 minutes",
      "expected_impact": "+25 points potential",
      "instruction": "Replace current opening with: '[Generated hook based on their content]'",
      "why_it_works": "63.4% of viral videos use statement hooks - proven to increase watch time by 40%"
    }},
    // 3-5 items total, ordered by impact
  ],
  
  "hook_generator": {{
    "options": [
      {{
        "text": "[Exact hook text option 1]",
        "why": "Uses proven statement pattern"
      }},
      {{
        "text": "[Exact hook text option 2]",
        "why": "Creates curiosity gap"
      }},
      {{
        "text": "[Exact hook text option 3]",
        "why": "Addresses pain point directly"
      }},
      {{
        "text": "[Exact hook text option 4]",
        "why": "Uses trending format"
      }},
      {{
        "text": "[Exact hook text option 5]",
        "why": "Emotional trigger"
      }}
    ],
    "visual_guide": {{
      "start_frame": "Describe exactly what should be on screen at 0:00",
      "text_overlay": "[Exact text to display] at 0:00",
      "face_position": "Close-up/medium shot/etc."
    }}
  }},
  
  "editing_blueprint": {{
    "hook_zone": {{
      "timestamp": "0:00-0:03",
      "shot_description": "[Exact shot description]",
      "text_to_add": "[specific text]",
      "cuts_needed": 2
    }},
    "main_content": {{
      "timestamp": "0:03-0:{int(duration*0.75):02d}",
      "shot_sequence": "[Exact shot sequence]",
      "cuts_needed": {max(1, int((duration * 0.75 - 3) * viral_cps))},
      "cut_frequency": "one every {(duration * 0.75 - 3) / max(1, int((duration * 0.75 - 3) * viral_cps)):.1f} seconds"
    }},
    "payoff_cta": {{
      "timestamp": "0:{int(duration*0.75):02d}-0:{int(duration):02d}",
      "shot_description": "[Exact ending description]",
      "cta_text": "[specific CTA]"
    }},
    "total_cuts_needed": {max(3, int(duration * viral_cps))},
    "current_cuts": {int(duration * cps)}
  }},
  
  "hashtag_caption_strategy": {{
    "optimized_caption": "[Generate complete caption text they can copy - 2-3 sentences max, engaging, with emoji]",
    "hashtag_mix": {{
      "primary": ["#hashtag1", "#hashtag2", "#hashtag3"],
      "trending_boosters": ["#trending1", "#trending2"],
      "avoid": ["#oversaturated1", "#oversaturated2"]
    }},
    "why_this_works": "[Brief explanation based on data]"
  }},
  
  "whats_working_now": {{
    "viral_pattern": "[Describe the winning formula in their niche]",
    "steal_worthy_examples": [
      {{
        "description": "[Describe viral video example 1]",
        "why_it_worked": "[Reason]",
        "apply_to_yours": "[Specific suggestion]"
      }},
      {{
        "description": "[Describe viral video example 2]",
        "why_it_worked": "[Reason]",
        "apply_to_yours": "[Specific suggestion]"
      }}
    ]
  }},
  
  "score_projection": {{
    "current_score": {max(10, int(50 - abs(duration - viral_duration) * 2 - abs(cps - viral_cps) * 20))},
    "if_fix_hook_face": {max(20, int(65 - abs(duration - viral_duration) * 1.5))},
    "if_fix_pacing": {max(30, int(75 - abs(duration - viral_duration)))},
    "if_fix_all": {min(95, int(85 + (10 if has_text else 0)))},
    "current_reach": "500-2,000 views",
    "after_fixes": "5,000-20,000 views",
    "viral_threshold": "50,000-500,000 views"
  }},
  
  "quick_wins_5min": [
    {{
      "action": "[Specific action with exact tool/method]",
      "time": "2 min",
      "impact": "+8 points"
    }},
    {{
      "action": "[Specific action with exact tool/method]",
      "time": "3 min",
      "impact": "+12 points"
    }},
    {{
      "action": "[Specific action with exact tool/method]",
      "time": "5 min",
      "impact": "+15 points"
    }}
  ],
  
  "content_summary": "2-3 sentence summary of what this video is about",
  "hook_quality": {{
    "score": <0-100>,
    "strengths": ["specific strength"],
    "weaknesses": ["specific weakness"],
    "specific_feedback": "Detailed moment-by-moment analysis"
  }},
  "storytelling_score": <0-100>,
  "emotional_impact": "What emotions this evokes and shareability",
  "quality_score": <0-100>,
  "viral_potential": "low/medium/high with explanation"
}}

CRITICAL RULES:
1. Be SPECIFIC, not generic - give exact numbers, timestamps, and examples
2. Generate ACTUAL content - write the hooks, captions, hashtags they can copy
3. Use THEIR video context - reference what you see in the video
4. Make it TIME-BOUND - every suggestion includes time to implement
5. Show EXPECTED IMPACT - use phrases like "This could increase reach from X to Y"
6. Make it COPY-PASTE ready - use quotation marks for ready-to-use content
7. Avoid jargon - explain technical terms
8. Be encouraging but honest - frame issues as opportunities

TONE: Helpful coach + practical mentor. Give them the exact playbook to win.
GOAL: After reading this, the creator can improve their video in 10-30 minutes without googling anything.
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
            
            prompt = f"""You previously analyzed this video. Here's your analysis:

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
