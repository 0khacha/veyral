"""
AI Coach (Consultant) API Routes

Endpoints for the evolved AI Personal Growth Consultant.
Includes robust error handling for all AI interactions.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, List, Any
import logging
import traceback

from backend.models.database import get_db, User
from backend.models.ai_coach import AICoachMemory, AIChatMessage, StrategicRoadmap
from backend.services.consultant_engine import consultant_engine
from backend.dependencies.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai-coach", tags=["AI Coach Consultant"])


@router.post("/consult", response_model=Dict[str, Any])
async def consult_coach(
    message: Dict[str, str],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get strategic consulting from the AI Coach."""
    user_message = message.get("message")
    if not user_message:
        raise HTTPException(status_code=400, detail="Message is required")

    try:
        # Fetch recent history
        history = db.query(AIChatMessage).filter(
            AIChatMessage.user_id == current_user.id
        ).order_by(AIChatMessage.created_at.desc()).limit(10).all()
        
        # Format for engine
        formatted_history = [
            {"role": m.role, "content": m.content}
            for m in reversed(history)
        ]

        response = await consultant_engine.get_consultation(
            db, 
            current_user.id, 
            user_message, 
            formatted_history
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Consultation error for user {current_user.id}: {e}")
        logger.error(traceback.format_exc())
        
        # Return a graceful error response instead of 500
        return {
            "content": "I'm experiencing a temporary issue connecting to my AI engine. Please try again in a moment. If this persists, the AI service may be temporarily overloaded.",
            "memory_updated": False,
            "consultant_name": "Strategic Mentor",
            "error": True
        }


@router.get("/history", response_model=List[Dict[str, Any]])
def get_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get conversation history."""
    messages = db.query(AIChatMessage).filter(
        AIChatMessage.user_id == current_user.id
    ).order_by(AIChatMessage.created_at.asc()).all()
    
    return [
        {
            "id": m.id,
            "role": m.role,
            "content": m.content,
            "created_at": m.created_at.isoformat()
        }
        for m in messages
    ]


@router.delete("/history/clear", response_model=Dict[str, Any])
def clear_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Clear all chat messages for the current user."""
    try:
        db.query(AIChatMessage).filter(
            AIChatMessage.user_id == current_user.id
        ).delete()
        db.commit()
        return {"message": "Chat history cleared"}
    except Exception as e:
        db.rollback()
        logger.error(f"Error clearing chat history: {e}")
        raise HTTPException(status_code=500, detail="Failed to clear chat history")


@router.post("/script-repair", response_model=Dict[str, Any])
async def repair_script(
    data: Dict[str, str],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Rewrite a script based on creator DNA."""
    script = data.get("script")
    style = data.get("style", "viral")
    
    if not script:
        raise HTTPException(status_code=400, detail="Script is required")
    
    try:
        rewritten = await consultant_engine.generate_script_rewrite(db, current_user.id, script, style)
        return {"rewritten_script": rewritten}
    except Exception as e:
        logger.error(f"Script repair error: {e}")
        return {
            "rewritten_script": None,
            "error": f"Script repair temporarily unavailable: {str(e)}"
        }


@router.get("/roadmap", response_model=Dict[str, Any])
def get_active_roadmap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the active strategic roadmap."""
    roadmap = db.query(StrategicRoadmap).filter(
        StrategicRoadmap.user_id == current_user.id,
        StrategicRoadmap.status == "active"
    ).order_by(StrategicRoadmap.created_at.desc()).first()
    
    if not roadmap:
        return {"has_roadmap": False}
        
    return {
        "has_roadmap": True,
        "title": roadmap.title,
        "current_phase": roadmap.current_phase,
        "upcoming_phases": roadmap.upcoming_phases,
        "kpis": roadmap.kpis_to_track,
        "created_at": roadmap.created_at.isoformat()
    }


@router.post("/roadmap/generate", response_model=Dict[str, Any])
async def generate_new_roadmap(
    data: Dict[str, str],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate a new strategic roadmap."""
    goal = data.get("goal")
    if not goal:
        raise HTTPException(status_code=400, detail="Goal is required")
    
    try:
        roadmap = await consultant_engine.create_roadmap(db, current_user.id, goal)
        return {"message": "Roadmap generated", "roadmap_id": roadmap.id}
    except Exception as e:
        logger.error(f"Roadmap generation error: {e}")
        return {
            "message": "Roadmap generation failed",
            "error": f"AI service temporarily unavailable: {str(e)}"
        }


@router.get("/memory", response_model=Dict[str, Any])
def get_coach_memory(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get what the coach knows about you."""
    memory = db.query(AICoachMemory).filter(AICoachMemory.user_id == current_user.id).first()
    if not memory:
        return {"dna_status": "empty"}
        
    return {
        "dna_status": "established",
        "voice_profile": memory.voice_profile or {},
        "content_pillars": memory.content_pillars or [],
        "primary_goals": memory.primary_goals or [],
        "strengths": memory.creator_strengths or {},
        "total_interactions": memory.total_interactions or 0
    }


@router.delete("/memory/clear", response_model=Dict[str, Any])
def clear_coach_memory(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Clear the coach's memory (DNA) for the current user."""
    try:
        db.query(AICoachMemory).filter(
            AICoachMemory.user_id == current_user.id
        ).delete()
        db.commit()
        return {"message": "Coach memory/DNA cleared"}
    except Exception as e:
        db.rollback()
        logger.error(f"Error clearing coach memory: {e}")
        raise HTTPException(status_code=500, detail="Failed to clear coach memory")
