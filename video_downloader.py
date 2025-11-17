"""
Video downloader module for Instagram and YouTube reels/shorts.
"""
import os
import yt_dlp
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)


class VideoDownloader:
    """Download videos from Instagram and YouTube."""

    def __init__(self):
        self.download_dir = DOWNLOAD_DIR

    def download(self, url: str) -> dict:
        """
        Download video from URL.

        Args:
            url: Instagram or YouTube URL

        Returns:
            dict with 'success', 'path', and 'error' keys
        """
        try:
            # Generate output filename
            output_template = str(self.download_dir / '%(id)s.%(ext)s')

            ydl_opts = {
                'format': 'best[ext=mp4]/best',
                'outtmpl': output_template,
                'quiet': False,
                'no_warnings': False,
                'extract_flat': False,
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                logger.info(f"Downloading video from: {url}")
                info = ydl.extract_info(url, download=True)

                # Get the actual filename
                filename = ydl.prepare_filename(info)

                if os.path.exists(filename):
                    logger.info(f"Video downloaded successfully: {filename}")
                    return {
                        'success': True,
                        'path': filename,
                        'error': None
                    }
                else:
                    return {
                        'success': False,
                        'path': None,
                        'error': 'Download completed but file not found'
                    }

        except Exception as e:
            error_msg = f"Failed to download video: {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'path': None,
                'error': error_msg
            }

    def cleanup(self, filepath: str):
        """Remove downloaded video file."""
        try:
            if filepath and os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"Cleaned up: {filepath}")
        except Exception as e:
            logger.warning(f"Failed to cleanup {filepath}: {e}")
