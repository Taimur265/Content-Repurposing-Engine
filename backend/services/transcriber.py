import whisper
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from utils.config import WHISPER_MODEL, TRANSCRIPTS_OUTPUT_DIR
from models.schemas import TranscriptSegment


class TranscriptionService:
    """Service for transcribing video audio using OpenAI Whisper."""

    def __init__(self, model_name: str = WHISPER_MODEL):
        self.model_name = model_name
        self.model = None
        self.output_dir = TRANSCRIPTS_OUTPUT_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _load_model(self):
        """Lazy load the Whisper model."""
        if self.model is None:
            self.model = whisper.load_model(self.model_name)
        return self.model

    def transcribe(self, video_path: str, video_id: str) -> Dict[str, Any]:
        """
        Transcribe a video file.

        Args:
            video_path: Path to the video file
            video_id: Unique identifier for the video

        Returns:
            Dictionary with full transcript and segments
        """
        model = self._load_model()

        # Transcribe with word-level timestamps
        result = model.transcribe(
            video_path,
            verbose=False,
            word_timestamps=True,
            task="transcribe"
        )

        # Process segments
        segments = []
        for segment in result.get('segments', []):
            segments.append(TranscriptSegment(
                start=segment['start'],
                end=segment['end'],
                text=segment['text'].strip()
            ))

        # Save transcript to file
        transcript_data = {
            'video_id': video_id,
            'text': result.get('text', ''),
            'language': result.get('language', 'en'),
            'segments': [s.model_dump() for s in segments]
        }

        transcript_path = self.output_dir / f"{video_id}_transcript.json"
        with open(transcript_path, 'w', encoding='utf-8') as f:
            json.dump(transcript_data, f, indent=2, ensure_ascii=False)

        return {
            'video_id': video_id,
            'full_text': result.get('text', ''),
            'language': result.get('language', 'en'),
            'segments': segments,
            'transcript_path': str(transcript_path)
        }

    def get_segments_in_range(
        self,
        segments: List[TranscriptSegment],
        start_time: float,
        end_time: float
    ) -> str:
        """
        Get transcript text for a specific time range.

        Args:
            segments: List of transcript segments
            start_time: Start time in seconds
            end_time: End time in seconds

        Returns:
            Combined text from segments in the time range
        """
        texts = []
        for segment in segments:
            # Check if segment overlaps with the time range
            if segment.end >= start_time and segment.start <= end_time:
                texts.append(segment.text)

        return ' '.join(texts)

    def load_transcript(self, video_id: str) -> Optional[Dict[str, Any]]:
        """Load a previously saved transcript."""
        transcript_path = self.output_dir / f"{video_id}_transcript.json"

        if transcript_path.exists():
            with open(transcript_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Convert segments back to TranscriptSegment objects
                data['segments'] = [
                    TranscriptSegment(**s) for s in data['segments']
                ]
                return data

        return None
