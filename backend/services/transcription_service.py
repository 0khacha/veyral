"""
Transcription Service

Free video-to-text transcription using OpenAI Whisper API or AssemblyAI.
Automatically generates transcripts for uploaded videos.
"""

import logging
import os
import requests
from pathlib import Path
from typing import Optional, Tuple
import google.generativeai as genai
import time
from backend.config import settings

logger = logging.getLogger(__name__)


class TranscriptionService:
    """
    Video transcription service using free/affordable APIs.
    
    Priority order:
    1. OpenAI Whisper API (if API key available)
    2. AssemblyAI (if API key available)
    3. Local Whisper (fallback, requires whisper package)
    """
    
    def __init__(self):
        self.openai_key = os.getenv('OPENAI_API_KEY')
        self.assemblyai_key = os.getenv('ASSEMBLYAI_API_KEY')
        self.gemini_key = settings.GEMINI_API_KEY
        
        if self.gemini_key:
            genai.configure(api_key=self.gemini_key)
        
    def transcribe_video(self, video_path: str) -> Tuple[Optional[str], Optional[float], Optional[list]]:
        """
        Transcribe video to text.
        
        Args:
            video_path: Path to video file
            
        Returns:
            Tuple of (transcript_text, confidence_score, list_of_segments)
        """
        try:
            # Try Gemini first (Fast, Free/Cheap, Multimodal)
            if self.gemini_key:
                transcript, score, data = self._transcribe_with_gemini(video_path)
                if transcript:
                    return transcript, score, data

            # Try OpenAI Whisper first (most accurate, affordable)
            if self.openai_key:
                return self._transcribe_with_openai(video_path)
            
            # Try AssemblyAI (free tier available)
            elif self.assemblyai_key:
                return self._transcribe_with_assemblyai(video_path)
            
            # Fallback to local Whisper (free but slower)
            else:
                return self._transcribe_with_local_whisper(video_path)
                
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return None, None, None
    
    def _transcribe_with_gemini(self, video_path: str) -> Tuple[Optional[str], Optional[float], Optional[list]]:
        """Transcribe using Gemini 1.5 Flash."""
        video_file = None
        try:
            logger.info("📤 Uploading video to Gemini for transcription...")
            video_file = genai.upload_file(path=video_path)
            
            # Wait for processing
            start_time = time.time()
            while video_file.state.name == "PROCESSING":
                if time.time() - start_time > 60:
                    raise Exception("Video processing timeout")
                time.sleep(2)
                video_file = genai.get_file(video_file.name)
            
            if video_file.state.name == "FAILED":
                raise Exception("Video processing failed")
                
            logger.info("✅ Video processed, generating transcript...")
            
            # Use gemini-1.5-flash-latest for v1beta compatibility
            model = genai.GenerativeModel('gemini-1.5-flash-latest')
            prompt = """
            Generate a verbatim transcript of the audio in this video with timing. 
            Output the result as a JSON array of objects, each with 'start' (float seconds), 'end' (float seconds), and 'text' (string) fields.
            Ensure every word is captured. 
            Output ONLY the valid JSON array, no other commentary or markdown formatting.
            """
            
            response = model.generate_content(
                [video_file, prompt],
                request_options={"timeout": 120}
            )
            
            # Clean up the response text if it has markdown code blocks
            text_response = response.text.strip()
            if text_response.startswith("```json"):
                text_response = text_response[7:-3].strip()
            elif text_response.startswith("```"):
                text_response = text_response[3:-3].strip()

            import json
            try:
                data = json.loads(text_response)
                full_text = " ".join([segment.get('text', '') for segment in data])
                return full_text, 0.95, data
            except:
                # Fallback if AI didn't follow JSON format perfectly
                return response.text, 0.90, None
            
        except Exception as e:
            logger.error(f"Gemini transcription failed: {e}")
            return None, None, None
        finally:
            if video_file:
                try:
                    genai.delete_file(video_file.name)
                except:
                    pass
    
    def _transcribe_with_openai(self, video_path: str) -> Tuple[Optional[str], Optional[float], Optional[list]]:
        """Transcribe using OpenAI Whisper API."""
        try:
            import openai
            
            client = openai.OpenAI(api_key=self.openai_key)
            
            # Extract audio from video first (Whisper needs audio file)
            audio_path = self._extract_audio(video_path)
            if not audio_path:
                raise Exception("Failed to extract audio from video")
            
            try:
                with open(audio_path, "rb") as audio_file:
                    response = client.audio.transcriptions.create(
                        model="whisper-1",
                        file=audio_file,
                        response_format="verbose_json"
                    )
                
                # OpenAI doesn't provide confidence, estimate as high
                confidence = 0.95
                
                # Extract segments
                segments = []
                if hasattr(response, 'segments'):
                    for s in response.segments:
                        segments.append({
                            'start': s.get('start'),
                            'end': s.get('end'),
                            'text': s.get('text', '').strip()
                        })
                
                logger.info(f"✅ OpenAI Whisper transcription successful")
                return response.text, confidence, segments
                
            finally:
                # Clean up temporary audio file
                if os.path.exists(audio_path):
                    os.remove(audio_path)
                    
        except Exception as e:
            logger.error(f"OpenAI transcription failed: {e}")
            return None, None, None
    
    def _transcribe_with_assemblyai(self, video_path: str) -> Tuple[Optional[str], Optional[float], Optional[list]]:
        """Transcribe using AssemblyAI."""
        try:
            # Upload file
            headers = {"authorization": self.assemblyai_key}
            
            with open(video_path, "rb") as f:
                response = requests.post(
                    "https://api.assemblyai.com/v2/upload",
                    headers=headers,
                    data=f
                )
            
            # Check if upload was successful
            if response.status_code != 200:
                raise Exception(f"Upload failed with status {response.status_code}: {response.text}")
            
            upload_data = response.json()
            if "upload_url" not in upload_data:
                raise Exception(f"Upload response missing 'upload_url': {upload_data}")
            
            upload_url = upload_data["upload_url"]
            
            # Request transcription
            response = requests.post(
                "https://api.assemblyai.com/v2/transcript",
                headers=headers,
                json={
                    "audio_url": upload_url,
                    "speech_models": ["universal-2"]  # Use newest plural parameter
                }
            )
            
            # Check if transcription request was successful
            if response.status_code != 200:
                raise Exception(f"Transcription request failed with status {response.status_code}: {response.text}")
            
            transcript_data = response.json()
            if "id" not in transcript_data:
                raise Exception(f"Transcription response missing 'id': {transcript_data}")
            
            transcript_id = transcript_data["id"]
            
            # Poll for completion
            import time
            while True:
                response = requests.get(
                    f"https://api.assemblyai.com/v2/transcript/{transcript_id}",
                    headers=headers
                )
                
                result = response.json()
                status = result.get("status")
                
                if status == "completed":
                    confidence = result.get("confidence", 0.9)
                    
                    # Map word-level timestamps to segments (AssemblyAI returns ms, convert to s)
                    raw_words = result.get("words", [])
                    segments = []
                    
                    # Group words into small captions (max 5 words or 2 seconds)
                    current_segment_words = []
                    if raw_words:
                        segment_start_time_ms = raw_words[0]['start']
                        for i, word in enumerate(raw_words):
                            current_segment_words.append(word['text'])
                            
                            # Check if current segment is too long or if there's a significant pause
                            # Max 5 words or if the gap to the next word is > 0.5s
                            is_last_word = (i == len(raw_words) - 1)
                            next_word_start_ms = raw_words[i+1]['start'] if not is_last_word else word['end']
                            
                            if len(current_segment_words) >= 5 or (next_word_start_ms - word['end']) > 500 or is_last_word:
                                segments.append({
                                    'start': segment_start_time_ms / 1000.0,
                                    'end': word['end'] / 1000.0,
                                    'text': " ".join(current_segment_words)
                                })
                                current_segment_words = []
                                if not is_last_word:
                                    segment_start_time_ms = next_word_start_ms

                    logger.info(f"✅ AssemblyAI transcription successful")
                    return result["text"], confidence, segments
                    
                elif status == "error":
                    raise Exception(f"AssemblyAI error: {result.get('error')}")
                
                time.sleep(3)
                
        except Exception as e:
            logger.error(f"AssemblyAI transcription failed: {e}")
            return None, None, None
    
    def _transcribe_with_local_whisper(self, video_path: str) -> Tuple[Optional[str], Optional[float], Optional[list]]:
        """Transcribe using local Whisper model (fallback)."""
        try:
            import whisper
            
            logger.info("Using local Whisper model (this may take a while)...")
            
            # Load model (base is good balance of speed/accuracy)
            model = whisper.load_model("base")
            
            # Transcribe
            result = model.transcribe(video_path)
            
            # Extract confidence and segments
            confidence = 0.8
            segments = []
            
            if result.get("segments"):
                avg_no_speech = sum(s.get("no_speech_prob", 0.1) for s in result["segments"]) / len(result["segments"])
                confidence = 1.0 - avg_no_speech
                
                for s in result["segments"]:
                    segments.append({
                        'start': s.get('start'),
                        'end': s.get('end'),
                        'text': s.get('text', '').strip()
                    })
            
            logger.info(f"✅ Local Whisper transcription successful")
            return result["text"], confidence, segments
            
        except ImportError:
            logger.warning("Local Whisper not available. Install with: pip install openai-whisper")
            return None, None, None
        except Exception as e:
            logger.error(f"Local Whisper transcription failed: {e}")
            return None, None, None
    
    def _extract_audio(self, video_path: str) -> Optional[str]:
        """Extract audio from video file for Whisper API."""
        try:
            from moviepy.editor import VideoFileClip
            
            video = VideoFileClip(video_path)
            audio_path = video_path.replace(Path(video_path).suffix, "_audio.mp3")
            
            video.audio.write_audiofile(audio_path, logger=None)
            video.close()
            
            return audio_path
            
        except Exception as e:
            logger.error(f"Audio extraction failed: {e}")
            return None


# Singleton instance
transcription_service = TranscriptionService()
