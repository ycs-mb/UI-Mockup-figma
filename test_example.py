"""
Example test script for the video data extraction workflow.

This demonstrates how to use the components programmatically.
"""
import sys
from video_downloader import VideoDownloader
from audio_extractor import AudioExtractor
from ocr_extractor import OCRExtractor
from entity_detector import EntityDetector
from storage import VideoStorage


def test_workflow():
    """Test the complete workflow with a sample video."""

    # Example YouTube Shorts URL (replace with actual URL for testing)
    test_url = "https://www.youtube.com/shorts/EXAMPLE_VIDEO_ID"

    print("=" * 60)
    print("Video Data Extraction Workflow - Test")
    print("=" * 60)
    print(f"\nTest URL: {test_url}\n")

    # Initialize components
    print("Initializing components...")
    downloader = VideoDownloader()
    audio_extractor = AudioExtractor(model_size="tiny")  # Use tiny for faster testing
    ocr_extractor = OCRExtractor(frame_interval=60)  # Sample fewer frames for testing
    entity_detector = EntityDetector()
    storage = VideoStorage()

    try:
        # Step 1: Download video
        print("\n[1/5] Downloading video...")
        download_result = downloader.download(test_url)

        if not download_result['success']:
            print(f"❌ Download failed: {download_result['error']}")
            return False

        video_path = download_result['path']
        print(f"✓ Video downloaded: {video_path}")

        # Step 2: Extract and transcribe audio
        print("\n[2/5] Extracting and transcribing audio...")
        transcribe_result = audio_extractor.process_video(video_path)

        if transcribe_result['success']:
            print(f"✓ Transcription successful")
            print(f"   Length: {len(transcribe_result['text'])} characters")
            print(f"   Preview: {transcribe_result['text'][:100]}...")
        else:
            print(f"⚠ Transcription failed: {transcribe_result['error']}")

        # Step 3: Extract text from frames
        print("\n[3/5] Extracting text from video frames (OCR)...")
        ocr_result = ocr_extractor.process_video(video_path)

        if ocr_result['success']:
            print(f"✓ OCR extraction successful")
            print(f"   Length: {len(ocr_result['text'])} characters")
            if ocr_result['text']:
                print(f"   Preview: {ocr_result['text'][:100]}...")
        else:
            print(f"⚠ OCR failed: {ocr_result['error']}")

        # Step 4: Detect entities
        print("\n[4/5] Detecting entities...")
        entities = entity_detector.process_text(
            transcribe_result.get('text', ''),
            ocr_result.get('text', '')
        )

        print(f"✓ Entity detection complete")
        print(f"   Dates: {entities['dates']}")
        print(f"   Locations: {entities['locations']}")
        print(f"   Tags: {entities['tags']}")

        # Step 5: Store in database
        print("\n[5/5] Storing in database...")
        video_data = {
            'source_url': test_url,
            'status': 'success',
            'error_message': None,
            'transcribed_text': transcribe_result.get('text', ''),
            'extracted_text': ocr_result.get('text', ''),
            'dates': entities['dates'],
            'locations': entities['locations'],
            'tags': entities['tags']
        }

        doc_id = storage.store_video(video_data)
        print(f"✓ Stored with ID: {doc_id}")

        # Cleanup
        print("\n[Cleanup] Removing temporary files...")
        downloader.cleanup(video_path)
        print("✓ Cleanup complete")

        # Test search
        print("\n[Testing Search]")
        all_videos = storage.get_all_videos()
        print(f"Total videos in database: {len(all_videos)}")

        if entities['tags']:
            tag_search = storage.search_by_tag(entities['tags'][0])
            print(f"Videos with tag '{entities['tags'][0]}': {len(tag_search)}")

        print("\n" + "=" * 60)
        print("✓ Workflow test completed successfully!")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_storage_only():
    """Test storage and search functionality without processing videos."""

    print("=" * 60)
    print("Storage Test - No Video Processing")
    print("=" * 60)

    storage = VideoStorage()

    # Create sample data
    sample_video = {
        'source_url': 'https://example.com/test_video',
        'status': 'success',
        'error_message': None,
        'transcribed_text': 'This is a test video about travel to Paris in December 2024. '
                           'We visited the Eiffel Tower and enjoyed French cuisine.',
        'extracted_text': 'PARIS TRAVEL GUIDE\nDecember 25, 2024',
        'dates': ['2024-12-25'],
        'locations': ['Paris', 'Eiffel Tower'],
        'tags': ['travel', 'food', 'europe']
    }

    print("\n[1/4] Storing sample video...")
    doc_id = storage.store_video(sample_video)
    print(f"✓ Stored with ID: {doc_id}")

    print("\n[2/4] Testing text search...")
    results = storage.search_by_text("Paris")
    print(f"✓ Found {len(results)} videos mentioning 'Paris'")

    print("\n[3/4] Testing tag search...")
    results = storage.search_by_tag("travel")
    print(f"✓ Found {len(results)} videos with tag 'travel'")

    print("\n[4/4] Testing advanced search...")
    results = storage.advanced_search({
        'location': 'Paris',
        'tag': 'travel'
    })
    print(f"✓ Found {len(results)} videos matching multiple criteria")

    print("\n" + "=" * 60)
    print("✓ Storage test completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    print("\nVideo Data Extraction - Test Suite\n")
    print("Choose test mode:")
    print("1. Full workflow test (requires valid video URL)")
    print("2. Storage-only test (no video processing)")
    print("3. Skip tests (just verify imports)")

    choice = input("\nEnter choice (1-3): ").strip()

    if choice == "1":
        print("\n⚠ Note: Update test_url in test_workflow() with a valid video URL")
        input("Press Enter to continue or Ctrl+C to cancel...")
        test_workflow()
    elif choice == "2":
        test_storage_only()
    else:
        print("\n✓ All modules imported successfully!")
        print("The application is ready to run.")
        print("\nTo start the server:")
        print("  python main.py")
