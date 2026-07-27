"""
MAT AI — FastAPI Gateway
The main entry point for the new multi-agent pipeline.
"""
import sys
import os
import json
import uuid
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# Ensure mat-ai is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from orchestrator import run_pipeline

app = FastAPI(
    title="MAT AI",
    description="Multi-LLM Mathematical Reasoning & Video Generation Platform",
    version="2.0.0"
)

# CORS — allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request Models ──────────────────────────────────────────────────

class SolveRequest(BaseModel):
    question: str
    user_id: str = "anonymous"
    generate_video: bool = False


# ── Routes ──────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "name": "MAT AI",
        "version": "2.0.0",
        "status": "running",
        "endpoints": {
            "solve": "POST /api/v1/solve",
            "health": "GET /api/v1/health"
        }
    }


@app.get("/api/v1/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.post("/api/v1/solve")
async def solve_endpoint(req: SolveRequest):
    """
    Main solve endpoint. Runs the full pipeline.
    """
    if not req.question or not req.question.strip():
        raise HTTPException(status_code=400, detail="Question is required.")

    job_id = uuid.uuid4().hex[:10]

    try:
        result = await run_pipeline(
            question=req.question.strip(),
            user_id=req.user_id,
            job_id=job_id
        )
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")


@app.get("/api/v1/video/{filename}")
async def serve_video(filename: str):
    """Serve a generated video file."""
    video_dir = os.path.join(os.path.dirname(__file__), "storage", "videos")
    video_path = os.path.join(video_dir, filename)
    if os.path.exists(video_path):
        return FileResponse(video_path, media_type="video/mp4")
    raise HTTPException(status_code=404, detail="Video not found.")


# ── Run ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    print("\n" + "=" * 50)
    print("  MAT AI v2.0.0 — Multi-LLM Pipeline")
    print("  Starting on http://localhost:8000")
    print("=" * 50 + "\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
