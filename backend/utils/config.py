import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"

# Directory configurations
VIDEO_OUTPUT_DIR = Path(os.getenv("VIDEO_OUTPUT_DIR", OUTPUT_DIR / "videos"))
CLIPS_OUTPUT_DIR = Path(os.getenv("CLIPS_OUTPUT_DIR", OUTPUT_DIR / "clips"))
TRANSCRIPTS_OUTPUT_DIR = Path(os.getenv("TRANSCRIPTS_OUTPUT_DIR", OUTPUT_DIR / "transcripts"))

# Ensure directories exist
VIDEO_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CLIPS_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
TRANSCRIPTS_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Whisper configuration
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")

# Redis configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# API configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))

# Video processing defaults
DEFAULT_MIN_CLIP_DURATION = 15  # seconds
DEFAULT_MAX_CLIP_DURATION = 60  # seconds
DEFAULT_MAX_CLIPS = 5
TARGET_ASPECT_RATIO = (9, 16)  # TikTok vertical format
