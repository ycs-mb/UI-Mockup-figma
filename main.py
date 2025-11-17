"""
FastAPI backend for video data extraction workflow.
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, HttpUrl
from typing import Optional, List, Dict
import logging
from pathlib import Path

from video_downloader import VideoDownloader
from audio_extractor import AudioExtractor
from ocr_extractor import OCRExtractor
from entity_detector import EntityDetector
from storage import VideoStorage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Video Data Extraction API")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
downloader = VideoDownloader()
audio_extractor = AudioExtractor(model_size="base")
ocr_extractor = OCRExtractor(frame_interval=30)
entity_detector = EntityDetector()
storage = VideoStorage()


# Pydantic models
class VideoURLRequest(BaseModel):
    url: str


class VideoResponse(BaseModel):
    source_url: str
    status: str
    error_message: Optional[str] = None
    transcribed_text: str
    extracted_text: str
    dates: List[str]
    locations: List[str]
    tags: List[str]
    timestamp: str


class SearchRequest(BaseModel):
    text: Optional[str] = None
    tag: Optional[str] = None
    date: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = None


def process_video_pipeline(url: str) -> Dict:
    """
    Complete video processing pipeline.

    Args:
        url: Video URL

    Returns:
        Processed video data dictionary
    """
    result = {
        'source_url': url,
        'status': 'error',
        'error_message': None,
        'transcribed_text': '',
        'extracted_text': '',
        'dates': [],
        'locations': [],
        'tags': [],
        'timestamp': ''
    }

    try:
        logger.info(f"Starting pipeline for: {url}")

        # Step 1: Download video
        download_result = downloader.download(url)
        if not download_result['success']:
            result['error_message'] = f"Download failed: {download_result['error']}"
            logger.error(result['error_message'])
            return result

        video_path = download_result['path']
        logger.info(f"Video downloaded: {video_path}")

        # Step 2: Extract and transcribe audio
        transcribe_result = audio_extractor.process_video(video_path)
        if transcribe_result['success']:
            result['transcribed_text'] = transcribe_result['text']
            logger.info("Audio transcription successful")
        else:
            logger.warning(f"Audio transcription failed: {transcribe_result['error']}")
            result['error_message'] = f"Transcription warning: {transcribe_result['error']}"

        # Step 3: Extract text from frames (OCR)
        ocr_result = ocr_extractor.process_video(video_path)
        if ocr_result['success']:
            result['extracted_text'] = ocr_result['text']
            logger.info("OCR extraction successful")
        else:
            logger.warning(f"OCR failed: {ocr_result['error']}")
            if result['error_message']:
                result['error_message'] += f"; OCR warning: {ocr_result['error']}"
            else:
                result['error_message'] = f"OCR warning: {ocr_result['error']}"

        # Step 4: Detect entities
        entities = entity_detector.process_text(
            result['transcribed_text'],
            result['extracted_text']
        )
        result['dates'] = entities['dates']
        result['locations'] = entities['locations']
        result['tags'] = entities['tags']
        logger.info(f"Entity detection complete: {len(entities['dates'])} dates, "
                   f"{len(entities['locations'])} locations, {len(entities['tags'])} tags")

        # Cleanup video file
        downloader.cleanup(video_path)

        # Mark as success if we got any data
        if result['transcribed_text'] or result['extracted_text']:
            result['status'] = 'success'
            logger.info("Pipeline completed successfully")
        else:
            result['error_message'] = "No text extracted from video"
            logger.warning("Pipeline completed but no text extracted")

    except Exception as e:
        error_msg = f"Pipeline failed: {str(e)}"
        logger.error(error_msg)
        result['error_message'] = error_msg

    return result


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main UI."""
    html_path = Path("static/index.html")
    if html_path.exists():
        return html_path.read_text()
    return "<h1>Video Data Extraction API</h1><p>UI not found. Please check static/index.html</p>"


@app.post("/api/process", response_model=VideoResponse)
async def process_video(request: VideoURLRequest):
    """
    Process a video URL and extract data.

    Args:
        request: VideoURLRequest with URL

    Returns:
        Processed video data
    """
    # Check if already processed
    existing = storage.search_by_url(request.url)
    if existing:
        logger.info(f"Video already processed: {request.url}")
        return existing

    # Process video
    result = process_video_pipeline(request.url)

    # Store in database
    doc_id = storage.store_video(result)
    logger.info(f"Stored video with ID: {doc_id}")

    return result


@app.post("/api/search", response_model=List[VideoResponse])
async def search_videos(request: SearchRequest):
    """
    Search videos with filters.

    Args:
        request: SearchRequest with filter criteria

    Returns:
        List of matching videos
    """
    filters = {}
    if request.text:
        filters['text'] = request.text
    if request.tag:
        filters['tag'] = request.tag
    if request.date:
        filters['date'] = request.date
    if request.location:
        filters['location'] = request.location
    if request.status:
        filters['status'] = request.status

    results = storage.advanced_search(filters)
    return results


@app.get("/api/videos", response_model=List[VideoResponse])
async def get_all_videos():
    """
    Get all videos in database.

    Returns:
        List of all videos
    """
    videos = storage.get_all_videos()
    return videos


@app.get("/api/videos/{doc_id}", response_model=VideoResponse)
async def get_video(doc_id: int):
    """
    Get a specific video by ID.

    Args:
        doc_id: Document ID

    Returns:
        Video data
    """
    video = storage.get_video(doc_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


@app.delete("/api/videos/{doc_id}")
async def delete_video(doc_id: int):
    """
    Delete a video by ID.

    Args:
        doc_id: Document ID

    Returns:
        Success message
    """
    success = storage.delete_video(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Video not found")
    return {"message": "Video deleted successfully"}


@app.get("/api/stats")
async def get_stats():
    """
    Get database statistics.

    Returns:
        Statistics about stored videos
    """
    all_videos = storage.get_all_videos()

    stats = {
        'total_videos': len(all_videos),
        'successful': len([v for v in all_videos if v['status'] == 'success']),
        'errors': len([v for v in all_videos if v['status'] == 'error']),
        'total_tags': len(set(tag for v in all_videos for tag in v.get('tags', []))),
        'total_locations': len(set(loc for v in all_videos for loc in v.get('locations', []))),
    }

    return stats


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
