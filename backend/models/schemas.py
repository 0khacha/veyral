"""
Pydantic Schemas

Data validation and serialization schemas for the API.
"""

from typing import Optional, List, Dict, Any, Union
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


# --- USER SCHEMAS ---

class UserBase(BaseModel):
    email: EmailStr
    
class UserCreate(UserBase):
    password: str
    full_name: Optional[str] = None
    gender: Optional[str] = "neutral"

class UserLogin(UserBase):
    email: str
    password: str

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    gender: Optional[str] = None
    password: Optional[str] = None  # To update password

class UserResponse(UserBase):
    id: int
    full_name: Optional[str] = None
    gender: Optional[str] = None
    created_at: datetime
    ai_credits: int
    
    class Config:
        from_attributes = True

# --- TOKEN SCHEMAS ---

class Token(BaseModel):
    access_token: str
    token_type: str
    refresh_token: str

class TokenData(BaseModel):
    user_id: Optional[str] = None
    
# --- REFRESH TOKEN SCHEMAS ---
class RefreshToken(BaseModel):
    refresh_token: str


# --- VIDEO SCHEMAS ---

class VideoBase(BaseModel):
    filename: str

class VideoCreate(VideoBase):
    pass
    
# ANALYSIS SCHEMA
class AnalysisResponse(BaseModel):
    id: int
    video_id: int
    overall_score: Optional[float] = None
    hook_score: Optional[float] = None
    pacing_score: Optional[float] = None
    caption_score: Optional[float] = None
    viral_prediction: Optional[str] = None
    
    # Recommendations as structured objects
    recommendations: Optional[List[Union[Dict[str, Any], str]]] = []
    analysis_metadata: Optional[Dict[str, Any]] = {}
    
    # Enhanced scores
    audio_score: Optional[float] = None
    emotion_score: Optional[float] = None
    trend_alignment_score: Optional[float] = None
    
    # Predictions
    confidence_score: Optional[int] = 0
    predicted_view_range: Optional[str] = None
    re_edit_suggestions: Optional[List[Dict[str, Any]]] = None
    
    created_at: datetime
    
    # Transcription fields
    transcript: Optional[str] = None
    transcript_confidence: Optional[float] = None
    
    class Config:
        from_attributes = True


# VIDEO RESPONSES
class VideoResponse(VideoBase):
    id: int
    user_id: int
    status: str
    file_path: str
    file_size: Optional[int] = None
    duration: Optional[float] = None
    created_at: datetime
    error_message: Optional[str] = None
    
    # Include basic analysis info if available
    viral_score: Optional[float] = Field(default=None, alias="overall_score")
    
    class Config:
        from_attributes = True

class VideoWithAnalysis(VideoResponse):
    analysis: Optional[AnalysisResponse] = None

class VideoListResponse(BaseModel):
    videos: List[VideoWithAnalysis]
    total: int
    page: int
    page_size: int

# --- AI INSIGHT SCHEMAS ---

class AIInsightResponse(BaseModel):
    id: int
    analysis_id: int
    semantic_analysis: Optional[str] = None
    hook_evaluation: Optional[Dict[str, Any]] = None
    recommendations: Optional[List[Dict[str, Any]]] = None
    
    raw_response: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
