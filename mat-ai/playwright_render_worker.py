# -*- coding: utf-8 -*-
"""
playwright_render_worker.py — Subprocess worker for Playwright rendering.
Runs in its own clean process to avoid asyncio event loop SelectorEventLoop issues on Windows.
"""
import os
import sys
import argparse
import uuid
import tempfile
import shutil
import subprocess
import time

# Add local ffmpeg bin to PATH
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ffmpeg_path = os.path.join(base_dir, "ffmpeg-bin", "bin")
if os.path.exists(ffmpeg_path) and ffmpeg_path not in os.environ["PATH"]:
    os.environ["PATH"] = ffmpeg_path + os.pathsep + os.environ["PATH"]

try:
    from playwright.sync_api import sync_playwright
except ImportError as e:
    print(f"Error importing playwright: {e}", file=sys.stderr)
    sys.exit(1)


def run_html_to_mp4(html_path, mp4_path, fps):
    print(f"[Worker] Converting {html_path} to {mp4_path} at {fps} FPS...")
    frames_dir = tempfile.mkdtemp()
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1280, "height": 720})
            
            abs_html_path = os.path.abspath(html_path)
            page.goto(f"file://{abs_html_path}", wait_until="networkidle")
            
            total_duration = page.evaluate("window.MATAI_TOTAL_DURATION || 20")
            total_frames = int(total_duration * fps)
            print(f"[Worker] Total duration: {total_duration}s, rendering {total_frames} frames...")
            
            for i in range(total_frames):
                t = i / fps
                page.evaluate(f"document.body.style.animationDelay = '-{t}s'")
                page.screenshot(path=os.path.join(frames_dir, f"frame_{i:05d}.png"))
                
            browser.close()
            
        print("[Worker] Stitching frames using FFmpeg...")
        ffmpeg_exe = shutil.which("ffmpeg") or "ffmpeg"
        subprocess.run([
            ffmpeg_exe, "-y", "-framerate", str(fps),
            "-i", os.path.join(frames_dir, "frame_%05d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", mp4_path
        ], check=True, capture_output=True)
        
        print("[Worker] MP4 generated successfully.")
        return True
    except Exception as e:
        import traceback
        print(f"[Worker] Exception in html_to_mp4: {e}", file=sys.stderr)
        traceback.print_exc()
        return False
    finally:
        shutil.rmtree(frames_dir, ignore_errors=True)


def run_scene_to_mp4(storyboard_json, job_id, template_dir, storage_dir, mp4_path):
    print(f"[Worker] Rendering HTML scene to {mp4_path}...")
    scene_id = uuid.uuid4().hex[:8]
    output_dir = os.path.dirname(mp4_path)
    os.makedirs(output_dir, exist_ok=True)
    
    # Read index.html
    index_path = os.path.join(template_dir, "index.html")
    if not os.path.exists(index_path):
        print(f"[Worker] Index template not found at {index_path}", file=sys.stderr)
        return False
        
    with open(index_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    # Inject the JSON
    script_injection = f"window.storyboardData = {storyboard_json};"
    html_content = html_content.replace(
        "window.storyboardData = window.storyboardData || { scenes: [] };",
        script_injection
    )
    
    temp_html_path = os.path.join(template_dir, f"temp_{scene_id}.html")
    with open(temp_html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                record_video_dir=output_dir,
                record_video_size={'width': 1920, 'height': 1080}
            )
            page = context.new_page()
            
            abs_temp_html = os.path.abspath(temp_html_path)
            page.goto(f"file://{abs_temp_html}")
            
            # Wait for animation to finish
            try:
                page.wait_for_function("window.animationComplete === true", timeout=30000)
            except Exception as e:
                print(f"[Worker] Warning: Animation complete wait timed out: {e}")
                
            time.sleep(1)
            
            page.close()
            context.close()
            browser.close()
            
        # Find the WebM video Playwright generated
        webm_file = None
        for f in os.listdir(output_dir):
            if f.endswith(".webm"):
                webm_file = os.path.join(output_dir, f)
                break
                
        if not webm_file:
            print("[Worker] No video webm file recorded by Playwright.", file=sys.stderr)
            return False
            
        print("[Worker] Converting WebM to MP4...")
        ffmpeg_exe = shutil.which("ffmpeg") or "ffmpeg"
        subprocess.run([
            ffmpeg_exe, "-y", "-i", webm_file,
            "-c:v", "libx264", "-crf", "23", "-preset", "fast",
            "-c:a", "aac", "-b:a", "128k",
            mp4_path
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Remove WebM file
        os.remove(webm_file)
        print("[Worker] HTML scene rendered to MP4 successfully.")
        return True
    except Exception as e:
        import traceback
        print(f"[Worker] Exception in scene_to_mp4: {e}", file=sys.stderr)
        traceback.print_exc()
        return False
    finally:
        if os.path.exists(temp_html_path):
            os.remove(temp_html_path)


def main():
    parser = argparse.ArgumentParser(description="Playwright rendering worker")
    parser.add_argument("--mode", required=True, choices=["html_to_mp4", "scene_to_mp4"], help="Render mode")
    
    # html_to_mp4 arguments
    parser.add_argument("--html-path", help="HTML input file path")
    parser.add_argument("--mp4-path", help="MP4 output file path")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second")
    
    # scene_to_mp4 arguments
    parser.add_argument("--storyboard", help="Storyboard JSON string")
    parser.add_argument("--job-id", help="Job ID")
    parser.add_argument("--template-dir", help="Template directory")
    parser.add_argument("--storage-dir", help="Storage directory")
    
    args = parser.parse_args()
    
    if args.mode == "html_to_mp4":
        if not args.html_path or not args.mp4_path:
            parser.error("--html-path and --mp4-path are required for html_to_mp4 mode")
        success = run_html_to_mp4(args.html_path, args.mp4_path, args.fps)
    else:
        if not args.storyboard or not args.job_id or not args.template_dir or not args.storage_dir or not args.mp4_path:
            parser.error("--storyboard, --job-id, --template-dir, --storage-dir, and --mp4-path are required for scene_to_mp4 mode")
        success = run_scene_to_mp4(args.storyboard, args.job_id, args.template_dir, args.storage_dir, args.mp4_path)
        
    if success:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
