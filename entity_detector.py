"""
Entity detection module for dates, locations, and tags.
"""
import re
import logging
from datetime import datetime
import dateparser
import spacy
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EntityDetector:
    """Detect dates, locations, and generate tags from text."""

    def __init__(self):
        """Initialize entity detector with spaCy model."""
        try:
            logger.info("Loading spaCy model...")
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("spaCy model loaded successfully")
        except OSError:
            logger.warning("spaCy model not found. Run: python -m spacy download en_core_web_sm")
            self.nlp = None

        # Common tag categories
        self.tag_categories = {
            'food': ['food', 'cooking', 'recipe', 'restaurant', 'meal', 'dinner', 'lunch', 'breakfast'],
            'travel': ['travel', 'trip', 'vacation', 'hotel', 'flight', 'beach', 'mountain'],
            'fitness': ['workout', 'gym', 'fitness', 'exercise', 'running', 'yoga'],
            'fashion': ['fashion', 'outfit', 'style', 'clothing', 'makeup', 'beauty'],
            'tech': ['technology', 'tech', 'software', 'app', 'gadget', 'device'],
            'music': ['music', 'song', 'concert', 'artist', 'band', 'performance'],
            'gaming': ['game', 'gaming', 'gamer', 'playstation', 'xbox', 'pc'],
            'education': ['tutorial', 'learn', 'education', 'teaching', 'course', 'lesson'],
            'comedy': ['funny', 'comedy', 'humor', 'laugh', 'joke', 'meme'],
            'diy': ['diy', 'craft', 'handmade', 'project', 'build', 'create'],
        }

    def detect_dates(self, text: str) -> List[str]:
        """
        Detect dates in text.

        Args:
            text: Input text

        Returns:
            List of detected dates in ISO format
        """
        dates = []

        try:
            # Use dateparser for flexible date detection
            words = text.split()
            for i in range(len(words)):
                # Try combinations of 1-4 consecutive words
                for window in range(1, min(5, len(words) - i + 1)):
                    phrase = ' '.join(words[i:i + window])
                    parsed_date = dateparser.parse(phrase, settings={'STRICT_PARSING': False})

                    if parsed_date:
                        date_str = parsed_date.strftime('%Y-%m-%d')
                        if date_str not in dates:
                            dates.append(date_str)

            # Also detect ISO format dates with regex
            iso_pattern = r'\b\d{4}-\d{2}-\d{2}\b'
            iso_matches = re.findall(iso_pattern, text)
            for match in iso_matches:
                if match not in dates:
                    dates.append(match)

            logger.info(f"Detected {len(dates)} dates")
            return dates

        except Exception as e:
            logger.warning(f"Date detection failed: {e}")
            return []

    def detect_locations(self, text: str) -> List[str]:
        """
        Detect location names in text using NER.

        Args:
            text: Input text

        Returns:
            List of detected locations
        """
        locations = []

        if self.nlp is None:
            logger.warning("spaCy model not available for location detection")
            return locations

        try:
            doc = self.nlp(text)

            # Extract GPE (geopolitical entities) and LOC (locations)
            for ent in doc.ents:
                if ent.label_ in ['GPE', 'LOC']:
                    if ent.text not in locations:
                        locations.append(ent.text)

            logger.info(f"Detected {len(locations)} locations")
            return locations

        except Exception as e:
            logger.warning(f"Location detection failed: {e}")
            return []

    def generate_tags(self, text: str) -> List[str]:
        """
        Generate relevant tags based on text content.

        Args:
            text: Input text

        Returns:
            List of relevant tags
        """
        tags = []
        text_lower = text.lower()

        try:
            # Check for category keywords
            for category, keywords in self.tag_categories.items():
                for keyword in keywords:
                    if keyword in text_lower:
                        if category not in tags:
                            tags.append(category)
                        break

            # Extract hashtags if present
            hashtags = re.findall(r'#(\w+)', text)
            for hashtag in hashtags:
                clean_tag = hashtag.lower()
                if clean_tag not in tags:
                    tags.append(clean_tag)

            # Use NER to add entity-based tags
            if self.nlp:
                doc = self.nlp(text)
                for ent in doc.ents:
                    if ent.label_ in ['PERSON', 'ORG', 'PRODUCT', 'EVENT']:
                        clean_tag = ent.text.lower().replace(' ', '_')
                        if clean_tag not in tags and len(tags) < 20:
                            tags.append(clean_tag)

            logger.info(f"Generated {len(tags)} tags")
            return tags[:15]  # Limit to 15 tags

        except Exception as e:
            logger.warning(f"Tag generation failed: {e}")
            return tags

    def process_text(self, transcribed_text: str, extracted_text: str) -> Dict:
        """
        Process both transcribed and extracted text for entities.

        Args:
            transcribed_text: Text from speech-to-text
            extracted_text: Text from OCR

        Returns:
            dict with 'dates', 'locations', and 'tags'
        """
        # Combine texts
        combined_text = f"{transcribed_text}\n{extracted_text}"

        # Detect entities
        dates = self.detect_dates(combined_text)
        locations = self.detect_locations(combined_text)
        tags = self.generate_tags(combined_text)

        return {
            'dates': dates,
            'locations': locations,
            'tags': tags
        }
