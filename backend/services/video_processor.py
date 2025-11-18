import subprocess
import json
import os
import uuid
from pathlib import Path
from typing import Dict, Any, Tuple, Optional
from utils.config import CLIPS_OUTPUT_DIR, TARGET_ASPECT_RATIO
from models.schemas import ViralMoment


class VideoProcessor:
    """Service for processing video clips using FFmpeg."""

    def __init__(self, output_dir: Path = CLIPS_OUTPUT_DIR):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.target_ratio = TARGET_ASPECT_RATIO  # (9, 16) for TikTok

    def get_video_info(self, video_path: str) -> Dict[str, Any]:
        """Get video metadata using ffprobe."""
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            video_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        info = json.loads(result.stdout)

        # Extract video stream info
        video_stream = None
        for stream in info.get('streams', []):
            if stream['codec_type'] == 'video':
                video_stream = stream
                break

        if video_stream:
            return {
                'width': int(video_stream.get('width', 1920)),
                'height': int(video_stream.get('height', 1080)),
                'duration': float(info['format'].get('duration', 0)),
                'fps': eval(video_stream.get('r_frame_rate', '30/1')),
                'codec': video_stream.get('codec_name', 'h264')
            }

        return {
            'width': 1920,
            'height': 1080,
            'duration': 0,
            'fps': 30,
            'codec': 'h264'
        }

    def calculate_crop_dimensions(
        self,
        src_width: int,
        src_height: int,
        target_width: int = 1080,
        target_height: int = 1920
    ) -> Tuple[int, int, int, int]:
        """
        Calculate crop dimensions to achieve target aspect ratio.

        Returns:
            Tuple of (crop_width, crop_height, x_offset, y_offset)
        """
        src_ratio = src_width / src_height
        target_ratio = target_width / target_height

        if src_ratio > target_ratio:
            # Source is wider - crop sides
            crop_height = src_height
            crop_width = int(src_height * target_ratio)
            x_offset = (src_width - crop_width) // 2
            y_offset = 0
        else:
            # Source is taller - crop top/bottom
            crop_width = src_width
            crop_height = int(src_width / target_ratio)
            x_offset = 0
            y_offset = (src_height - crop_height) // 2

        return crop_width, crop_height, x_offset, y_offset

    def create_clip(
        self,
        video_path: str,
        moment: ViralMoment,
        video_id: str,
        auto_crop: bool = True,
        output_width: int = 1080,
        output_height: int = 1920
    ) -> Dict[str, Any]:
        """
        Create a clip from the video for a specific viral moment.

        Args:
            video_path: Path to source video
            moment: ViralMoment with start/end times
            video_id: Video identifier for output naming
            auto_crop: Whether to crop to 9:16 aspect ratio
            output_width: Output video width
            output_height: Output video height

        Returns:
            Dictionary with clip information
        """
        clip_id = f"{video_id}_{str(uuid.uuid4())[:8]}"
        output_path = self.output_dir / f"{clip_id}.mp4"

        # Get source video dimensions
        video_info = self.get_video_info(video_path)
        src_width = video_info['width']
        src_height = video_info['height']

        # Build FFmpeg filter chain
        filters = []

        if auto_crop:
            # Calculate crop for 9:16 aspect ratio
            crop_w, crop_h, x, y = self.calculate_crop_dimensions(
                src_width, src_height, output_width, output_height
            )
            filters.append(f"crop={crop_w}:{crop_h}:{x}:{y}")

        # Scale to output dimensions
        filters.append(f"scale={output_width}:{output_height}")

        # Apply any color/quality enhancements
        filters.append("eq=brightness=0.03:saturation=1.1")

        filter_chain = ','.join(filters)

        # Build FFmpeg command
        cmd = [
            'ffmpeg',
            '-y',  # Overwrite output
            '-ss', str(moment.start_time),  # Start time
            '-i', video_path,
            '-t', str(moment.end_time - moment.start_time),  # Duration
            '-vf', filter_chain,
            '-c:v', 'libx264',
            '-preset', 'medium',
            '-crf', '23',
            '-c:a', 'aac',
            '-b:a', '128k',
            '-movflags', '+faststart',
            str(output_path)
        ]

        # Execute FFmpeg
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            raise Exception(f"FFmpeg error: {result.stderr}")

        # Generate thumbnail
        thumbnail_path = self._generate_thumbnail(
            str(output_path),
            clip_id,
            moment.end_time - moment.start_time
        )

        return {
            'clip_id': clip_id,
            'file_path': str(output_path),
            'thumbnail': thumbnail_path,
            'duration': moment.end_time - moment.start_time,
            'width': output_width,
            'height': output_height,
            'viral_moment': moment
        }

    def _generate_thumbnail(
        self,
        video_path: str,
        clip_id: str,
        duration: float
    ) -> str:
        """Generate a thumbnail from the middle of the clip."""
        thumbnail_path = self.output_dir / f"{clip_id}_thumb.jpg"
        timestamp = duration / 2

        cmd = [
            'ffmpeg',
            '-y',
            '-ss', str(timestamp),
            '-i', video_path,
            '-vframes', '1',
            '-q:v', '2',
            str(thumbnail_path)
        ]

        subprocess.run(cmd, capture_output=True)
        return str(thumbnail_path)

    def add_captions_to_video(
        self,
        video_path: str,
        caption_file: str,
        output_suffix: str = "_captioned"
    ) -> str:
        """
        Burn captions into video.

        Args:
            video_path: Path to input video
            caption_file: Path to ASS subtitle file
            output_suffix: Suffix for output filename

        Returns:
            Path to captioned video
        """
        input_path = Path(video_path)
        output_path = input_path.parent / f"{input_path.stem}{output_suffix}.mp4"

        cmd = [
            'ffmpeg',
            '-y',
            '-i', video_path,
            '-vf', f"ass={caption_file}",
            '-c:v', 'libx264',
            '-preset', 'medium',
            '-crf', '23',
            '-c:a', 'copy',
            str(output_path)
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            raise Exception(f"FFmpeg caption error: {result.stderr}")

        return str(output_path)

    def cleanup_clip(self, clip_path: str) -> None:
        """Remove a clip and its thumbnail."""
        if os.path.exists(clip_path):
            os.remove(clip_path)

        # Remove thumbnail
        thumb_path = clip_path.replace('.mp4', '_thumb.jpg')
        if os.path.exists(thumb_path):
            os.remove(thumb_path)
