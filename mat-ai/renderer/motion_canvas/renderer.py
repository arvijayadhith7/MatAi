"""
Stage 8 — Motion Canvas Renderer
Executes Motion Canvas data configs to produce MP4 video segments.
"""
import os
import json
import subprocess
import shutil

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
VISUALS_DIR = os.path.join(BASE_DIR, "visuals")
STORAGE_DIR = os.path.join(BASE_DIR, "mat-ai", "storage", "videos")
os.makedirs(STORAGE_DIR, exist_ok=True)

async def render_motion_canvas_scene(scene_data: dict, job_id: str, scene_idx: int) -> str:
    """
    Writes data to visuals/scene-data.json, runs npm run render, and returns path to MP4 chunk.
    """
    print(f"[Motion Canvas] Rendering scene {scene_idx} for job {job_id}...")
    
    data_path = os.path.join(VISUALS_DIR, "scene-data.json")
    try:
        with open(data_path, "w", encoding="utf-8") as f:
            json.dump(scene_data, f, indent=2)
    except Exception as e:
        print(f"[Motion Canvas] Failed to write scene data: {e}")
        return ""
        
    try:
        # Run motion canvas render
        npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
        result = subprocess.run(
            [npm_cmd, "run", "render"],
            cwd=VISUALS_DIR,
            capture_output=True,
            text=True,
            check=False,
            timeout=120
        )
        
        if result.returncode != 0:
            print(f"[Motion Canvas] Render failed:\n{result.stderr}")
            return ""
            
        mp4_source = os.path.join(VISUALS_DIR, "output", "project.mp4")
        if os.path.exists(mp4_source):
            dest_filename = f"mc_{job_id}_{scene_idx}.mp4"
            dest_path = os.path.join(STORAGE_DIR, dest_filename)
            shutil.copy2(mp4_source, dest_path)
            print(f"[Motion Canvas] Video generated: {dest_path}")
            return dest_path
        else:
            print("[Motion Canvas] output/project.mp4 not found.")
            return ""
            
    except subprocess.TimeoutExpired:
        print("[Motion Canvas] Render timed out (120s).")
        return ""
    except Exception as e:
        print(f"[Motion Canvas] Unexpected error: {e}")
        return ""
