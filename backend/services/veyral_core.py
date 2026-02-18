"""
VEYRAL Core Intelligence Engine

Real AI-powered video analysis using Gemini API.
NO placeholder data. NO fake scores. Every output is computed from actual video content.
"""

import json
import asyncio
import time
from typing import Dict, List, Optional
import google.generativeai as genai
from backend.config import settings


class VeyralCore:
    """
    Core logic for VEYRAL Premium Analysis service.
    Uses Gemini API for real video intelligence.
    """

    UPLOAD_TIMEOUT = 60
    GENERATION_TIMEOUT = 180
    DELETE_TIMEOUT = 10

    def __init__(self):
        api_key = settings.GEMINI_API_KEY
        self.api_available = bool(api_key)

        if not api_key:
            print("⚠️ VEYRAL Core: GEMINI_API_KEY not configured")
            self.model = None
            return

        try:
            genai.configure(api_key=api_key)
            self.model_name = 'gemini-2.5-flash'
            self.model = genai.GenerativeModel(self.model_name)
            print(f"✅ VEYRAL Core initialized with {self.model_name}")

            # Load system prompt
            try:
                with open("backend/prompts/core_intelligence.md", "r", encoding="utf-8") as f:
                    self.system_prompt = f.read()
            except Exception:
                self.system_prompt = "You are an expert short-form video analyst and growth coach."

        except Exception as e:
            print(f"❌ VEYRAL Core init failed: {e}")
            self.model = None
            self.api_available = False

    async def _upload_video(self, video_path: str):
        """Upload video to Gemini with timeout."""
        print(f"📤 Uploading video to Gemini...")
        video_file = await asyncio.wait_for(
            asyncio.to_thread(genai.upload_file, path=video_path),
            timeout=self.UPLOAD_TIMEOUT
        )

        # Wait for processing
        start = time.time()
        while video_file.state.name == "PROCESSING":
            if time.time() - start > self.UPLOAD_TIMEOUT:
                raise Exception("Video processing timeout")
            await asyncio.sleep(2)
            video_file = await asyncio.wait_for(
                asyncio.to_thread(genai.get_file, video_file.name),
                timeout=10
            )

        if video_file.state.name == "FAILED":
            raise Exception("Gemini video processing failed")

        return video_file

    async def _generate(self, video_file, prompt: str) -> dict:
        """Generate content with retry logic."""
        models_to_try = [
            'gemini-2.5-flash', 
            'gemini-flash-latest', 
            'gemini-2.0-flash',
            'gemini-pro-latest'
        ]

        for model_name in models_to_try:
            try:
                temp_model = genai.GenerativeModel(model_name)
                response = await asyncio.wait_for(
                    asyncio.to_thread(
                        temp_model.generate_content,
                        [video_file, prompt],
                        generation_config=genai.GenerationConfig(
                            temperature=0.7,
                            response_mime_type="application/json"
                        ),
                        request_options={"timeout": 120}
                    ),
                    timeout=self.GENERATION_TIMEOUT
                )
                result = json.loads(response.text)
                print(f"✅ Analysis complete with {model_name}")
                return result
            except Exception as e:
                print(f"⚠️ {model_name} failed: {e}")
                if 'API_KEY' in str(e).upper():
                    raise
                continue

        raise Exception("All Gemini models failed")

    async def _cleanup(self, video_file):
        """Clean up uploaded file."""
        if video_file:
            try:
                asyncio.create_task(
                    asyncio.wait_for(
                        asyncio.to_thread(genai.delete_file, video_file.name),
                        timeout=self.DELETE_TIMEOUT
                    )
                )
            except Exception:
                pass

    async def complete_analysis(
        self,
        video_path: str,
        niche: str,
        platform: str,
        duration: float,
        caption: Optional[str] = "",
        hashtags: Optional[List[str]] = None
    ) -> Dict:
        """
        Complete VEYRAL analysis using ALL 5 frameworks.
        Every score is computed by Gemini from real video content.
        """
        if not self.model:
            raise Exception("Gemini API not configured. Set GEMINI_API_KEY in .env")

        video_file = None
        try:
            video_file = await self._upload_video(video_path)

            prompt = f"""
{self.system_prompt}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
COMPLETE VEYRAL PREMIUM ANALYSIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CREATOR CONTEXT:
- Niche: {niche}
- Target Platform: {platform}
- Video Duration: {duration:.1f}s
- Current Caption: {caption or 'None provided'}
- Current Hashtags: {', '.join(hashtags) if hashtags else 'None'}

Analyze this video using ALL 5 VEYRAL frameworks and return this EXACT JSON:

{{
    "vrs": {{
        "overall": <integer 0-100>,
        "hook": <integer 0-100>,
        "retention": <integer 0-100>,
        "engagement": <integer 0-100>,
        "shareability": <integer 0-100>,
        "breakdown": "<string: Concise explanation of each score>"
    }},
    "hook_intelligence": {{
        "score": <integer 0-100>,
        "hook_type": "<string: e.g. 'Visual Shock', 'Curiosity Gap', 'Pattern Interrupt'>",
        "first_3_seconds": "<string: Detailed analysis of what happens in first 3 seconds>",
        "scroll_stop_probability": <integer 0-100>,
        "emotional_triggers": ["<string: emotion detected>"],
        "face_detected": <boolean>,
        "motion_intensity": "<string: low/medium/high>",
        "curiosity_gap_score": <integer 0-100>,
        "rewrites": [
            {{
                "text": "<string: Rewritten hook>",
                "rationale": "<string: Why this works better>",
                "predicted_uplift": "<string: e.g. '+25% retention'>"
            }}
        ],
        "analysis": "<string: Full hook analysis>"
    }},
    "retention_engineering": {{
        "score": <integer 0-100>,
        "predicted_avg_watch_pct": <integer 0-100>,
        "drop_off_points": [
            {{
                "timestamp": "<string: e.g. '0:08'>",
                "severity": "<string: critical/major/minor>",
                "reason": "<string: Why viewers leave here>",
                "fix": "<string: Specific edit to fix this>"
            }}
        ],
        "pacing_analysis": "<string: Assessment of content pacing>",
        "boredom_zones": ["<string: timestamp ranges>"],
        "engagement_triggers_present": ["<string>"],
        "engagement_triggers_missing": ["<string>"],
        "re_edit_suggestions": [
            {{
                "action": "<string: cut/reorder/add_broll/speed_up>",
                "timestamp": "<string>",
                "description": "<string: What to do>",
                "expected_impact": "<string>"
            }}
        ]
    }},
    "viral_dna": {{
        "score": <integer 0-100>,
        "viral_potential": "<string: low/medium/high/very_high>",
        "archetype_match": "<string: Which viral archetype this matches>",
        "structural_patterns": ["<string: patterns detected>"],
        "trend_velocity": "<string: rising/peaking/declining/emerging>",
        "platform_fit": {{
            "tiktok": <integer 0-100>,
            "reels": <integer 0-100>,
            "shorts": <integer 0-100>
        }},
        "cross_platform_tips": ["<string>"],
        "niche_patterns_detected": ["<string>"]
    }},
    "algorithm_optimization": {{
        "score": <integer 0-100>,
        "caption_rewrite": "<string: Optimized caption>",
        "hashtag_strategy": {{
            "primary": ["<string: high-relevance hashtags>"],
            "trending": ["<string: currently trending>"],
            "niche": ["<string: niche-specific>"]
        }},
        "posting_time": "<string: Best time to post>",
        "engagement_velocity_tips": ["<string>"],
        "algorithm_signals_present": ["<string>"],
        "algorithm_signals_missing": ["<string>"]
    }},
    "competitive_intelligence": {{
        "score": <integer 0-100>,
        "niche_positioning": "<string: How this video compares to top performers>",
        "gaps_vs_top_creators": ["<string: What top creators do that this video lacks>"],
        "differentiation_opportunities": ["<string>"],
        "content_strengths": ["<string: What this video does well>"]
    }},
    "action_plan": {{
        "quick_win": "<string: The ONE most impactful change>",
        "critical_issues": ["<string>"],
        "optimization_opportunities": ["<string>"],
        "predicted_impact": "<string: Expected result if ALL changes applied>",
        "priority_ranked_changes": [
            {{
                "rank": <integer>,
                "change": "<string>",
                "effort": "<string: easy/medium/hard>",
                "impact": "<string: low/medium/high>",
                "predicted_uplift": "<string>"
            }}
        ]
    }},
    "content_summary": "<string: 2-sentence summary of the video content>"
}}

CRITICAL RULES:
- Every score MUST be computed from actual video content analysis
- Every recommendation MUST reference specific moments from the video
- Include REAL timestamps from the video
- Do NOT use placeholder data
- Be brutally honest — creators pay for truth, not flattery
"""
            result = await self._generate(video_file, prompt)
            return result

        except Exception as e:
            raise Exception(f"VEYRAL Complete Analysis failed: {str(e)}")
        finally:
            await self._cleanup(video_file)


class VeyralQuick:
    """Quick single-framework analysis using Gemini."""

    def __init__(self):
        self.core = VeyralCore()

    async def _analyze_single(self, video_path: str, prompt: str) -> Dict:
        """Run a single-framework analysis."""
        if not self.core.model:
            raise Exception("Gemini API not configured")

        video_file = None
        try:
            video_file = await self.core._upload_video(video_path)
            full_prompt = f"{self.core.system_prompt}\n\n{prompt}"
            result = await self.core._generate(video_file, full_prompt)
            return result
        finally:
            await self.core._cleanup(video_file)

    async def hook_only(self, video_path: str, niche: str, platform: str) -> Dict:
        prompt = f"""
Analyze ONLY the hook (first 3 seconds) of this {niche} video for {platform}.

Return this JSON:
{{
    "score": <integer 0-100>,
    "hook_type": "<string>",
    "first_3_seconds": "<string: detailed analysis>",
    "scroll_stop_probability": <integer 0-100>,
    "emotional_triggers": ["<string>"],
    "face_detected": <boolean>,
    "curiosity_gap_score": <integer 0-100>,
    "rewrites": [
        {{"text": "<string>", "rationale": "<string>", "predicted_uplift": "<string>"}}
    ],
    "analysis": "<string: full analysis>"
}}

Base EVERY score on actual video content. Reference real moments.
"""
        return await self._analyze_single(video_path, prompt)

    async def retention_only(self, video_path: str, duration: float, niche: str, platform: str) -> Dict:
        prompt = f"""
Analyze ONLY the retention pattern of this {duration:.1f}s {niche} video for {platform}.

Return this JSON:
{{
    "score": <integer 0-100>,
    "predicted_avg_watch_pct": <integer 0-100>,
    "drop_off_points": [
        {{"timestamp": "<string>", "severity": "<string>", "reason": "<string>", "fix": "<string>"}}
    ],
    "pacing_analysis": "<string>",
    "boredom_zones": ["<string>"],
    "re_edit_suggestions": [
        {{"action": "<string>", "timestamp": "<string>", "description": "<string>", "expected_impact": "<string>"}}
    ]
}}

Base EVERY score on actual video content. Include real timestamps.
"""
        return await self._analyze_single(video_path, prompt)

    async def viral_dna_only(self, video_path: str, niche: str, platform: str) -> Dict:
        prompt = f"""
Extract the Viral DNA from this {niche} video for {platform}.

Return this JSON:
{{
    "score": <integer 0-100>,
    "viral_potential": "<string: low/medium/high/very_high>",
    "archetype_match": "<string>",
    "structural_patterns": ["<string>"],
    "trend_velocity": "<string>",
    "platform_fit": {{"tiktok": <int>, "reels": <int>, "shorts": <int>}},
    "cross_platform_tips": ["<string>"],
    "niche_patterns_detected": ["<string>"]
}}

Analyze the actual video content. No generic responses.
"""
        return await self._analyze_single(video_path, prompt)

    async def algorithm_only(self, video_path: str, platform: str, niche: str, caption: str, hashtags: List[str]) -> Dict:
        prompt = f"""
Analyze algorithm optimization for this {niche} video on {platform}.
Current caption: {caption or 'None'}
Current hashtags: {', '.join(hashtags) if hashtags else 'None'}

Return this JSON:
{{
    "score": <integer 0-100>,
    "caption_rewrite": "<string>",
    "hashtag_strategy": {{
        "primary": ["<string>"],
        "trending": ["<string>"],
        "niche": ["<string>"]
    }},
    "posting_time": "<string>",
    "engagement_velocity_tips": ["<string>"],
    "algorithm_signals_present": ["<string>"],
    "algorithm_signals_missing": ["<string>"]
}}
"""
        return await self._analyze_single(video_path, prompt)

    async def competitive_only(self, video_path: str, niche: str, platform: str) -> Dict:
        prompt = f"""
Provide competitive intelligence for this {niche} video on {platform}.

Return this JSON:
{{
    "score": <integer 0-100>,
    "niche_positioning": "<string>",
    "gaps_vs_top_creators": ["<string>"],
    "differentiation_opportunities": ["<string>"],
    "content_strengths": ["<string>"]
}}

Analyze actual video content and compare to known viral patterns in {niche}.
"""
        return await self._analyze_single(video_path, prompt)
