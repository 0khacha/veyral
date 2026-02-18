"""
Personal Growth Consultant Engine

Powers the evolved AI Coach with:
- Strategic memory
- DNA-based script rewriting
- Growth roadmap generation
- Personalized consulting
- Robust model fallback handling
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import google.generativeai as genai
from sqlalchemy.orm import Session

from backend.config import settings
from backend.models.database import User, Video, Analysis
from backend.models.ai_coach import AICoachMemory, AIChatMessage, StrategicRoadmap
from backend.models.creator_intelligence import CreatorIntelligence

logger = logging.getLogger(__name__)

# Configure Gemini safely
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)

# Model fallback chain
FALLBACK_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash", 
    "gemini-1.5-flash",
    "gemini-pro",
]


def _get_working_model():
    """Try each model in the fallback chain until one works."""
    if not settings.GEMINI_API_KEY:
        logger.warning("GEMINI_API_KEY not configured - AI Coach disabled")
        return None, None
    
    for model_name in FALLBACK_MODELS:
        try:
            model = genai.GenerativeModel(model_name)
            logger.info(f"✅ ConsultantEngine initialized with model: {model_name}")
            return model, model_name
        except Exception as e:
            logger.warning(f"Model {model_name} unavailable: {e}")
            continue
    
    logger.error("❌ No Gemini models available for ConsultantEngine")
    return None, None


class ConsultantEngine:
    """
    Personal Growth Consultant Engine
    
    Transforms the AI Coach from a chatbot into a strategic partner.
    Includes robust model fallback and error handling.
    """
    
    def __init__(self, model_name: str = None):
        self.model = None
        self.model_name = None
        self._initialized = False
    
    def _ensure_initialized(self):
        """Lazy initialization to avoid startup crashes."""
        if not self._initialized:
            self.model, self.model_name = _get_working_model()
            self._initialized = True
    
    async def _generate_with_fallback(self, prompt_or_chat, is_chat=False, user_message=None, history=None):
        """Generate content with model fallback on errors."""
        self._ensure_initialized()
        
        if not self.model:
            return "I'm currently unavailable. Please check your API configuration and try again."
        
        last_error = None
        for model_name in FALLBACK_MODELS:
            try:
                if model_name != self.model_name:
                    model = genai.GenerativeModel(model_name)
                else:
                    model = self.model
                
                if is_chat:
                    chat = model.start_chat(history=history or [])
                    response = await chat.send_message_async(user_message)
                else:
                    response = await model.generate_content_async(prompt_or_chat)
                
                # If we switched models, update for future calls
                if model_name != self.model_name:
                    self.model = model
                    self.model_name = model_name
                    logger.info(f"🔄 Switched to fallback model: {model_name}")
                
                return response.text
                
            except Exception as e:
                last_error = e
                logger.warning(f"Model {model_name} failed: {e}")
                continue
        
        error_msg = f"AI service temporarily unavailable: {last_error}"
        logger.error(error_msg)
        raise Exception(error_msg)

    async def get_consultation(
        self,
        db: Session,
        user_id: int,
        user_message: str,
        chat_history: List[Dict] = None
    ) -> Dict[str, Any]:
        """
        Get a strategic consultation response.
        """
        logger.info(f"🤵 Getting consultation for user {user_id}")
        
        # 1. Fetch Context
        memory = self._get_or_create_memory(db, user_id)
        intelligence = db.query(CreatorIntelligence).filter(CreatorIntelligence.user_id == user_id).first()
        
        # 2. Build DNA & Intelligence Summary for the Prompt
        dna_summary = self._build_dna_summary(memory)
        intel_summary = self._build_intelligence_summary(intelligence)
        
        # 3. Construct System Prompt
        system_prompt = f"""
        You are THE PERSONAL GROWTH CONSULTANT for a high-performance content creator. 
        Your goal is NOT just to answer questions, but to provide elite strategy that drives growth and revenue.

        CREATOR DNA:
        {dna_summary}

        CHANNEL INTELLIGENCE:
        {intel_summary}

        YOUR PERSONALITY: {memory.consultant_personality or "Strategic Mentor"}
        - High-level, strategic, and no-fluff.
        - Data-driven (use the intelligence provided).
        - Always look for the 'Strategy behind the Tactics'.
        - If a user asks for a script rewrite, use their specific voice profile.

        INSTRUCTIONS:
        1. Access the creator's history and intelligence.
        2. Identify strategic patterns in their request.
        3. Be extremely concise but high-value. Avoid fluff.
        4. Focus on 'Strategic ROI'—what action will move the needle most?
        5. If the user asks for a script rewrite, apply their voice profile and keep it snappy.
        6. If you identify a new learning about the creator (voice, goal, tone), prefix it with [MEMORY_UPDATE].
        """

        # 4. Save User Message Early (ensure persistence if AI fails)
        self._save_message(db, user_id, "user", user_message)

        # 5. Generate Response with fallbacks
        messages = chat_history or []
        
        # Convert history format for Gemini
        gemini_history = []
        for m in messages:
            role = "user" if m.get("role") == "user" else "model"
            content = m.get("content", m.get("parts", [""])[0] if isinstance(m.get("parts"), list) else "")
            gemini_history.append({
                "role": role,
                "parts": [content]
            })

        # Add system prompt as first message if history is empty
        if not gemini_history:
            gemini_history.append({
                "role": "user",
                "parts": [system_prompt + "\n\nHi, I'm ready for consultation."]
            })
            gemini_history.append({
                "role": "model",
                "parts": ["I'm your Personal Growth Consultant. I've reviewed your creator profile and I'm ready to help you level up. What's your focus today?"]
            })

        response_text = await self._generate_with_fallback(
            None, is_chat=True, user_message=user_message, history=gemini_history
        )

        # 6. Extract Memory Updates
        self._process_memory_updates(db, memory, response_text)
        
        # 7. Save Assistant Message
        self._save_message(db, user_id, "assistant", response_text)

        return {
            "content": response_text,
            "memory_updated": "[MEMORY_UPDATE]" in response_text,
            "consultant_name": memory.consultant_personality or "Strategic Mentor"
        }

    async def generate_script_rewrite(
        self,
        db: Session,
        user_id: int,
        original_script: str,
        style: str = "viral"
    ) -> str:
        """Rewrite a script based on creator DNA and viral patterns."""
        memory = self._get_or_create_memory(db, user_id)
        dna_summary = self._build_dna_summary(memory)
        
        prompt = f"""
        REWRITE THE FOLLOWING SCRIPT to be {style} and perfectly aligned with the Creator's DNA.

        CREATOR DNA:
        {dna_summary}

        ORIGINAL SCRIPT:
        {original_script}

        INSTRUCTIONS:
        - Maintain the creator's unique vocabulary and tone.
        - Fix pacing and hook structure.
        - Add 'Scroll Stop' markers where visual changes should happen.
        - Ensure 100% engagement velocity.
        """
        
        return await self._generate_with_fallback(prompt)

    async def create_roadmap(
        self,
        db: Session,
        user_id: int,
        goal: str
    ) -> StrategicRoadmap:
        """Generate a multi-phase strategic roadmap for a specific goal."""
        intelligence = db.query(CreatorIntelligence).filter(CreatorIntelligence.user_id == user_id).first()
        intel_summary = self._build_intelligence_summary(intelligence)
        
        prompt = f"""
        GENERATE A 3-PHASE STRATEGIC ROADMAP for the following goal: {goal}

        CHANNEL CONTEXT:
        {intel_summary}

        Return as JSON only:
        {{
            "title": "Roadmap Title",
            "current_phase": {{"name": "...", "goals": [...], "tasks": [...]}},
            "upcoming_phases": [{{"name": "...", "goals": [...], "tasks": [...]}}, {{"name": "...", "goals": [...], "tasks": [...]}}],
            "kpis": ["...", "..."]
        }}
        """
        
        response_text = await self._generate_with_fallback(prompt)
        
        # Clean potential markdown from JSON
        json_str = response_text.replace('```json', '').replace('```', '').strip()
        data = json.loads(json_str)
        
        roadmap = StrategicRoadmap(
            user_id=user_id,
            title=data['title'],
            status="active",
            current_phase=data['current_phase'],
            upcoming_phases=data['upcoming_phases'],
            kpis_to_track=data.get('kpis', [])
        )
        db.add(roadmap)
        db.commit()
        db.refresh(roadmap)
        
        return roadmap

    def _get_or_create_memory(self, db: Session, user_id: int) -> AICoachMemory:
        memory = db.query(AICoachMemory).filter(AICoachMemory.user_id == user_id).first()
        if not memory:
            memory = AICoachMemory(user_id=user_id, voice_profile={}, content_pillars=[], primary_goals=[])
            db.add(memory)
            db.commit()
            db.refresh(memory)
        return memory

    def _build_dna_summary(self, memory: AICoachMemory) -> str:
        if not memory: return "No DNA established yet."
        return f"""
        - Voice Profile: {json.dumps(memory.voice_profile or {})}
        - Content Pillars: {", ".join(memory.content_pillars or [])}
        - Primary Goals: {", ".join(memory.primary_goals or [])}
        - Known Strengths: {json.dumps(memory.creator_strengths or {})}
        """

    def _build_intelligence_summary(self, intel: CreatorIntelligence) -> str:
        if not intel: return "No intelligence data yet. This is a new creator."
        return f"""
        - Growth Velocity: {intel.growth_velocity}%
        - Health Score: {intel.health_score}
        - Best Posting Times: {json.dumps(intel.best_posting_days or {})}
        - Biggest Opportunity: {intel.biggest_opportunity}
        - Revenue Readiness: {intel.monetization_readiness}%
        """

    def _process_memory_updates(self, db: Session, memory: AICoachMemory, content: str):
        """Extract [MEMORY_UPDATE] markers and update DB."""
        if "[MEMORY_UPDATE]" not in content: return
        
        logger.info(f"🧠 Detected memory update for user {memory.user_id}")
        memory.total_interactions = (memory.total_interactions or 0) + 1
        db.commit()

    def _save_message(self, db: Session, user_id: int, role: str, content: str):
        msg = AIChatMessage(
            user_id=user_id,
            role=role,
            content=content,
            created_at=datetime.utcnow()
        )
        db.add(msg)
        db.commit()


# Singleton - lazy init prevents startup crashes
consultant_engine = ConsultantEngine()
