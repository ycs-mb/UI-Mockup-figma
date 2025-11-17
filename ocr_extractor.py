"""
OCR text extraction from video frames.
"""
import cv2
import pytesseract
import logging
from pathlib import Path
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OCRExtractor:
    """Extract visible text from video frames using OCR."""

    def __init__(self, frame_interval: int = 30):
        """
        Initialize OCR extractor.

        Args:
            frame_interval: Extract frames every N frames (default: 30 = ~1 sec at 30fps)
        """
        self.frame_interval = frame_interval

    def extract_frames(self, video_path: str) -> list:
        """
        Extract frames from video at regular intervals.

        Args:
            video_path: Path to video file

        Returns:
            List of frame images (numpy arrays)
        """
        frames = []
        try:
            cap = cv2.VideoCapture(video_path)
            frame_count = 0
            success = True

            while success:
                success, frame = cap.read()
                if success and frame_count % self.frame_interval == 0:
                    frames.append(frame)
                frame_count += 1

            cap.release()
            logger.info(f"Extracted {len(frames)} frames from video")
            return frames

        except Exception as e:
            logger.error(f"Failed to extract frames: {e}")
            return []

    def preprocess_frame(self, frame):
        """
        Preprocess frame for better OCR accuracy.

        Args:
            frame: Input frame (numpy array)

        Returns:
            Preprocessed frame
        """
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Apply thresholding
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh)

        return denoised

    def extract_text_from_frame(self, frame) -> str:
        """
        Extract text from a single frame using OCR.

        Args:
            frame: Frame image (numpy array)

        Returns:
            Extracted text string
        """
        try:
            # Preprocess frame
            processed = self.preprocess_frame(frame)

            # OCR with Tesseract
            text = pytesseract.image_to_string(processed, config='--psm 6')

            return text.strip()

        except Exception as e:
            logger.warning(f"OCR failed for frame: {e}")
            return ""

    def process_video(self, video_path: str) -> dict:
        """
        Extract all visible text from video frames.

        Args:
            video_path: Path to video file

        Returns:
            dict with 'success', 'text', and 'error' keys
        """
        try:
            logger.info(f"Starting OCR extraction for: {video_path}")

            # Extract frames
            frames = self.extract_frames(video_path)

            if not frames:
                return {
                    'success': False,
                    'text': '',
                    'error': 'No frames extracted from video'
                }

            # Extract text from each frame
            all_text = []
            for idx, frame in enumerate(frames):
                text = self.extract_text_from_frame(frame)
                if text:
                    all_text.append(text)

            # Combine and deduplicate
            combined_text = '\n'.join(all_text)
            unique_lines = list(dict.fromkeys([line.strip() for line in combined_text.split('\n') if line.strip()]))
            final_text = '\n'.join(unique_lines)

            logger.info(f"OCR extraction complete: {len(final_text)} characters")

            return {
                'success': True,
                'text': final_text,
                'error': None
            }

        except Exception as e:
            error_msg = f"OCR processing failed: {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'text': '',
                'error': error_msg
            }
