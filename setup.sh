#!/bin/bash

# Setup script for Video Data Extraction Workflow

echo "🎬 Setting up Video Data Extraction Workflow..."

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install Python dependencies
echo "📚 Installing Python dependencies..."
pip install -r requirements.txt

# Download spaCy model
echo "🧠 Downloading spaCy language model..."
python -m spacy download en_core_web_sm

# Install system dependencies for OCR (if on Ubuntu/Debian)
echo "🖼️  Checking for Tesseract OCR..."
if ! command -v tesseract &> /dev/null
then
    echo "⚠️  Tesseract not found. Please install it manually:"
    echo "   Ubuntu/Debian: sudo apt-get install tesseract-ocr"
    echo "   macOS: brew install tesseract"
    echo "   Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki"
else
    echo "✓ Tesseract is already installed"
fi

# Install ffmpeg (required by moviepy)
echo "🎞️  Checking for ffmpeg..."
if ! command -v ffmpeg &> /dev/null
then
    echo "⚠️  ffmpeg not found. Please install it manually:"
    echo "   Ubuntu/Debian: sudo apt-get install ffmpeg"
    echo "   macOS: brew install ffmpeg"
    echo "   Windows: Download from https://ffmpeg.org/download.html"
else
    echo "✓ ffmpeg is already installed"
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p downloads
mkdir -p data
mkdir -p static

echo "✅ Setup complete!"
echo ""
echo "To start the application:"
echo "  1. Activate the virtual environment: source venv/bin/activate"
echo "  2. Run the server: python main.py"
echo "  3. Open browser at: http://localhost:8000"
