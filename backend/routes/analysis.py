from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from backend.models.database import get_db, User, Analysis, AIInsight
from backend.dependencies.auth import get_current_user
from backend.services.viral_intelligence import ViralIntelligence
from backend.services.gemini_service import GeminiAnalyzer
from backend.services.transcription_service import transcription_service
from typing import Dict, Any
import json
from pydantic import BaseModel
import asyncio
import os

router = APIRouter(prefix="/analysis", tags=["Analysis"])

class AIChatRequest(BaseModel):
    question: str

@router.post("/{analysis_id}/request-ai")
async def request_ai_analysis(
    analysis_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Request AI-powered analysis (uses 1 credit)"""
    
    print(f"📨 REQUEST AI ANALYSIS - Analysis ID: {analysis_id}")
    
    # Reset monthly credits if needed
    current_user.reset_monthly_credits()
    
    # Check credits
    if current_user.ai_credits <= 0:
        print(f"No credits for user {current_user.id}")
        raise HTTPException(
            status_code=402,
            detail={
                "error": "No AI credits remaining",
                "credits_remaining": 0,
                "reset_date": "Credits reset on the 1st of each month",
                "tip": "Share your viral videos to earn bonus credits!"
            }
        )
    
    # Get analysis
    analysis = db.query(Analysis).filter_by(id=analysis_id).first()
    # Also check ownership via video
    if not analysis or analysis.video.user_id != current_user.id:
        print(f"Analysis not found or unauthorized - ID: {analysis_id}")
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    # Check if already requested
    existing_insight = db.query(AIInsight).filter_by(analysis_id=analysis_id).first()
    if existing_insight and not existing_insight.raw_response.get('error'):
        # Already has successful result
        print(f"AI analysis already completed for {analysis_id}")
        return {
            "message": "AI analysis already completed",
            "insight_id": existing_insight.id,
            "status": "ready"
        }
    elif existing_insight and existing_insight.raw_response.get('error'):
        # Has error - allow retry
        print(f"♻️ Previous analysis failed, allowing retry for {analysis_id}")
    
    # Check if currently processing
    if analysis.ai_insights_requested and not analysis.ai_insights_ready:
        # Already processing
        print(f"⏳ Analysis already processing for {analysis_id}")
        return {
            "message": "AI analysis already in progress",
            "status": "processing"
        }
    
    # Mark as requested - AND reset ready flag to prevent race conditions during retry
    analysis.ai_insights_requested = True
    analysis.ai_insights_ready = False  # Critical: Clear ready flag so polling doesn't expect results while we process
    db.commit()
    print(f" Marked analysis as requested: {analysis_id}")
    
    # RUN SYNCHRONOUSLY instead of background task (fixes Docker/PostgreSQL issue)
    print(f" Running AI analysis SYNCHRONOUSLY for {analysis_id}")
    try:
        await run_ai_analysis_background(analysis_id, analysis.video.file_path, current_user.id)
        print(f"AI analysis completed for {analysis_id}")
        return {
            "message": "AI analysis completed",
            "status": "ready"
        }
    except Exception as e:
        print(f"AI analysis failed: {e}")
        return {
            "message": "AI analysis failed",
            "error": str(e),
            "status": "error"
        }

def run_ai_analysis_sync_wrapper(analysis_id: int, video_path: str, user_id: int):
    """Wrapper to run async task from sync background task context"""
    import asyncio
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(run_ai_analysis_background(analysis_id, video_path, user_id))
    except Exception as e:
        print(f"Error in sync wrapper: {e}")
        import traceback
        print(traceback.format_exc())
    finally:
        loop.close()

async def run_ai_analysis_background(analysis_id: int, video_path: str, user_id: int):
    """
    Background task to run AI analysis with proper status tracking and error handling.
    """
    
    # create new session
    from backend.models.database import SessionLocal
    db = SessionLocal()
    print(f" STARTING AI ANALYSIS for Analysis ID: {analysis_id}")
    
    try:
        analysis = db.query(Analysis).filter_by(id=analysis_id).first()
        user = db.query(User).filter_by(id=user_id).first()
        
        if not analysis:
            print(f"Analysis {analysis_id} not found")
            return
        
        # Mark analysis status as processing
        analysis.video.status = "analyzing_ai"
        db.commit()
        print(f"📊 Updated analysis status to: analyzing_ai")

        # TRANSCRIPTION: If transcript is missing, try to generate it now
        if not analysis.transcript:
            print(f"📝 Transcript missing, attempting generation during deep analysis...")
            try:
                transcript, confidence = transcription_service.transcribe_video(video_path)
                if transcript:
                    analysis.transcript = transcript
                    analysis.transcript_confidence = confidence
                    db.commit()
                    print(f"✅ Auto-transcription successful ({len(transcript)} chars)")
            except Exception as stt_e:
                print(f"⚠️ Auto-transcription failed: {stt_e}")
        
        # Get viral benchmarks
        intelligence = ViralIntelligence(db)
        metadata = analysis.analysis_metadata or {}
        category = metadata.get('category', 'general')
        
        viral_benchmarks = intelligence.get_benchmarks(category)
        
        if not viral_benchmarks:
            viral_benchmarks = intelligence.get_benchmarks('general')  # Fallback

        # CLEANUP: Delete any existing "error" insights before starting new one
        try:
            old_insight = db.query(AIInsight).filter_by(analysis_id=analysis_id).first()
            if old_insight:
                print(f"Deleting stale AIInsight record {old_insight.id} before retry")
                db.delete(old_insight)
                db.commit()
        except Exception as e:
            print(f"Cleanup warning: {e}")
            db.rollback()
            
        # Cold start: If still no benchmarks (empty DB), use defaults
        if not viral_benchmarks:
            viral_benchmarks = {
                'avg_cuts_per_sec': 0.5,
                'face_in_hook_pct': 50,
                'optimal_duration': 15,
                'top_hook_types': [],
                'total_videos_analyzed': 0
            }
        
        # Get user metrics - Flatten nested structure
        user_metrics = {}
        
        # 1. Start with base metadata (often nested under technical_analysis or video_metadata)
        if metadata.get('video_metadata'):
            user_metrics.update(metadata.get('video_metadata'))
        elif metadata.get('technical_analysis', {}).get('combined_metrics'):
             user_metrics.update(metadata.get('technical_analysis', {}).get('combined_metrics'))
        else:
            # Fallback to copy entire metadata if flat
            user_metrics.update(metadata)
            
        # 2. ENFORCE correct data from database record (Source of Truth)
        if analysis.video.duration and analysis.video.duration > 0:
            user_metrics['duration'] = float(analysis.video.duration)
            
        # 3. Ensure category is set
        user_metrics['category'] = category
        
        print(f"📊 Analyzing metrics: Duration={user_metrics.get('duration')}s, CPS={user_metrics.get('cuts_per_second')}")
        
        # Run Gemini analysis with timeout
        print(f"🤖 Starting Gemini analysis (with 150s timeout)...")
        gemini = GeminiAnalyzer()
        
        # Wrap with timeout to prevent hanging
        try:
            result = await asyncio.wait_for(
                gemini.analyze_video_semantically(
                    video_path=video_path,
                    user_metrics=user_metrics,
                    viral_benchmarks=viral_benchmarks
                ),
                timeout=150  # 2.5 minute absolute max
            )
        except asyncio.TimeoutError:
            raise Exception("AI analysis exceeded maximum timeout (150 seconds). The Gemini API may be overloaded.")
        except Exception as e:
            raise Exception(f"Gemini analysis failed: {str(e)}")
        
        # Check for errors in result
        if result.get('error'):
            raise Exception(f"AI Analysis error: {result['error']}")
        
        print(f"Gemini analysis completed")
        
        # Save to database
        ai_insight = AIInsight(
            analysis_id=analysis_id,
            model_used='gemini-2.5-flash',
            semantic_analysis=result.get('semantic_analysis', ''),
            hook_evaluation=result.get('hook_evaluation', {}),
            recommendations=result.get('ai_recommendations', []),
            content_quality_score=result.get('content_quality_score', 0),
            trend_alignment=result.get('trend_alignment', ''),
            raw_response=result
        )
        
        db.add(ai_insight)
        db.flush()  # Flush to ensure ID is generated
        print(f" AIInsight record created with ID: {ai_insight.id}")
        
        # CRITICAL: Set these flags BEFORE committing
        analysis.ai_insights_ready = True
        analysis.ai_insights_requested = False  # Clear the processing flag
        analysis.video.status = "completed"  # Mark as complete
        
        # KEY FIX: Propagate AI scores to main Analysis record
        # This ensures the UI displays the AI's intelligent scores instead of just the initial technical 0s
        try:
            # Propagate detailed viral readiness scores
            vrs = result.get('viral_readiness_score', {})
            viral_dna = result.get('viral_dna', {})
            
            if vrs.get('total_score') is not None:
                analysis.overall_score = float(vrs.get('total_score'))
            elif result.get('content_quality_score') is not None:
                 analysis.overall_score = float(result.get('content_quality_score'))

            if vrs.get('hook') is not None:
                analysis.hook_score = float(vrs.get('hook'))
            elif result.get('hook_evaluation', {}).get('score') is not None:
                analysis.hook_score = float(result.get('hook_evaluation', {}).get('score'))
                
            if vrs.get('retention') is not None:
                analysis.pacing_score = float(vrs.get('retention'))
            elif result.get('storytelling_score') is not None:
                analysis.pacing_score = float(result.get('storytelling_score'))

            # Map Viral Prediction text
            if viral_dna.get('viral_potential'):
                analysis.viral_prediction = viral_dna.get('viral_potential').replace('_', ' ').capitalize()
            elif result.get('viral_potential'):
                analysis.viral_prediction = str(result.get('viral_potential')).capitalize()

            if vrs.get('engagement') is not None:
                analysis.caption_score = float(vrs.get('engagement'))
            
            # Additional VEYRAL Intelligence Metrics
            if vrs.get('shareability') is not None:
                analysis.audio_score = float(vrs.get('shareability'))
            
            # Map Viral DNA to Trend Alignment
            if viral_dna.get('score'):
                analysis.trend_alignment_score = float(viral_dna.get('score'))
            elif vrs.get('total_score'):
                # Fallback to overall score if specific trend score missing
                analysis.trend_alignment_score = float(vrs.get('total_score')) * 0.9

            # Propagate Repair Suggestions
            retention = result.get('retention_engineering', {})
            if retention.get('re_edit_suggestions'):
                print(f"✅ Propagating {len(retention['re_edit_suggestions'])} repair suggestions")
                analysis.re_edit_suggestions = retention['re_edit_suggestions']

            print(f"Propagated VEYRAL scores: Overall={analysis.overall_score}, Hook={analysis.hook_score}, Trend={analysis.trend_alignment_score}, Audio={analysis.audio_score}")
        except Exception as prop_e:
            print(f"Failed to propagate scores: {prop_e} (continuing anyway)")

        # SUCCESS: Deduct credit only after successful completion
        if user:
            user.ai_credits -= 1
            user.ai_credits_used_total = (user.ai_credits_used_total or 0) + 1
            print(f"💳 Deducted 1 credit. Remaining: {user.ai_credits}")
        
        # COMMIT EVERYTHING IN ONE TRANSACTION
        try:
            db.commit()
            print(f"Database commit successful")
            print(f"AIInsight ID: {ai_insight.id}")
            print(f"Analysis ready flag: {analysis.ai_insights_ready}")
            print(f"Video status: {analysis.video.status}")
            
            # DETACH objects from session to prevent rollback
            db.expunge(ai_insight)
            db.expunge(analysis)
            db.expunge(analysis.video)
            if user:
                db.expunge(user)
                
        except Exception as commit_error:
            print(f"Commit failed: {commit_error}")
            db.rollback()
            raise
        
        print(f"AI analysis completed successfully for analysis {analysis_id}")
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        error_message = str(e)
        
        print(f"AI analysis failed for analysis {analysis_id}")
        print(f"Error: {error_message}")
        print(f"Traceback:\n{error_details}")
        
        # Save error state with helpful message
        try:
            if analysis:
                # Check if there's already an insight record
                existing_insight = db.query(AIInsight).filter_by(analysis_id=analysis_id).first()
                
                if existing_insight:
                    # Update existing record with error
                    existing_insight.semantic_analysis = f"Analysis failed: {error_message}"
                    existing_insight.raw_response = {'error': error_message, 'details': error_details}
                else:
                    # Create new error record
                    error_insight = AIInsight(
                        analysis_id=analysis_id,
                        model_used='gemini-2.5-flash',
                        semantic_analysis=f"Analysis failed: {error_message}",
                        hook_evaluation={},
                        recommendations=[],
                        content_quality_score=0,
                        trend_alignment='',
                        raw_response={'error': error_message, 'details': error_details}
                    )
                    db.add(error_insight)
                
                analysis.ai_insights_ready = False
                analysis.ai_insights_requested = False  # Allow retry
                analysis.video.status = "failed"  # Mark as failed
                db.commit()
                print(f" Saved error state for analysis {analysis_id}")
        except Exception as db_error:
            print(f"Failed to update analysis state: {db_error}")
            import traceback
            print(traceback.format_exc())
    
    finally:
        try:
            # Close without rollback - objects already detached
            db.close()
            print(f"Database session closed for analysis {analysis_id}")
        except Exception as close_error:
            print(f"Error closing database session: {close_error}")

@router.get("/{analysis_id}")
async def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get analysis results with viral intelligence and AI insights"""
    
    analysis = db.query(Analysis).filter_by(id=analysis_id).first()
    
    if not analysis or analysis.video.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    response = {
        'id': analysis.id,
        'status': analysis.video.status,
        'overall_score': analysis.overall_score,
        'hook_score': analysis.hook_score,
        'pacing_score': analysis.pacing_score,
        'caption_score': analysis.caption_score,
        'viral_prediction': analysis.viral_prediction,
        'recommendations': analysis.recommendations or [],
        'transcript': analysis.transcript,
        'transcript_confidence': analysis.transcript_confidence,
        'transcript_data': analysis.transcript_data,
        're_edit_suggestions': analysis.re_edit_suggestions or [],
        'analysis_metadata': analysis.analysis_metadata or {},
        'created_at': analysis.created_at.isoformat()
    }
    
    # Add details
    # Using analysis_metadata as the source of detailed results
    response['detailed_results'] = analysis.analysis_metadata or {}
    
    # Add viral intelligence comparison
    intelligence = ViralIntelligence(db)
    category = response['detailed_results'].get('category', 'general')
    
    viral_comparison = intelligence.compare_to_viral(
        user_metrics=response['detailed_results'],
        category=category
    )
    
    response['viral_intelligence'] = viral_comparison
    
    # Add AI insights if available
    # RELIABILITY FIX: Trust the existence of the AIInsight record as the source of truth.
    # Ignore ai_insights_ready flag to prevent "results not saved" race conditions.
    
    ai_insight = db.query(AIInsight).filter_by(analysis_id=analysis_id).first()
    
    if ai_insight:
        # Insight exists (Success or Error)
        if ai_insight.raw_response and ai_insight.raw_response.get('error'):
             response['ai_insights'] = {
                'status': 'error',
                'error_message': ai_insight.raw_response.get('error', 'Unknown error'),
                'details': ai_insight.raw_response.get('details', '')
            }
        else:
             response['ai_insights'] = {
                'status': 'ready',
                'semantic_analysis': ai_insight.semantic_analysis,
                'hook_evaluation': ai_insight.hook_evaluation,
                'storytelling_score': ai_insight.raw_response.get('storytelling_score', 0) if ai_insight.raw_response else 0,
                'emotional_impact': ai_insight.raw_response.get('emotional_impact', '') if ai_insight.raw_response else '',
                'recommendations': ai_insight.recommendations,
                'content_quality_score': ai_insight.content_quality_score,
                'trend_alignment': ai_insight.trend_alignment,
                'viral_potential': ai_insight.raw_response.get('viral_potential', 'unknown') if ai_insight.raw_response else 'unknown',
                'raw_response': ai_insight.raw_response  # CRITICAL: Include full response for actionable intelligence
            }

            
    elif analysis.ai_insights_requested:
        # Check if genuinely processing (video status should be 'analyzing_ai')
        if analysis.video.status == 'analyzing_ai':
            # Processing (Requested and currently running)
            response['ai_insights'] = {
                'status': 'processing',
                'message': 'AI analysis in progress. Please wait...'
            }
        else:
             # Zombie state: Requested=True but video status is 'completed'/'pending'
             # This means the background task failed/crashed before saving results
             # Recover by showing 'available' so user can retry
             print(f"Recovering from stuck state for analysis {analysis_id}")
             response['ai_insights'] = {
                'status': 'available',
                'credits_remaining': current_user.ai_credits, 
                'error': 'Previous analysis interrupted. Please try again.'
             }
        
    else:
        # Available (Not requested, no result)
        response['ai_insights'] = {
            'status': 'available',
            'credits_remaining': current_user.ai_credits
        }
    
    return response

@router.post("/{analysis_id}/ai-chat")
async def ai_chat(
    analysis_id: int,
    request: AIChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Chat with the AI coach about the video"""
    
    analysis = db.query(Analysis).filter_by(id=analysis_id).first()
    if not analysis or analysis.video.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Analysis not found")
        
    ai_insight = db.query(AIInsight).filter_by(analysis_id=analysis_id).first()
    if not ai_insight:
        raise HTTPException(status_code=400, detail="Run AI analysis first")
        
    gemini = GeminiAnalyzer()
    
    # Assuming we get the previous analysis from the insight record
    previous_analysis_json = ai_insight.raw_response or {}
    
    answer = await gemini.get_coaching_chat(
        video_path=analysis.video.file_path,
        user_question=request.question,
        previous_analysis=previous_analysis_json
    )
    
    return {"answer": answer}


@router.post("/{analysis_id}/transcribe")
async def transcribe_video(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Manually trigger transcription for a video"""
    analysis = db.query(Analysis).filter_by(id=analysis_id).first()
    if not analysis or analysis.video.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Analysis not found")
        
    video_path = analysis.video.file_path
    if not video_path or not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail="Video file not found")
        
    try:
        print(f"📝 Manually triggering transcription for analysis {analysis_id}")
        # Run in thread since it might be slow
        transcript, confidence, transcript_data = await asyncio.to_thread(
            transcription_service.transcribe_video, 
            video_path
        )
        
        if transcript:
            analysis.transcript = transcript
            analysis.transcript_confidence = confidence
            analysis.transcript_data = transcript_data
            db.commit()
            return {
                "status": "success",
                "transcript": transcript,
                "confidence": confidence,
                "transcript_data": transcript_data
            }
        else:
            raise Exception("Transcription returned empty result")
            
    except Exception as e:
        print(f"❌ Manual transcription failed: {e}")
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")
