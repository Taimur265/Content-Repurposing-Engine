import os
from pathlib import Path
from typing import List, Dict, Any
from models.schemas import TranscriptSegment, CaptionStyle
from utils.config import CLIPS_OUTPUT_DIR


class CaptionGenerator:
    """Service for generating TikTok-style captions."""

    # TikTok-inspired caption styles
    STYLES = {
        CaptionStyle.CLASSIC: {
            'fontname': 'Arial',
            'fontsize': 48,
            'primary_color': '&HFFFFFF',  # White
            'outline_color': '&H000000',  # Black
            'outline': 3,
            'shadow': 0,
            'bold': 0,
            'alignment': 2,  # Bottom center
            'margin_v': 100,
        },
        CaptionStyle.BOLD: {
            'fontname': 'Impact',
            'fontsize': 56,
            'primary_color': '&HFFFFFF',  # White
            'outline_color': '&H000000',  # Black
            'outline': 4,
            'shadow': 2,
            'bold': 1,
            'alignment': 2,
            'margin_v': 80,
        },
        CaptionStyle.MINIMAL: {
            'fontname': 'Helvetica Neue',
            'fontsize': 42,
            'primary_color': '&HFFFFFF',
            'outline_color': '&H80000000',  # Semi-transparent black
            'outline': 0,
            'shadow': 3,
            'bold': 0,
            'alignment': 2,
            'margin_v': 120,
        },
        CaptionStyle.NEON: {
            'fontname': 'Arial Black',
            'fontsize': 52,
            'primary_color': '&H00FFFF',  # Cyan
            'outline_color': '&HFF00FF',  # Magenta
            'outline': 3,
            'shadow': 0,
            'bold': 1,
            'alignment': 2,
            'margin_v': 90,
        },
        CaptionStyle.SHADOW: {
            'fontname': 'Montserrat',
            'fontsize': 50,
            'primary_color': '&HFFFFFF',
            'outline_color': '&H000000',
            'outline': 0,
            'shadow': 4,
            'bold': 1,
            'alignment': 2,
            'margin_v': 100,
        }
    }

    def __init__(self, output_dir: Path = CLIPS_OUTPUT_DIR):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_ass_captions(
        self,
        segments: List[TranscriptSegment],
        clip_id: str,
        start_offset: float,
        end_time: float,
        style: CaptionStyle = CaptionStyle.BOLD,
        video_width: int = 1080,
        video_height: int = 1920,
        words_per_line: int = 4
    ) -> str:
        """
        Generate ASS subtitle file for a clip.

        Args:
            segments: List of transcript segments
            clip_id: Identifier for the clip
            start_offset: Start time of clip in original video
            end_time: End time of clip in original video
            style: Caption style to use
            video_width: Video width for positioning
            video_height: Video height for positioning
            words_per_line: Maximum words per caption line

        Returns:
            Path to generated ASS file
        """
        output_path = self.output_dir / f"{clip_id}_captions.ass"
        style_config = self.STYLES[style]

        # Generate ASS header
        ass_content = self._generate_ass_header(
            video_width, video_height, style_config
        )

        # Filter and adjust segments for the clip
        clip_segments = []
        for segment in segments:
            # Check if segment overlaps with clip
            if segment.end > start_offset and segment.start < end_time:
                # Adjust timing relative to clip start
                adj_start = max(0, segment.start - start_offset)
                adj_end = min(end_time - start_offset, segment.end - start_offset)

                clip_segments.append({
                    'start': adj_start,
                    'end': adj_end,
                    'text': segment.text
                })

        # Generate dialogue events with word-by-word animation
        events = self._generate_dialogue_events(clip_segments, words_per_line)
        ass_content += events

        # Write ASS file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(ass_content)

        return str(output_path)

    def _generate_ass_header(
        self,
        width: int,
        height: int,
        style_config: Dict[str, Any]
    ) -> str:
        """Generate ASS file header with style definitions."""
        return f"""[Script Info]
Title: TikTok Captions
ScriptType: v4.00+
WrapStyle: 0
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{style_config['fontname']},{style_config['fontsize']},{style_config['primary_color']},&H000000FF,{style_config['outline_color']},&H80000000,{style_config['bold']},0,0,0,100,100,0,0,1,{style_config['outline']},{style_config['shadow']},{style_config['alignment']},40,40,{style_config['margin_v']},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    def _generate_dialogue_events(
        self,
        segments: List[Dict[str, Any]],
        words_per_line: int
    ) -> str:
        """Generate dialogue events for subtitles."""
        events = []

        for segment in segments:
            text = segment['text'].strip()
            start = segment['start']
            end = segment['end']

            # Split text into words
            words = text.split()

            if len(words) <= words_per_line:
                # Single line caption
                start_str = self._format_ass_time(start)
                end_str = self._format_ass_time(end)
                # Clean text for ASS format
                clean_text = text.replace('\\', '\\\\').replace('{', '\\{').replace('}', '\\}')
                events.append(
                    f"Dialogue: 0,{start_str},{end_str},Default,,0,0,0,,{clean_text}"
                )
            else:
                # Split into multiple lines
                duration = end - start
                word_duration = duration / len(words)

                for i in range(0, len(words), words_per_line):
                    chunk_words = words[i:i + words_per_line]
                    chunk_text = ' '.join(chunk_words)

                    chunk_start = start + (i * word_duration)
                    chunk_end = min(
                        start + ((i + len(chunk_words)) * word_duration),
                        end
                    )

                    start_str = self._format_ass_time(chunk_start)
                    end_str = self._format_ass_time(chunk_end)
                    clean_text = chunk_text.replace('\\', '\\\\').replace('{', '\\{').replace('}', '\\}')

                    events.append(
                        f"Dialogue: 0,{start_str},{end_str},Default,,0,0,0,,{clean_text}"
                    )

        return '\n'.join(events)

    def _format_ass_time(self, seconds: float) -> str:
        """Format time for ASS subtitle format (H:MM:SS.CC)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        centisecs = int((seconds % 1) * 100)
        return f"{hours}:{minutes:02d}:{secs:02d}.{centisecs:02d}"

    def generate_srt_captions(
        self,
        segments: List[TranscriptSegment],
        clip_id: str,
        start_offset: float,
        end_time: float
    ) -> str:
        """
        Generate SRT subtitle file as alternative format.

        Args:
            segments: List of transcript segments
            clip_id: Identifier for the clip
            start_offset: Start time of clip in original video
            end_time: End time of clip in original video

        Returns:
            Path to generated SRT file
        """
        output_path = self.output_dir / f"{clip_id}_captions.srt"
        srt_content = []
        index = 1

        for segment in segments:
            # Check if segment overlaps with clip
            if segment.end > start_offset and segment.start < end_time:
                # Adjust timing relative to clip start
                adj_start = max(0, segment.start - start_offset)
                adj_end = min(end_time - start_offset, segment.end - start_offset)

                start_str = self._format_srt_time(adj_start)
                end_str = self._format_srt_time(adj_end)

                srt_content.append(f"{index}")
                srt_content.append(f"{start_str} --> {end_str}")
                srt_content.append(segment.text.strip())
                srt_content.append("")

                index += 1

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(srt_content))

        return str(output_path)

    def _format_srt_time(self, seconds: float) -> str:
        """Format time for SRT subtitle format (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
