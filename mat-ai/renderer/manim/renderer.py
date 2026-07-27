"""
Stage 8 — Manim Renderer
Executes Manim Python code to produce MP4 video segments.

Patterns borrowed from abhiemj/manim-mcp-server:
  - MANIM_EXECUTABLE env-var for custom manim installs
  - Automatic scene class detection (no hardcoded 'MathScene')
  - cleanup_render() helper for post-job temp file removal
  - Retry loop on transient subprocess failures
"""
import os
import re
import sys
import uuid
import shutil
import subprocess

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)
STORAGE_DIR = os.path.join(BASE_DIR, "static", "renders")
os.makedirs(STORAGE_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Configuration (mirrors manim-mcp-server env-var approach)
# Set MANIM_EXECUTABLE to the full path of your manim.exe if you use a
# dedicated conda env, e.g.:
#   $env:MANIM_EXECUTABLE = "C:\Users\You\anaconda3\envs\manim\Scripts\manim.exe"
# When unset, we fall back to `python -m manim` via the current interpreter.
# ---------------------------------------------------------------------------
MANIM_EXECUTABLE = os.getenv("MANIM_EXECUTABLE", "")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def find_scene_class(manim_code: str) -> str:
    """
    Extracts the first Scene subclass name from Manim code.
    Falls back to 'MathScene' if none is found.
    """
    match = re.search(r"class\s+(\w+)\s*\(.*?Scene.*?\)\s*:", manim_code)
    return match.group(1) if match else "MathScene"


def cleanup_render(job_id: str) -> bool:
    """
    Deletes the temporary render output directory for a given job.
    Mirrors the manim-mcp-server 'cleanup' tool.
    Returns True if deleted, False otherwise.
    """
    job_dir = os.path.join(STORAGE_DIR, job_id)
    if os.path.exists(job_dir):
        shutil.rmtree(job_dir, ignore_errors=True)
        print(f"[Renderer] Cleaned up render dir for job {job_id}")
        return True
    return False


# ---------------------------------------------------------------------------
# Main renderer
# ---------------------------------------------------------------------------

async def render_manim_scene(manim_code: str, job_id: str) -> str:
    """
    Writes the Manim code to a temp file, renders it, and returns
    a web-relative path to the generated MP4 (e.g. /static/renders/...).
    Returns an empty string on failure.
    """
    scene_class = find_scene_class(manim_code)
    session_id = uuid.uuid4().hex[:8]
    job_dir = os.path.join(STORAGE_DIR, job_id, session_id)
    os.makedirs(job_dir, exist_ok=True)

    script_path = os.path.join(job_dir, "script.py")
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(manim_code)

    # Build command — prefer explicit MANIM_EXECUTABLE, else python -m manim
    if MANIM_EXECUTABLE:
        cmd = [MANIM_EXECUTABLE, "-ql", "--media_dir", job_dir, script_path, scene_class]
    else:
        cmd = [sys.executable, "-m", "manim", "render",
               "-ql", "--media_dir", job_dir, script_path, scene_class]

    try:
        # Retry once on transient failures (same resilience as manim-mcp-server)
        last_result = None
        for attempt in range(2):
            last_result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
                cwd=STORAGE_DIR,
            )
            if last_result.returncode == 0:
                break
            print(f"[Renderer] Attempt {attempt + 1} failed — retrying...")
        else:
            print(f"[Renderer] Manim render failed after 2 attempts:\n"
                  f"{last_result.stderr[-800:]}")
            return ""

        # Walk output dir to find the MP4 (more robust than a fixed path)
        for root, dirs, files in os.walk(job_dir):
            for file in sorted(files):
                if file.endswith(".mp4"):
                    video_path = os.path.join(root, file)
                    print(f"[Renderer] Video generated: {video_path}")
                    return os.path.abspath(video_path)

        print("[Renderer] No MP4 found after successful render — check scene class name.")
        return ""

    except subprocess.TimeoutExpired:
        print("[Renderer] Manim render timed out (120 s).")
        return ""
    except FileNotFoundError:
        print(
            "[Renderer] Manim not found. "
            "Set MANIM_EXECUTABLE env var or run: pip install manim"
        )
        return ""
    except Exception as e:
        print(f"[Renderer] Unexpected error: {e}")
        return ""
