from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from enum import Enum


class ProcessingStatus(str, Enum):
    PENDING = "pending"
    DOWNLOADING = "downloading"
    TRANSCRIBING = "transcribing"
    ANALYZING = "analyzing"
    CLIPPING = "clipping"
    CAPTIONING = "captioning"
    COMPLETED = "completed"
    FAILED = "failed"


class CaptionStyle(str, Enum):
    CLASSIC = "classic"
    BOLD = "bold"
    MINIMAL = "minimal"
    NEON = "neon"
    SHADOW = "shadow"


class VideoInput(BaseModel):
    url: HttpUrl
    title: Optional[str] = None


class BatchInput(BaseModel):
    urls: List[HttpUrl]


class ViralMoment(BaseModel):
    start_time: float
    end_time: float
    score: float
    reason: str
    transcript_segment: str
    hook_type: str  # "emotional_peak", "key_insight", "hook", "controversial", "funny"


class TranscriptSegment(BaseModel):
    start: float
    end: float
    text: str


class ClipOutput(BaseModel):
    clip_id: str
    file_path: str
    duration: float
    viral_moment: ViralMoment
    caption_file: Optional[str] = None
    thumbnail: Optional[str] = None


class ProcessingJob(BaseModel):
    job_id: str
    video_url: str
    status: ProcessingStatus
    progress: int = 0
    message: str = ""
    clips: List[ClipOutput] = []
    error: Optional[str] = None


class ClipRequest(BaseModel):
    video_url: HttpUrl
    max_clips: int = 5
    min_duration: int = 15
    max_duration: int = 60
    caption_style: CaptionStyle = CaptionStyle.BOLD
    auto_crop: bool = True


class JobResponse(BaseModel):
    job_id: str
    status: ProcessingStatus
    message: str
