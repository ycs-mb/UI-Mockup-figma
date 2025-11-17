"""
Audio extraction and speech-to-text module.
"""
import logging
import whisper
from moviepy.editor import VideoFileClip
from pathlib import Path
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioExtractor:
    """Extract audio and transcribe speech from video."""

    def __init__(self, model_size: str = "base"):
        """
        Initialize with Whisper model.

        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
        """
        try:
            logger.info(f"Loading Whisper model: {model_size}")
            self.model = whisper.load_model(model_size)
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            self.model = None

    def extract_audio(self, video_path: str) -> dict:
        """
        Extract audio from video file.

        Args:
            video_path: Path to video file

        Returns:
            dict with 'success', 'audio_path', and 'error' keys
        """
        try:
            audio_path = video_path.rsplit('.', 1)[0] + '_audio.mp3'

            logger.info(f"Extracting audio from: {video_path}")
            video = VideoFileClip(video_path)

            if video.audio is None:
                return {
                    'success': False,
                    'audio_path': None,
                    'error': 'No audio track found in video'
                }

            video.audio.write_audiofile(audio_path, logger=None)
            video.close()

            logger.info(f"Audio extracted: {audio_path}")
            return {
                'success': True,
                'audio_path': audio_path,
                'error': None
            }

        except Exception as e:
            error_msg = f"Failed to extract audio: {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'audio_path': None,
                'error': error_msg
            }

    def transcribe(self, audio_path: str) -> dict:
        """
        Transcribe audio to text using Whisper.

        Args:
            audio_path: Path to audio file

        Returns:
            dict with 'success', 'text', and 'error' keys
        """
        if self.model is None:
            return {
                'success': False,
                'text': '',
                'error': 'Whisper model not loaded'
            }

        try:
            logger.info(f"Transcribing audio: {audio_path}")
            result = self.model.transcribe(audio_path)
            text = result['text'].strip()

            logger.info(f"Transcription complete: {len(text)} characters")
            return {
                'success': True,
                'text': text,
                'error': None
            }

        except Exception as e:
            error_msg = f"Failed to transcribe audio: {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'text': '',
                'error': error_msg
            }

    def process_video(self, video_path: str) -> dict:
        """
        Extract and transcribe audio from video in one step.

        Args:
            video_path: Path to video file

        Returns:
            dict with 'success', 'text', and 'error' keys
        """
        # Extract audio
        audio_result = self.extract_audio(video_path)
        if not audio_result['success']:
            return {
                'success': False,
                'text': '',
                'error': audio_result['error']
            }

        # Transcribe
        transcribe_result = self.transcribe(audio_result['audio_path'])

        # Cleanup audio file
        try:
            if audio_result['audio_path'] and os.path.exists(audio_result['audio_path']):
                os.remove(audio_result['audio_path'])
        except Exception as e:
            logger.warning(f"Failed to cleanup audio file: {e}")

        return transcribe_result
