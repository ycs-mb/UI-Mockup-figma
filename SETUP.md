# Video Data Extraction Workflow - Setup Guide

## Overview
This application processes Instagram and YouTube reels/shorts to extract and structure data including:
- Speech-to-text transcription
- OCR text extraction from video frames
- Date and location detection
- Automatic tagging and categorization
- Searchable database storage

## Prerequisites

### System Requirements
- Python 3.8 or higher
- At least 4GB RAM (8GB recommended for Whisper model)
- 2GB free disk space

### Required System Tools

1. **Tesseract OCR**
   - Ubuntu/Debian: `sudo apt-get install tesseract-ocr`
   - macOS: `brew install tesseract`
   - Windows: Download from [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)

2. **ffmpeg**
   - Ubuntu/Debian: `sudo apt-get install ffmpeg`
   - macOS: `brew install ffmpeg`
   - Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html)

## Installation

### Automated Setup (Linux/macOS)
```bash
chmod +x setup.sh
./setup.sh
```

### Manual Setup

1. **Create Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download spaCy Model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

4. **Create Directories**
   ```bash
   mkdir -p downloads data static
   ```

## Running the Application

1. **Activate Virtual Environment**
   ```bash
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Start the Server**
   ```bash
   python main.py
   ```

3. **Access the Application**
   - Open browser: http://localhost:8000
   - API documentation: http://localhost:8000/docs

## Usage

### Processing Videos

1. Navigate to the web interface
2. Enter an Instagram or YouTube URL in the "Process New Video" section
3. Click "Process Video"
4. Wait for extraction to complete (typically 30-90 seconds)

### Searching Videos

Use the search filters to find videos by:
- **Text**: Search within transcribed or extracted text
- **Tag**: Filter by content category (e.g., "food", "travel")
- **Date**: Find videos mentioning specific dates
- **Location**: Search by mentioned locations

### API Endpoints

- `POST /api/process` - Process a new video
- `POST /api/search` - Search videos with filters
- `GET /api/videos` - Get all videos
- `GET /api/videos/{id}` - Get specific video
- `DELETE /api/videos/{id}` - Delete a video
- `GET /api/stats` - Get database statistics

## Configuration

### Whisper Model Size
Edit `main.py` line 33 to change model size:
```python
audio_extractor = AudioExtractor(model_size="base")  # Options: tiny, base, small, medium, large
```

- **tiny**: Fastest, lowest accuracy (~1GB RAM)
- **base**: Balanced (default, ~1GB RAM)
- **small**: Better accuracy (~2GB RAM)
- **medium**: High accuracy (~5GB RAM)
- **large**: Best accuracy (~10GB RAM)

### OCR Frame Interval
Edit `main.py` line 34 to adjust OCR sampling:
```python
ocr_extractor = OCRExtractor(frame_interval=30)  # Extract every 30 frames (~1 sec at 30fps)
```

Lower values = more frames analyzed = slower processing but better text capture

## Troubleshooting

### Video Download Fails
- Check URL is valid and publicly accessible
- Instagram may require authentication for some content
- Some geographic restrictions may apply

### Transcription Errors
- Ensure Whisper model is properly installed
- Check that video has an audio track
- Try a smaller model if running out of memory

### OCR Errors
- Verify Tesseract is installed and in PATH
- Check video resolution (very low quality may affect results)
- Ensure OpenCV is properly installed

### Database Issues
- Check `data/` directory exists and is writable
- TinyDB file may be corrupted - delete `data/video_database.json` to reset

## Performance Tips

1. **Use smaller Whisper models** for faster processing if accuracy isn't critical
2. **Increase frame_interval** to reduce OCR processing time
3. **Process videos in batches** during off-peak hours
4. **Monitor disk space** - downloaded videos are cleaned up automatically but check the downloads folder periodically

## Data Schema

Each processed video is stored with this structure:
```json
{
  "source_url": "string",
  "status": "success" | "error",
  "error_message": "string (if error)",
  "transcribed_text": "string",
  "extracted_text": "string",
  "dates": ["YYYY-MM-DD"],
  "locations": ["location names"],
  "tags": ["category tags"],
  "timestamp": "ISO 8601 datetime"
}
```

## Support

For issues and questions:
- Check the console logs for detailed error messages
- Ensure all system dependencies are installed
- Verify network connectivity for video downloads

## License

This project is provided as-is for educational and research purposes.
