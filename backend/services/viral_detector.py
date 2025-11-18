import json
import os
from typing import List, Dict, Any
from openai import OpenAI
from models.schemas import ViralMoment, TranscriptSegment
from utils.config import OPENAI_API_KEY, DEFAULT_MIN_CLIP_DURATION, DEFAULT_MAX_CLIP_DURATION


class ViralMomentDetector:
    """AI-powered service to identify viral moments in video transcripts."""

    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

    def detect_viral_moments(
        self,
        segments: List[TranscriptSegment],
        video_duration: float,
        max_clips: int = 5,
        min_duration: int = DEFAULT_MIN_CLIP_DURATION,
        max_duration: int = DEFAULT_MAX_CLIP_DURATION
    ) -> List[ViralMoment]:
        """
        Analyze transcript to find viral-worthy moments.

        Args:
            segments: List of transcript segments with timestamps
            video_duration: Total video duration in seconds
            max_clips: Maximum number of clips to generate
            min_duration: Minimum clip duration in seconds
            max_duration: Maximum clip duration in seconds

        Returns:
            List of ViralMoment objects sorted by score
        """
        if not self.client:
            # Fallback to rule-based detection if no API key
            return self._rule_based_detection(
                segments, video_duration, max_clips, min_duration, max_duration
            )

        # Prepare transcript for analysis
        transcript_text = self._prepare_transcript(segments)

        prompt = f"""Analyze this video transcript and identify the {max_clips} most viral-worthy moments for TikTok/Reels clips.

For each moment, provide:
1. Start and end timestamps (in seconds)
2. A viral score (0-100)
3. The type of hook (emotional_peak, key_insight, hook, controversial, funny)
4. Brief reason why it would go viral

Criteria for viral moments:
- Strong hooks that grab attention in first 3 seconds
- Emotional peaks (excitement, surprise, controversy)
- Key insights or "aha" moments
- Quotable or shareable statements
- Controversial or thought-provoking claims
- Funny or entertaining segments

Each clip should be between {min_duration} and {max_duration} seconds.
Video total duration: {video_duration} seconds.

TRANSCRIPT:
{transcript_text}

Respond in JSON format:
{{
    "viral_moments": [
        {{
            "start_time": 0.0,
            "end_time": 30.0,
            "score": 85,
            "reason": "Strong hook with surprising statistic",
            "hook_type": "hook",
            "transcript_segment": "The actual text from this segment..."
        }}
    ]
}}"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at identifying viral content moments. You understand TikTok trends, hooks, and what makes content shareable."
                    },
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7
            )

            result = json.loads(response.choices[0].message.content)

            viral_moments = []
            for moment in result.get('viral_moments', []):
                # Validate and adjust timestamps
                start = max(0, float(moment['start_time']))
                end = min(video_duration, float(moment['end_time']))

                # Ensure minimum duration
                if end - start < min_duration:
                    end = min(start + min_duration, video_duration)

                # Ensure maximum duration
                if end - start > max_duration:
                    end = start + max_duration

                viral_moments.append(ViralMoment(
                    start_time=start,
                    end_time=end,
                    score=float(moment['score']),
                    reason=moment['reason'],
                    hook_type=moment['hook_type'],
                    transcript_segment=moment.get('transcript_segment', '')
                ))

            # Sort by score and return top clips
            viral_moments.sort(key=lambda x: x.score, reverse=True)
            return viral_moments[:max_clips]

        except Exception as e:
            print(f"OpenAI API error: {e}")
            # Fallback to rule-based detection
            return self._rule_based_detection(
                segments, video_duration, max_clips, min_duration, max_duration
            )

    def _prepare_transcript(self, segments: List[TranscriptSegment]) -> str:
        """Format transcript with timestamps for analysis."""
        lines = []
        for segment in segments:
            timestamp = f"[{segment.start:.1f}s - {segment.end:.1f}s]"
            lines.append(f"{timestamp} {segment.text}")
        return '\n'.join(lines)

    def _rule_based_detection(
        self,
        segments: List[TranscriptSegment],
        video_duration: float,
        max_clips: int,
        min_duration: int,
        max_duration: int
    ) -> List[ViralMoment]:
        """
        Fallback rule-based viral moment detection.
        Uses keyword analysis and sentence structure patterns.
        """
        # Keywords that often indicate viral content
        hook_keywords = [
            'secret', 'never', 'always', 'mistake', 'truth', 'revealed',
            'shocking', 'amazing', 'incredible', 'unbelievable', 'crazy',
            'must', 'need', 'stop', 'wait', 'listen', 'watch',
            'why', 'how', 'what if', 'imagine', 'think about'
        ]

        emotional_keywords = [
            'love', 'hate', 'angry', 'happy', 'sad', 'excited',
            'frustrated', 'amazing', 'terrible', 'best', 'worst',
            'beautiful', 'ugly', 'perfect', 'disaster'
        ]

        insight_keywords = [
            'realize', 'understand', 'learn', 'discover', 'found',
            'research', 'study', 'data', 'science', 'fact',
            'actually', 'really', 'truth', 'proven'
        ]

        viral_moments = []

        # Analyze each segment
        for i, segment in enumerate(segments):
            text_lower = segment.text.lower()
            score = 0
            hook_type = "key_insight"
            reasons = []

            # Check for hook keywords
            hook_count = sum(1 for kw in hook_keywords if kw in text_lower)
            if hook_count > 0:
                score += hook_count * 10
                hook_type = "hook"
                reasons.append(f"{hook_count} hook keywords")

            # Check for emotional keywords
            emotional_count = sum(1 for kw in emotional_keywords if kw in text_lower)
            if emotional_count > 0:
                score += emotional_count * 8
                if emotional_count > hook_count:
                    hook_type = "emotional_peak"
                reasons.append(f"{emotional_count} emotional keywords")

            # Check for insight keywords
            insight_count = sum(1 for kw in insight_keywords if kw in text_lower)
            if insight_count > 0:
                score += insight_count * 7
                if insight_count > hook_count and insight_count > emotional_count:
                    hook_type = "key_insight"
                reasons.append(f"{insight_count} insight keywords")

            # Bonus for questions
            if '?' in segment.text:
                score += 5
                reasons.append("contains question")

            # Bonus for exclamations
            if '!' in segment.text:
                score += 3
                reasons.append("contains exclamation")

            # Bonus for numbers/statistics
            if any(char.isdigit() for char in segment.text):
                score += 4
                reasons.append("contains numbers")

            if score > 0:
                # Calculate clip boundaries
                start = segment.start
                end = segment.end

                # Extend to meet minimum duration by including adjacent segments
                j = i + 1
                while end - start < min_duration and j < len(segments):
                    end = segments[j].end
                    j += 1

                # Cap at maximum duration
                if end - start > max_duration:
                    end = start + max_duration

                # Ensure we don't exceed video duration
                end = min(end, video_duration)

                if end - start >= min_duration:
                    viral_moments.append(ViralMoment(
                        start_time=start,
                        end_time=end,
                        score=min(score, 100),
                        reason=', '.join(reasons) if reasons else "General interest",
                        hook_type=hook_type,
                        transcript_segment=segment.text
                    ))

        # Sort by score and remove overlapping clips
        viral_moments.sort(key=lambda x: x.score, reverse=True)

        # Remove overlapping moments
        filtered_moments = []
        for moment in viral_moments:
            overlaps = False
            for existing in filtered_moments:
                if (moment.start_time < existing.end_time and
                    moment.end_time > existing.start_time):
                    overlaps = True
                    break
            if not overlaps:
                filtered_moments.append(moment)
            if len(filtered_moments) >= max_clips:
                break

        return filtered_moments
