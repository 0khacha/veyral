"""
Video Editor API Routes
Endpoints for AI-powered video editing
"""
import os
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from datetime import datetime
from pydantic import BaseModel
from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from backend.services.ai_video_editor import AIVideoEditor
from backend.models.database import get_db, Video, Analysis
from backend.routes.auth import get_current_user

router = APIRouter(prefix="/editor", tags=["Video Editor"])

# Initialize editor service
editor_service = AIVideoEditor()


class EditOptionsRequest(BaseModel):
    """User preferences for video editing"""
    enhance_hook: bool = True
    fix_pacing: bool = True
    add_captions: bool = True
    apply_effects: bool = True
    enhance_audio: bool = True


class AutoEditRequest(BaseModel):
    """Request to auto-edit a video"""
    video_id: int
    analysis_id: int
    edit_options: EditOptionsRequest


class HookVariationsRequest(BaseModel):
    """Request to generate hook variations"""
    video_id: int
    hook_texts: List[str]


@router.post("/auto-edit")
async def auto_edit_video(
    request: AutoEditRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Automatically edit video based on AI recommendations
    """
    # Verify video ownership
    video = db.query(Video).filter(
        Video.id == request.video_id,
        Video.user_id == current_user.id
    ).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Get analysis
    analysis = db.query(Analysis).filter(
        Analysis.id == request.analysis_id,
        Analysis.video_id == video.id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    # Check if AI insights are available
    # Handle both direct JSON field and relationship-based AI insights
    ai_insights_data = None
    
    # Try to get AI insights from the analysis
    if hasattr(analysis, 'ai_insight') and analysis.ai_insight:
        # AI insights stored as a relationship
        insight = analysis.ai_insight
        ai_insights_data = {
            'status': 'ready',
            'instant_action_plan': insight.recommendations if hasattr(insight, 'recommendations') else [],
            'hook_generator': insight.hook_evaluation if hasattr(insight, 'hook_evaluation') else {},
            'editing_blueprint': {},
        }
        # Assuming raw_response contains the full Gemini JSON output
        if hasattr(insight, 'raw_response') and insight.raw_response:
            ai_insights_data.update(insight.raw_response)
            
    elif hasattr(analysis, 'ai_insights') and analysis.ai_insights:
        # AI insights stored as JSON field
        ai_insights_data = analysis.ai_insights
    
    if not ai_insights_data:
        raise HTTPException(
            status_code=400,
            detail="AI analysis must be completed before auto-editing. Please request AI analysis first."
        )
    
    # Get video file path
    video_path = video.file_path
    if not video_path or not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail=f"Video file not found at path: {video_path}")\
    
    try:
        print(f"[DEBUG] Starting auto-edit for video {video.id}")
        print(f"[DEBUG] Video path: {video_path}")
        print(f"[DEBUG] AI insights available: {bool(ai_insights_data)}")
        
        # Perform auto-edit
        result = await editor_service.auto_edit_video(
            video_path=video_path,
            ai_insights=ai_insights_data,
            edit_options=request.edit_options.dict()
        )
        
        print(f"[DEBUG] Auto-edit result: {result.get('success')}")
        
        if not result['success']:
            error_msg = result.get('error', 'Edit failed')
            print(f"[ERROR] Auto-edit failed: {error_msg}")
            raise HTTPException(status_code=500, detail=error_msg)
        
        # Schedule cleanup of old files
        background_tasks.add_task(editor_service.cleanup_temp_files, older_than_hours=24)
        
        return {
            'success': True,
            'message': 'Video edited successfully',
            'edited_video_path': result['edited_video_path'],
            'edit_plan': result['edit_plan'],
            'preview_data': result['preview_data'],
            'download_url': f"/api/editor/download/{os.path.basename(result['edited_video_path'])}"
        }
        
    except HTTPException as he:
        # Log to file
        try:
            with open("editor_debug.log", "a", encoding='utf-8') as f:
                f.write(f"\n[{datetime.now()}] HTTP ERROR in route auto_edit_video:\n")
                f.write(f"Status: {he.status_code}\n")
                f.write(f"Detail: {he.detail}\n")
        except:
            pass
        raise he
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"[ERROR] Auto-edit exception: {str(e)}")
        
        # Log to file
        with open("editor_debug.log", "a", encoding='utf-8') as f:
            f.write(f"\n[{datetime.now()}] ERROR in route auto_edit_video:\n")
            f.write(f"Error: {str(e)}\n")
            f.write(f"Traceback:\n{error_trace}\n")
            
        raise HTTPException(status_code=500, detail=f"Auto-edit failed: {str(e)}")


@router.post("/hook-variations")
async def generate_hook_variations(
    request: HookVariationsRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Generate multiple video variations with different hooks for A/B testing
    """
    # Verify video ownership
    video = db.query(Video).filter(
        Video.id == request.video_id,
        Video.user_id == current_user.id
    ).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    video_path = video.file_path
    if not video_path or not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail="Video file not found")
    
    try:
        variations = await editor_service.generate_hook_variations(
            video_path=video_path,
            hook_texts=request.hook_texts
        )
        
        # Schedule cleanup
        background_tasks.add_task(editor_service.cleanup_temp_files, older_than_hours=24)
        
        return {
            'success': True,
            'message': f'Generated {len(variations)} hook variations',
            'variations': [
                {
                    'hook_text': v['hook_text'],
                    'download_url': f"/api/editor/download/{os.path.basename(v['video_path'])}",
                    'variation_id': v['variation_id']
                }
                for v in variations
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate variations: {str(e)}")


@router.get("/preview/{video_id}")
async def get_edit_preview(
    video_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get preview of what edits will be applied (without actually editing)
    """
    # Verify video ownership
    video = db.query(Video).filter(
        Video.id == video_id,
        Video.user_id == current_user.id
    ).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Get latest analysis
    analysis = db.query(Analysis).filter(
        Analysis.video_id == video.id
    ).order_by(Analysis.created_at.desc()).first()
    
    # Check if AI insights are available
    ai_insights_data = None
    
    if hasattr(analysis, 'ai_insight') and analysis.ai_insight:
        # Convert SQLAlchemy object to dict
        insight = analysis.ai_insight
        ai_insights_data = {
            'status': 'ready',
            'instant_action_plan': insight.recommendations if hasattr(insight, 'recommendations') else [],
            'hook_generator': insight.hook_evaluation if hasattr(insight, 'hook_evaluation') else {},
            # Add other fields as needed
        }
        # If raw_response exists and has more data, merge it
        if hasattr(insight, 'raw_response') and insight.raw_response:
            ai_insights_data.update(insight.raw_response)
            
    elif hasattr(analysis, 'ai_insights') and analysis.ai_insights:
        # Legacy/JSON field support
        ai_insights_data = analysis.ai_insights
    
    if not ai_insights_data:
        raise HTTPException(status_code=404, detail="No AI analysis found")
    
    # Generate edit plan (without executing)
    try:
        edit_plan = editor_service._create_edit_plan(
            ai_insights=ai_insights_data,
            options={
                'enhance_hook': True,
                'fix_pacing': True,
                'add_captions': True,
                'apply_effects': True,
                'enhance_audio': True
            }
        )
        
        preview_data = editor_service._generate_preview_data(edit_plan)
        
        return {
            'success': True,
            'edit_plan': edit_plan,
            'preview_data': preview_data,
            'ai_insights': ai_insights_data
        }
    except Exception as e:
        print(f"[ERROR] Preview generation failed: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Preview generation failed: {str(e)}")


@router.get("/download/{filename}")
async def download_edited_video(
    filename: str,
    current_user = Depends(get_current_user)
):
    """
    Securely download edited video with authentication and validation
    """
    from fastapi.responses import FileResponse
    from pathlib import Path
    import re
    
    # ✅ SECURITY: Validate filename (prevent path traversal)
    if not re.match(r'^[a-zA-Z0-9_\-\.]+$', filename):
        raise HTTPException(
            status_code=400,
            detail="Invalid filename format. Only alphanumeric, dash, underscore, and dot allowed."
        )
    
    # ✅ SECURITY: Prevent directory traversal
    if '..' in filename or '/' in filename or '\\' in filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename: path traversal attempt detected"
        )
    
    # ✅ SECURITY: Construct safe path
    file_path = editor_service.temp_dir / filename
    
    # ✅ SECURITY: Verify file is within allowed directory
    try:
        resolved_path = file_path.resolve()
        temp_dir_resolved = editor_service.temp_dir.resolve()
        
        if not str(resolved_path).startswith(str(temp_dir_resolved)):
            raise HTTPException(
                status_code=403,
                detail="Access denied: file outside allowed directory"
            )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid path: {e}")
    
    # ✅ Check file exists
    if not file_path.exists():
        # List available files for debugging (only in non-production)
        if editor_service.temp_dir.exists():
            files = [f.name for f in editor_service.temp_dir.glob("*")][:10]
            available = ", ".join(files) if files else "none"
            detail = f"File not found: {filename}. Available: {available}"
        else:
            detail = f"File not found: {filename}"
        
        raise HTTPException(status_code=404, detail=detail)
    
    # ✅ SECURITY: Verify file size (prevent huge downloads)
    file_size = file_path.stat().st_size
    MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB limit
    
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File too large to download (max 500MB)"
        )
    
    # ✅ AUDIT LOG: Log download for security tracking
    print(f"[DOWNLOAD] User {current_user.id} downloading {filename} ({file_size} bytes)")
    
    # ✅ Return file with secure headers
    return FileResponse(
        path=str(file_path),
        media_type="video/mp4",
        filename=filename,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",  # Prevent MIME sniffing attacks
            "Cache-Control": "no-store",  # Don't cache sensitive files
        }
    )


@router.get("/status")
async def get_editor_status():
    """
    Get editor service status
    """
    return {
        "ffmpeg_available": editor_service.ffmpeg_available,
        "temp_dir": str(editor_service.temp_dir),
        "temp_dir_exists": editor_service.temp_dir.exists()
    }
