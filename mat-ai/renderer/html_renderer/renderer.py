import os
import uuid
import json
import asyncio
from playwright.async_api import async_playwright
import subprocess

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
STORAGE_DIR = os.path.join(BASE_DIR, "static", "renders")
TEMPLATE_DIR = os.path.join(BASE_DIR, "static", "renderer_template")
os.makedirs(STORAGE_DIR, exist_ok=True)

async def render_html_scene(storyboard_json: str, job_id: str) -> str:
    """
    Renders HTML animation to MP4 using Playwright and FFmpeg.
    """
    import subprocess, sys
    
    scene_id = uuid.uuid4().hex[:8]
    output_dir = os.path.join(STORAGE_DIR, f"output_{job_id}")
    os.makedirs(output_dir, exist_ok=True)
    mp4_path = os.path.join(output_dir, f"scene_{scene_id}.mp4")

    worker_script = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "playwright_render_worker.py")
    cmd = [
        sys.executable,
        worker_script,
        "--mode", "scene_to_mp4",
        "--storyboard", storyboard_json,
        "--job-id", job_id,
        "--template-dir", TEMPLATE_DIR,
        "--storage-dir", STORAGE_DIR,
        "--mp4-path", mp4_path
    ]
    try:
        print(f"[renderer.py] Launching worker: {' '.join(cmd)}")
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, lambda: subprocess.run(cmd, capture_output=True, text=True, check=True))
        print(f"[renderer.py] Worker finished successfully.")
        
        relative_path = os.path.relpath(mp4_path, BASE_DIR)
        web_path = "/" + relative_path.replace("\\", "/")
        return web_path
    except Exception as e:
        import traceback
        with open("playwright_error.log", "w") as f:
            f.write(f"Playwright rendering failed:\n{traceback.format_exc()}")
        print(f"[renderer.py] Worker execution failed: {e}")
        if hasattr(e, 'stderr') and e.stderr:
            print(f"[renderer.py] Worker stderr:\n{e.stderr}")
        return ""
