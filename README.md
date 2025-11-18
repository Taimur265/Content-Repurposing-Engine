# Content Repurposing Engine

Automatically convert long-form YouTube content into TikTok-ready short clips with AI-powered viral moment detection.

## Features

- **Transcript Extraction**: Download YouTube videos and extract transcripts using yt-dlp and OpenAI Whisper
- **Viral Moment Detection**: AI-powered identification of hooks, emotional peaks, and key insights
- **Smart Clipping**: Automatic clip generation with optimal 9:16 aspect ratio for TikTok/Reels
- **Caption Generation**: TikTok-style captions with multiple font/style options
- **Batch Processing**: Process multiple videos simultaneously
- **React Dashboard**: Modern UI for managing and previewing clips

## Tech Stack

### Backend
- **Python 3.10+**
- **FastAPI** - High-performance API framework
- **yt-dlp** - YouTube video downloading
- **OpenAI Whisper** - Speech-to-text transcription
- **OpenAI GPT-4** - Viral moment analysis
- **FFmpeg** - Video processing and manipulation

### Frontend
- **React 18** - UI framework
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Axios** - HTTP client
- **Lucide React** - Icons

## Project Structure

```
Content-Repurposing-Engine/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example           # Environment variables template
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py         # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── downloader.py      # YouTube download service
│   │   ├── transcriber.py     # Whisper transcription
│   │   ├── viral_detector.py  # AI viral moment detection
│   │   ├── video_processor.py # FFmpeg video processing
│   │   ├── caption_generator.py # TikTok caption styles
│   │   └── pipeline.py        # Main processing pipeline
│   ├── utils/
│   │   ├── __init__.py
│   │   └── config.py          # Configuration management
│   └── output/
│       ├── videos/            # Downloaded videos
│       ├── clips/             # Generated clips
│       └── transcripts/       # Saved transcripts
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── index.html
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       ├── index.css
│       └── components/
│           ├── VideoInput.jsx
│           ├── ProcessingStatus.jsx
│           └── ClipGallery.jsx
└── README.md
```

## Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- FFmpeg installed and in PATH
- OpenAI API key (for GPT-4 viral detection)

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Copy the environment template and configure:
```bash
cp .env.example .env
```

5. Edit `.env` with your settings:
```env
OPENAI_API_KEY=your_openai_api_key_here
WHISPER_MODEL=base  # Options: tiny, base, small, medium, large
```

6. Start the backend server:
```bash
python main.py
# Or with uvicorn:
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

4. Open http://localhost:3000 in your browser

## Usage

### Web Dashboard

1. Open the dashboard at http://localhost:3000
2. Enter a YouTube URL or multiple URLs for batch processing
3. Configure options:
   - Max clips to generate (1-10)
   - Clip duration range (15-180 seconds)
   - Caption style (Classic, Bold, Minimal, Neon, Shadow)
   - Auto-crop to 9:16 aspect ratio
4. Click "Generate Clips" and monitor progress
5. Preview and download generated clips

### API Endpoints

#### Start Processing
```bash
POST /api/process
{
  "video_url": "https://youtube.com/watch?v=...",
  "max_clips": 5,
  "min_duration": 15,
  "max_duration": 60,
  "caption_style": "bold",
  "auto_crop": true
}
```

#### Check Job Status
```bash
GET /api/jobs/{job_id}
```

#### Batch Processing
```bash
POST /api/batch
{
  "urls": [
    "https://youtube.com/watch?v=...",
    "https://youtube.com/watch?v=..."
  ]
}
```

#### Get Video Info
```bash
GET /api/video-info?url=https://youtube.com/watch?v=...
```

#### Download Clip
```bash
GET /api/clips/{clip_id}/download
```

## Caption Styles

| Style | Description |
|-------|-------------|
| **Classic** | Clean white text with black outline |
| **Bold** | Impact font with heavy shadow |
| **Minimal** | Subtle text with soft shadow |
| **Neon** | Cyan/magenta cyberpunk style |
| **Shadow** | Bold text with dramatic shadow |

## Viral Moment Detection

The engine identifies viral-worthy moments based on:

- **Hooks** - Attention-grabbing openers
- **Emotional Peaks** - High-energy or emotional moments
- **Key Insights** - "Aha" moments and valuable information
- **Controversial** - Thought-provoking statements
- **Funny** - Entertaining segments

Each moment is scored (0-100) based on viral potential.

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for GPT-4 | Required |
| `WHISPER_MODEL` | Whisper model size | `base` |
| `VIDEO_OUTPUT_DIR` | Downloaded videos path | `output/videos` |
| `CLIPS_OUTPUT_DIR` | Generated clips path | `output/clips` |
| `TRANSCRIPTS_OUTPUT_DIR` | Transcripts path | `output/transcripts` |
| `API_HOST` | API host | `0.0.0.0` |
| `API_PORT` | API port | `8000` |

### Whisper Models

| Model | Parameters | Speed | Accuracy |
|-------|------------|-------|----------|
| tiny | 39M | Fastest | Lower |
| base | 74M | Fast | Good |
| small | 244M | Medium | Better |
| medium | 769M | Slow | High |
| large | 1550M | Slowest | Highest |

## Development

### Running Tests
```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

### Building for Production
```bash
# Frontend
cd frontend
npm run build
```

## Troubleshooting

### Common Issues

1. **FFmpeg not found**: Ensure FFmpeg is installed and in your PATH
   ```bash
   # Ubuntu/Debian
   sudo apt install ffmpeg

   # macOS
   brew install ffmpeg

   # Windows
   choco install ffmpeg
   ```

2. **Whisper model download fails**: Check internet connection and disk space

3. **OpenAI API errors**: Verify your API key and billing status

4. **Video download fails**: Some videos may be geo-restricted or private

## License

MIT License

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Acknowledgments

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - YouTube downloading
- [OpenAI Whisper](https://github.com/openai/whisper) - Speech recognition
- [FFmpeg](https://ffmpeg.org/) - Video processing
