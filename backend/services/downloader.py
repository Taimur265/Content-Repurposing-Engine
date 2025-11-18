import yt_dlp
import os
import uuid
from pathlib import Path
from typing import Dict, Any, Optional
from utils.config import VIDEO_OUTPUT_DIR


class YouTubeDownloader:
    """Service for downloading YouTube videos using yt-dlp."""

    def __init__(self, output_dir: Path = VIDEO_OUTPUT_DIR):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def download(self, url: str, video_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Download a YouTube video.

        Args:
            url: YouTube video URL
            video_id: Optional custom video ID for the output file

        Returns:
            Dictionary with video info including file path
        """
        if not video_id:
            video_id = str(uuid.uuid4())[:8]

        output_template = str(self.output_dir / f"{video_id}.%(ext)s")

        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': output_template,
            'merge_output_format': 'mp4',
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Extract info first
            info = ydl.extract_info(url, download=False)

            # Download the video
            ydl.download([url])

            # Get the actual output file path
            video_path = self.output_dir / f"{video_id}.mp4"

            return {
                'video_id': video_id,
                'file_path': str(video_path),
                'title': info.get('title', 'Unknown'),
                'duration': info.get('duration', 0),
                'thumbnail': info.get('thumbnail', ''),
                'description': info.get('description', ''),
                'channel': info.get('uploader', 'Unknown'),
                'view_count': info.get('view_count', 0),
                'width': info.get('width', 1920),
                'height': info.get('height', 1080),
            }

    def get_video_info(self, url: str) -> Dict[str, Any]:
        """
        Get video information without downloading.

        Args:
            url: YouTube video URL

        Returns:
            Dictionary with video metadata
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            return {
                'title': info.get('title', 'Unknown'),
                'duration': info.get('duration', 0),
                'thumbnail': info.get('thumbnail', ''),
                'description': info.get('description', ''),
                'channel': info.get('uploader', 'Unknown'),
                'view_count': info.get('view_count', 0),
                'width': info.get('width', 1920),
                'height': info.get('height', 1080),
            }

    def cleanup(self, video_path: str) -> None:
        """Remove a downloaded video file."""
        if os.path.exists(video_path):
            os.remove(video_path)
