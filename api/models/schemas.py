"""
Pydantic Schemas for Request/Response Validation

Data validation and serialization schemas.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, EmailStr, Field


# User Schemas
class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: int
    created_at: datetime
    ai_credits: int
    ai_credits_used_total: int
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None


# Video Schemas
class VideoBase(BaseModel):
    filename: str


class VideoCreate(VideoBase):
    file_size: int
    duration: Optional[float] = None


class VideoResponse(VideoBase):
    id: int
    user_id: int
    file_path: str
    file_size: Optional[int] = None
    duration: Optional[float]
    status: str
    error_message: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class VideoListResponse(BaseModel):
    videos: List[VideoResponse]
    total: int


# Analysis Schemas
class AnalysisResponse(BaseModel):
    id: int
    video_id: int
    overall_score: float
    hook_score: float
    pacing_score: float
    caption_score: float
    
    # Enhanced scores
    audio_score: Optional[float] = None
    emotion_score: Optional[float] = None
    trend_alignment_score: Optional[float] = None
    
    # Predictions
    viral_prediction: Optional[str] = "Unknown"
    confidence_score: Optional[int] = None
    predicted_view_range: Optional[str] = None
    
    # Recommendations as structured objects
    recommendations: Optional[List[Dict[str, Any]]] = []
    analysis_metadata: Optional[Dict[str, Any]] = {}
    
    # AI insights flags
    ai_insights_requested: Optional[bool] = None
    ai_insights_ready: Optional[bool] = None
    
    created_at: datetime
    
    class Config:
        from_attributes = True


class VideoWithAnalysis(VideoResponse):
    analysis: Optional[AnalysisResponse] = None


# Error Schemas
class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None
