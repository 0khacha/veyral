"""audio_analyzer.py"""
import logging
from typing import Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)

class AudioAnalyzer:
    """
    Analyzes video audio track for:
    - Music/Speech detection
    - Energy levels (loudness)
    - Pacing/beats
    """
    
    def analyze_audio(self, video_path: str) -> Dict:
        """
        Analyze audio content of the video.
        """
        try:
            # Try importing moviepy for audio extraction
            from moviepy.editor import VideoFileClip
            
            with VideoFileClip(video_path) as video:
                audio = video.audio
                
                if audio is None:
                    return self._get_empty_result()
                
                # Analyze first 30 seconds max to save time/memory
                duration_to_analyze = min(video.duration, 30)
                # Get audio array (stereo or mono)
                # moviepy returns (N, 2) or (N, 1) usually at 44100Hz
                chunk = audio.subclip(0, duration_to_analyze)
                audio_array = chunk.to_soundarray()
                fps = chunk.fps
                
                if audio_array is None or len(audio_array) == 0:
                    return self._get_empty_result()
                
                # Convert to mono for energy calc
                if len(audio_array.shape) > 1:
                    mono = np.mean(audio_array, axis=1)
                else:
                    mono = audio_array
                
                # Calculate RMS Energy
                rms = np.sqrt(np.mean(mono**2))
                # Normalize reasonably (assuming -1.0 to 1.0 range)
                energy_score = min(rms * 10 * 100, 100)
                
                # Crude speech vs music heuristic: 
                # Speech has gaps (silence), Music is continuous.
                # Zero-crossing rate (ZCR) or spectral centroid would be better but requires librosa.
                # Here we check for silence gaps.
                
                # Threshold for silence
                threshold = 0.01
                is_silent = np.abs(mono) < threshold
                silence_ratio = np.sum(is_silent) / len(mono)
                
                # Heuristic: 
                # Music often has low silence ratio (continuous sound).
                # Speech often has med/high silence ratio (pauses between words).
                
                has_music = silence_ratio < 0.2
                has_speech = 0.2 <= silence_ratio < 0.8
                
                # Hook detection: Is it loud in the first 3 seconds?
                hook_duration = min(3, duration_to_analyze)
                hook_samples = int(hook_duration * fps)
                hook_audio = mono[:hook_samples]
                if len(hook_audio) > 0:
                    hook_rms = np.sqrt(np.mean(hook_audio**2))
                    audio_hook_detected = hook_rms > (rms * 1.2) # 20% louder than average
                else:
                    audio_hook_detected = False

                return {
                    'has_music': has_music,
                    'has_speech': has_speech, # Placeholder/Heuristic
                    'transcript': "", # Needs Whisper/Google STT
                    'music_energy': float(energy_score),
                    'speech_energy': float(energy_score * 0.8 if has_speech else 0),
                    'audio_hook_detected': audio_hook_detected,
                    'is_trending_audio': False, # Needs external trend API
                    'audio_score': float(energy_score) # Simple score based on energy
                }
                
        except ImportError:
            logger.warning("MoviePy not installed. Audio analysis disabled.")
            return self._get_empty_result()
        except Exception as e:
            logger.error(f"Audio analysis failed: {e}")
            return self._get_empty_result()
            
    def _get_empty_result(self) -> Dict:
        return {
            'has_music': False,
            'transcript': "",
            'music_energy': 0,
            'speech_energy': 0,
            'audio_hook_detected': False,
            'is_trending_audio': False,
            'audio_score': 0
        }
