import uuid
import asyncio
from typing import Dict, Any, List, Optional
from pathlib import Path

from models.schemas import (
    ProcessingStatus, ClipOutput, ViralMoment,
    CaptionStyle, ProcessingJob
)
from services.downloader import YouTubeDownloader
from services.transcriber import TranscriptionService
from services.viral_detector import ViralMomentDetector
from services.video_processor import VideoProcessor
from services.caption_generator import CaptionGenerator
from utils.config import (
    DEFAULT_MIN_CLIP_DURATION,
    DEFAULT_MAX_CLIP_DURATION,
    DEFAULT_MAX_CLIPS
)


class ContentRepurposingPipeline:
    """Main pipeline for processing YouTube videos into TikTok clips."""

    def __init__(self):
        self.downloader = YouTubeDownloader()
        self.transcriber = TranscriptionService()
        self.viral_detector = ViralMomentDetector()
        self.video_processor = VideoProcessor()
        self.caption_generator = CaptionGenerator()

        # Job tracking
        self.jobs: Dict[str, ProcessingJob] = {}

    def create_job(self, video_url: str) -> str:
        """Create a new processing job."""
        job_id = str(uuid.uuid4())
        self.jobs[job_id] = ProcessingJob(
            job_id=job_id,
            video_url=video_url,
            status=ProcessingStatus.PENDING,
            progress=0,
            message="Job created"
        )
        return job_id

    def get_job(self, job_id: str) -> Optional[ProcessingJob]:
        """Get job status."""
        return self.jobs.get(job_id)

    def update_job(
        self,
        job_id: str,
        status: Optional[ProcessingStatus] = None,
        progress: Optional[int] = None,
        message: Optional[str] = None,
        clips: Optional[List[ClipOutput]] = None,
        error: Optional[str] = None
    ):
        """Update job status."""
        if job_id in self.jobs:
            job = self.jobs[job_id]
            if status:
                job.status = status
            if progress is not None:
                job.progress = progress
            if message:
                job.message = message
            if clips:
                job.clips = clips
            if error:
                job.error = error

    async def process_video(
        self,
        job_id: str,
        video_url: str,
        max_clips: int = DEFAULT_MAX_CLIPS,
        min_duration: int = DEFAULT_MIN_CLIP_DURATION,
        max_duration: int = DEFAULT_MAX_CLIP_DURATION,
        caption_style: CaptionStyle = CaptionStyle.BOLD,
        auto_crop: bool = True
    ) -> List[ClipOutput]:
        """
        Process a YouTube video through the full pipeline.

        Args:
            job_id: Job identifier for tracking
            video_url: YouTube video URL
            max_clips: Maximum number of clips to generate
            min_duration: Minimum clip duration
            max_duration: Maximum clip duration
            caption_style: Style for captions
            auto_crop: Whether to crop to 9:16

        Returns:
            List of generated clips
        """
        try:
            # Step 1: Download video
            self.update_job(
                job_id,
                status=ProcessingStatus.DOWNLOADING,
                progress=10,
                message="Downloading video from YouTube..."
            )

            video_id = str(uuid.uuid4())[:8]
            video_info = await asyncio.to_thread(
                self.downloader.download,
                video_url,
                video_id
            )

            video_path = video_info['file_path']
            video_duration = video_info['duration']

            # Step 2: Transcribe audio
            self.update_job(
                job_id,
                status=ProcessingStatus.TRANSCRIBING,
                progress=30,
                message="Transcribing audio with Whisper..."
            )

            transcript = await asyncio.to_thread(
                self.transcriber.transcribe,
                video_path,
                video_id
            )

            segments = transcript['segments']

            # Step 3: Detect viral moments
            self.update_job(
                job_id,
                status=ProcessingStatus.ANALYZING,
                progress=50,
                message="Analyzing for viral moments..."
            )

            viral_moments = await asyncio.to_thread(
                self.viral_detector.detect_viral_moments,
                segments,
                video_duration,
                max_clips,
                min_duration,
                max_duration
            )

            if not viral_moments:
                self.update_job(
                    job_id,
                    status=ProcessingStatus.FAILED,
                    error="No viral moments detected"
                )
                return []

            # Step 4: Create clips
            self.update_job(
                job_id,
                status=ProcessingStatus.CLIPPING,
                progress=60,
                message=f"Creating {len(viral_moments)} clips..."
            )

            clips = []
            for i, moment in enumerate(viral_moments):
                # Create the clip
                clip_info = await asyncio.to_thread(
                    self.video_processor.create_clip,
                    video_path,
                    moment,
                    video_id,
                    auto_crop
                )

                progress = 60 + int((i + 1) / len(viral_moments) * 20)
                self.update_job(
                    job_id,
                    progress=progress,
                    message=f"Created clip {i + 1}/{len(viral_moments)}"
                )

                clips.append(clip_info)

            # Step 5: Generate captions
            self.update_job(
                job_id,
                status=ProcessingStatus.CAPTIONING,
                progress=85,
                message="Generating captions..."
            )

            output_clips = []
            for clip_info in clips:
                moment = clip_info['viral_moment']

                # Generate caption file
                caption_file = await asyncio.to_thread(
                    self.caption_generator.generate_ass_captions,
                    segments,
                    clip_info['clip_id'],
                    moment.start_time,
                    moment.end_time,
                    caption_style
                )

                # Burn captions into video
                captioned_path = await asyncio.to_thread(
                    self.video_processor.add_captions_to_video,
                    clip_info['file_path'],
                    caption_file
                )

                output_clips.append(ClipOutput(
                    clip_id=clip_info['clip_id'],
                    file_path=captioned_path,
                    duration=clip_info['duration'],
                    viral_moment=moment,
                    caption_file=caption_file,
                    thumbnail=clip_info.get('thumbnail')
                ))

            # Cleanup original video
            self.downloader.cleanup(video_path)

            # Complete
            self.update_job(
                job_id,
                status=ProcessingStatus.COMPLETED,
                progress=100,
                message=f"Successfully generated {len(output_clips)} clips",
                clips=output_clips
            )

            return output_clips

        except Exception as e:
            self.update_job(
                job_id,
                status=ProcessingStatus.FAILED,
                error=str(e)
            )
            raise


# Global pipeline instance
pipeline = ContentRepurposingPipeline()
