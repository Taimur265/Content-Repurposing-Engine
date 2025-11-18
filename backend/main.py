import os
import asyncio
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from typing import List
from pathlib import Path

from models.schemas import (
    ClipRequest, JobResponse, ProcessingJob, ProcessingStatus,
    BatchInput, VideoInput
)
from services.pipeline import pipeline
from utils.config import API_HOST, API_PORT, CLIPS_OUTPUT_DIR

# Create FastAPI app
app = FastAPI(
    title="Content Repurposing Engine",
    description="Convert YouTube videos into TikTok-ready short clips",
    version="1.0.0"
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (clips)
if CLIPS_OUTPUT_DIR.exists():
    app.mount("/clips", StaticFiles(directory=str(CLIPS_OUTPUT_DIR)), name="clips")


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "message": "Content Repurposing Engine API",
        "status": "running",
        "version": "1.0.0"
    }


@app.post("/api/process", response_model=JobResponse)
async def process_video(request: ClipRequest, background_tasks: BackgroundTasks):
    """
    Start processing a YouTube video.

    Creates clips optimized for TikTok with:
    - 9:16 aspect ratio
    - AI-detected viral moments
    - Styled captions
    """
    # Create job
    job_id = pipeline.create_job(str(request.video_url))

    # Start processing in background
    background_tasks.add_task(
        pipeline.process_video,
        job_id,
        str(request.video_url),
        request.max_clips,
        request.min_duration,
        request.max_duration,
        request.caption_style,
        request.auto_crop
    )

    return JobResponse(
        job_id=job_id,
        status=ProcessingStatus.PENDING,
        message="Processing started"
    )


@app.get("/api/jobs/{job_id}", response_model=ProcessingJob)
async def get_job_status(job_id: str):
    """Get the status of a processing job."""
    job = pipeline.get_job(job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return job


@app.get("/api/jobs")
async def list_jobs():
    """List all processing jobs."""
    return {"jobs": list(pipeline.jobs.values())}


@app.post("/api/batch", response_model=List[JobResponse])
async def batch_process(request: BatchInput, background_tasks: BackgroundTasks):
    """
    Process multiple YouTube videos in batch.

    Each video will be processed independently and can be tracked
    by its own job_id.
    """
    responses = []

    for url in request.urls:
        job_id = pipeline.create_job(str(url))

        # Add each video processing to background tasks
        background_tasks.add_task(
            pipeline.process_video,
            job_id,
            str(url)
        )

        responses.append(JobResponse(
            job_id=job_id,
            status=ProcessingStatus.PENDING,
            message="Processing started"
        ))

    return responses


@app.get("/api/video-info")
async def get_video_info(url: str):
    """Get information about a YouTube video without downloading."""
    try:
        info = await asyncio.to_thread(
            pipeline.downloader.get_video_info,
            url
        )
        return info
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/clips/{clip_id}/download")
async def download_clip(clip_id: str):
    """Download a generated clip."""
    # Find the clip file
    clip_path = None

    # Check for captioned version first
    captioned_path = CLIPS_OUTPUT_DIR / f"{clip_id}_captioned.mp4"
    regular_path = CLIPS_OUTPUT_DIR / f"{clip_id}.mp4"

    if captioned_path.exists():
        clip_path = captioned_path
    elif regular_path.exists():
        clip_path = regular_path
    else:
        raise HTTPException(status_code=404, detail="Clip not found")

    return FileResponse(
        path=str(clip_path),
        media_type="video/mp4",
        filename=f"{clip_id}.mp4"
    )


@app.get("/api/clips/{clip_id}/thumbnail")
async def get_thumbnail(clip_id: str):
    """Get thumbnail for a clip."""
    thumb_path = CLIPS_OUTPUT_DIR / f"{clip_id}_thumb.jpg"

    if not thumb_path.exists():
        raise HTTPException(status_code=404, detail="Thumbnail not found")

    return FileResponse(
        path=str(thumb_path),
        media_type="image/jpeg"
    )


@app.delete("/api/jobs/{job_id}")
async def delete_job(job_id: str):
    """Delete a job and its associated clips."""
    job = pipeline.get_job(job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Delete clip files
    for clip in job.clips:
        if clip.file_path and os.path.exists(clip.file_path):
            os.remove(clip.file_path)
        if clip.caption_file and os.path.exists(clip.caption_file):
            os.remove(clip.caption_file)
        if clip.thumbnail and os.path.exists(clip.thumbnail):
            os.remove(clip.thumbnail)

    # Remove job from tracking
    del pipeline.jobs[job_id]

    return {"message": f"Job {job_id} deleted"}


@app.get("/api/caption-styles")
async def get_caption_styles():
    """Get available caption styles."""
    from models.schemas import CaptionStyle
    return {
        "styles": [style.value for style in CaptionStyle]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=API_HOST,
        port=API_PORT,
        reload=True
    )
