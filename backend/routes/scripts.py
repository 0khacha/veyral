from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
import google.generativeai as genai

from backend.models.database import get_db, User, Video
from backend.dependencies.auth import get_current_user
from backend.config import settings

router = APIRouter(prefix="/scripts", tags=["AI Scripts"])

class ScriptRequest(BaseModel):
    niche: str
    topic: str
    platform: str = "tiktok"
    tone: str = "energetic"
    duration: int = 60

@router.post("/generate")
async def generate_script(
    request: ScriptRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate a viral video script using Gemini 1.5."""
    if not settings.GEMINI_API_KEY:
        raise HTTPException(status_code=503, detail="AI service not configured")
    
    # Check credits
    if current_user.ai_credits < 1:
        raise HTTPException(status_code=402, detail="Insufficient credits")

    # Updated model hierarchy for reliability
    models_to_try = [
        'gemini-2.5-flash',  # Primary
        'gemini-2.0-flash',  # Secondary
        'gemini-pro-latest', # High-quality fallback
        'gemini-1.5-flash'   # Legacy fallback
    ]

    last_error = None
    script_data = None

    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        prompt = f"""
        You are a viral short-form video scriptwriter for {request.platform}.
        Create a high-retention script for the niche "{request.niche}" about "{request.topic}".
        Duration: ~{request.duration} seconds.
        Tone: {request.tone}.

        Include:
        1. THREE variant Hooks (Visual + Verbal)
        2. Fast-paced body content with "Pattern Interrupt" suggestions
        3. A strong Call to Action (CTA)
        4. Estimated timing for each section

        Format the response in JSON:
        {{
            "title": "Script Title",
            "hooks": [
                {{"text": "Hook 1", "type": "Visual", "impact": "High"}},
                {{"text": "Hook 2", "type": "Question", "impact": "Medium"}}
            ],
            "body": [
                {{"time": "0:03-0:15", "text": "Content segment...", "action": "Visual movement/cut"}}
            ],
            "cta": "The final call to action",
            "pacing_tips": ["Tip 1", "Tip 2"]
        }}
        """

        for model_name in models_to_try:
            try:
                print(f"🔄 Attempting script generation with model: {model_name}")
                model = genai.GenerativeModel(model_name)
                
                response = model.generate_content(
                    prompt,
                    generation_config=genai.GenerationConfig(
                        temperature=0.7,
                        response_mime_type="application/json"
                    )
                )
                
                import json
                script_data = json.loads(response.text)
                print(f"✅ Success with model: {model_name}")
                break # Exit loop on success
                
            except Exception as e:
                print(f"❌ Model {model_name} failed: {str(e)}")
                last_error = e
                continue

        if not script_data:
            raise Exception(f"All models failed: {str(last_error)}")

        # Deduct credit
        current_user.ai_credits -= 1
        db.commit()
        
        return script_data
        
    except Exception as e:
        print(f"🛑 FINAL ERROR in script generation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Script generation failed: {str(e)}")
