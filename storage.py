"""
Structured storage system for video data.
"""
from tinydb import TinyDB, Query
from datetime import datetime
import logging
from typing import List, Dict, Optional
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = Path("data") / "video_database.json"
DB_PATH.parent.mkdir(exist_ok=True)


class VideoStorage:
    """Storage and query system for video data."""

    def __init__(self, db_path: str = str(DB_PATH)):
        """
        Initialize storage with TinyDB.

        Args:
            db_path: Path to database file
        """
        self.db = TinyDB(db_path)
        self.videos = self.db.table('videos')
        logger.info(f"Database initialized: {db_path}")

    def store_video(self, video_data: Dict) -> int:
        """
        Store video data in database.

        Args:
            video_data: Video data dictionary matching schema

        Returns:
            Document ID
        """
        try:
            # Add timestamp if not present
            if 'timestamp' not in video_data:
                video_data['timestamp'] = datetime.utcnow().isoformat()

            doc_id = self.videos.insert(video_data)
            logger.info(f"Video data stored with ID: {doc_id}")
            return doc_id

        except Exception as e:
            logger.error(f"Failed to store video data: {e}")
            raise

    def get_video(self, doc_id: int) -> Optional[Dict]:
        """
        Retrieve video by document ID.

        Args:
            doc_id: Document ID

        Returns:
            Video data dictionary or None
        """
        return self.videos.get(doc_id=doc_id)

    def search_by_text(self, query_text: str) -> List[Dict]:
        """
        Search videos by text content (transcribed or extracted).

        Args:
            query_text: Search query string

        Returns:
            List of matching video records
        """
        Video = Query()
        query_lower = query_text.lower()

        results = self.videos.search(
            (Video.transcribed_text.search(query_text, flags=re.IGNORECASE)) |
            (Video.extracted_text.search(query_text, flags=re.IGNORECASE))
        )

        # Fallback to manual search if regex fails
        if not results:
            all_videos = self.videos.all()
            results = [
                v for v in all_videos
                if query_lower in v.get('transcribed_text', '').lower() or
                   query_lower in v.get('extracted_text', '').lower()
            ]

        logger.info(f"Text search found {len(results)} results")
        return results

    def search_by_tag(self, tag: str) -> List[Dict]:
        """
        Search videos by tag.

        Args:
            tag: Tag to search for

        Returns:
            List of matching video records
        """
        Video = Query()

        all_videos = self.videos.all()
        results = [
            v for v in all_videos
            if tag.lower() in [t.lower() for t in v.get('tags', [])]
        ]

        logger.info(f"Tag search found {len(results)} results")
        return results

    def search_by_date(self, date: str) -> List[Dict]:
        """
        Search videos by date.

        Args:
            date: Date string (YYYY-MM-DD format)

        Returns:
            List of matching video records
        """
        all_videos = self.videos.all()
        results = [
            v for v in all_videos
            if date in v.get('dates', [])
        ]

        logger.info(f"Date search found {len(results)} results")
        return results

    def search_by_location(self, location: str) -> List[Dict]:
        """
        Search videos by location.

        Args:
            location: Location name

        Returns:
            List of matching video records
        """
        all_videos = self.videos.all()
        location_lower = location.lower()

        results = [
            v for v in all_videos
            if any(location_lower in loc.lower() for loc in v.get('locations', []))
        ]

        logger.info(f"Location search found {len(results)} results")
        return results

    def search_by_url(self, url: str) -> Optional[Dict]:
        """
        Search for video by source URL.

        Args:
            url: Source URL

        Returns:
            Video record or None
        """
        Video = Query()
        result = self.videos.get(Video.source_url == url)
        return result

    def advanced_search(self, filters: Dict) -> List[Dict]:
        """
        Perform advanced search with multiple filters.

        Args:
            filters: Dictionary with search criteria
                - text: search in transcribed/extracted text
                - tag: filter by tag
                - date: filter by date
                - location: filter by location
                - status: filter by status (success/error)

        Returns:
            List of matching video records
        """
        results = self.videos.all()

        # Apply text filter
        if 'text' in filters and filters['text']:
            query_lower = filters['text'].lower()
            results = [
                v for v in results
                if query_lower in v.get('transcribed_text', '').lower() or
                   query_lower in v.get('extracted_text', '').lower()
            ]

        # Apply tag filter
        if 'tag' in filters and filters['tag']:
            tag_lower = filters['tag'].lower()
            results = [
                v for v in results
                if tag_lower in [t.lower() for t in v.get('tags', [])]
            ]

        # Apply date filter
        if 'date' in filters and filters['date']:
            results = [
                v for v in results
                if filters['date'] in v.get('dates', [])
            ]

        # Apply location filter
        if 'location' in filters and filters['location']:
            loc_lower = filters['location'].lower()
            results = [
                v for v in results
                if any(loc_lower in l.lower() for l in v.get('locations', []))
            ]

        # Apply status filter
        if 'status' in filters and filters['status']:
            results = [
                v for v in results
                if v.get('status') == filters['status']
            ]

        logger.info(f"Advanced search found {len(results)} results")
        return results

    def get_all_videos(self) -> List[Dict]:
        """
        Get all videos in database.

        Returns:
            List of all video records
        """
        return self.videos.all()

    def delete_video(self, doc_id: int) -> bool:
        """
        Delete video by document ID.

        Args:
            doc_id: Document ID

        Returns:
            True if deleted, False otherwise
        """
        try:
            self.videos.remove(doc_ids=[doc_id])
            logger.info(f"Deleted video with ID: {doc_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete video: {e}")
            return False

    def close(self):
        """Close database connection."""
        self.db.close()


import re
