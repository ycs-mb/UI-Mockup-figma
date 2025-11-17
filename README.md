# 🎥 AI-Powered Video Data Extraction Workflow

An intelligent system that processes Instagram and YouTube reels/shorts to extract, analyze, and structure video content for easy retrieval and analysis.

## ✨ Features

- **🎬 Multi-Platform Support**: Process videos from Instagram and YouTube
- **🎙️ Speech-to-Text**: Extract spoken content using OpenAI Whisper
- **📝 OCR Extraction**: Capture visible text from video frames using Tesseract
- **🔍 Entity Detection**: Automatically identify dates, locations, and topics
- **🏷️ Smart Tagging**: Categorize videos based on content analysis
- **💾 Structured Storage**: JSON-based database with efficient querying
- **🌐 Web Interface**: Beautiful, responsive UI for processing and searching
- **🚀 RESTful API**: Complete API for programmatic access

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Web Interface                        │
│              (HTML/CSS/JavaScript)                      │
└────────────────┬────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────┐
│                   FastAPI Backend                       │
│              (REST API Endpoints)                       │
└─┬──────────┬──────────┬──────────┬──────────┬──────────┘
  │          │          │          │          │
  ▼          ▼          ▼          ▼          ▼
┌─────┐  ┌─────┐  ┌─────┐  ┌─────┐  ┌─────┐
│Video│  │Audio│  │ OCR │  │Entity│  │Storage│
│Down │  │Extr.│  │Extr.│  │Detect│  │(TinyDB)│
└─────┘  └─────┘  └─────┘  └─────┘  └─────┘
```

## 📋 Data Extraction Pipeline

1. **Video Download**: Fetch video using yt-dlp
2. **Audio Processing**: Extract audio track and transcribe with Whisper
3. **Frame Analysis**: Sample video frames and apply OCR
4. **Entity Recognition**: Use spaCy NER and custom detection for dates/locations
5. **Tag Generation**: Categorize content based on keywords and entities
6. **Storage**: Save structured data to queryable JSON database

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Tesseract OCR
- ffmpeg

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd UI-Mockup-figma

# Run setup script
chmod +x setup.sh
./setup.sh

# Or follow manual steps in SETUP.md
```

### Running the Application

```bash
# Activate virtual environment
source venv/bin/activate

# Start the server
python main.py
```

Visit http://localhost:8000 in your browser.

## 💡 Usage Examples

### Web Interface

1. **Process a Video**
   - Enter Instagram or YouTube URL
   - Click "Process Video"
   - View extraction results

2. **Search Videos**
   - Filter by text, tags, dates, or locations
   - Click "Show All" to view all processed videos

### API Usage

```python
import requests

# Process a video
response = requests.post("http://localhost:8000/api/process",
    json={"url": "https://www.instagram.com/reel/..."})
data = response.json()

# Search by tag
response = requests.post("http://localhost:8000/api/search",
    json={"tag": "travel"})
results = response.json()

# Get all videos
response = requests.get("http://localhost:8000/api/videos")
videos = response.json()
```

### cURL Examples

```bash
# Process video
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"url": "https://youtube.com/shorts/..."}'

# Search by text
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"text": "recipe"}'

# Get statistics
curl http://localhost:8000/api/stats
```

## 📊 Data Schema

```json
{
  "source_url": "https://www.instagram.com/reel/...",
  "status": "success",
  "error_message": null,
  "transcribed_text": "Today I'm making pasta...",
  "extracted_text": "INGREDIENTS\nPasta 500g\n...",
  "dates": ["2024-01-15", "2024-12-25"],
  "locations": ["Rome", "Italy"],
  "tags": ["food", "cooking", "italian"],
  "timestamp": "2024-01-20T10:30:00.000Z"
}
```

## 🛠️ Configuration

### Whisper Model Selection
Edit `main.py` to adjust transcription quality vs. speed:

```python
audio_extractor = AudioExtractor(model_size="base")
# Options: tiny, base, small, medium, large
```

### OCR Sampling Rate
Adjust frame extraction frequency:

```python
ocr_extractor = OCRExtractor(frame_interval=30)
# Lower = more frames = better accuracy but slower
```

## 📁 Project Structure

```
.
├── main.py                 # FastAPI backend application
├── video_downloader.py     # Video download module (yt-dlp)
├── audio_extractor.py      # Speech-to-text (Whisper)
├── ocr_extractor.py        # Text extraction (Tesseract + OpenCV)
├── entity_detector.py      # NER and entity detection (spaCy)
├── storage.py              # Database operations (TinyDB)
├── requirements.txt        # Python dependencies
├── setup.sh               # Automated setup script
├── SETUP.md               # Detailed setup guide
├── static/
│   └── index.html         # Web interface
├── downloads/             # Temporary video storage (auto-cleanup)
└── data/
    └── video_database.json # Persistent storage
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web interface |
| POST | `/api/process` | Process new video |
| POST | `/api/search` | Search with filters |
| GET | `/api/videos` | Get all videos |
| GET | `/api/videos/{id}` | Get specific video |
| DELETE | `/api/videos/{id}` | Delete video |
| GET | `/api/stats` | Database statistics |
| GET | `/docs` | API documentation |

## 🎯 Use Cases

- **Content Analysis**: Analyze social media trends and topics
- **Research**: Extract data from educational videos
- **Accessibility**: Generate transcripts for video content
- **Archiving**: Create searchable video databases
- **Marketing**: Track brand mentions and campaigns
- **Education**: Build searchable lecture libraries

## ⚡ Performance

- **Processing Time**: 30-90 seconds per video (depends on length and model)
- **Memory Usage**: 1-10GB RAM (depends on Whisper model)
- **Disk Space**: ~500MB per 100 videos (after cleanup)

## 🔐 Privacy & Security

- Videos are downloaded temporarily and deleted after processing
- No data is sent to external services except for video download
- All processing happens locally
- Database is stored locally in JSON format

## 🐛 Troubleshooting

See [SETUP.md](SETUP.md) for detailed troubleshooting guide.

Common issues:
- **Download fails**: Check URL accessibility and network
- **Transcription errors**: Verify Whisper model installation
- **OCR issues**: Ensure Tesseract is in PATH
- **Memory errors**: Use smaller Whisper model

## 📝 License

This project is provided as-is for educational and research purposes.

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Additional video platform support
- Multi-language support
- Advanced NER models
- Real-time processing
- Video preview in UI
- Export functionality

## 🙏 Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework
- [OpenAI Whisper](https://github.com/openai/whisper) - Speech recognition
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - Video download
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) - Text extraction
- [spaCy](https://spacy.io/) - Natural language processing
- [TinyDB](https://tinydb.readthedocs.io/) - Document database

## 📧 Support

For issues, questions, or suggestions, please check the documentation or create an issue.

---

**Note**: This tool is designed for processing publicly accessible content. Always respect copyright and terms of service of video platforms.
