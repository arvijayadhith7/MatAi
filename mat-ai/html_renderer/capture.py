import asyncio
import os
import subprocess
from playwright.async_api import async_playwright
import time

async def capture_video(html_path: str, scene_json: dict, output_mp4: str):
    """
    Renders the GSAP HTML file in a headless browser, captures a WebM video,
    and transcodes it to MP4 using FFmpeg.
    """
    video_dir = os.path.dirname(output_mp4)
    if not os.path.exists(video_dir):
        os.makedirs(video_dir, exist_ok=True)
        
    webm_temp = os.path.join(video_dir, "temp_capture.webm")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            record_video_dir=video_dir,
            record_video_size={'width': 1920, 'height': 1080}
        )
        
        page = await context.new_page()
        
        # Load the local HTML file
        file_url = f"file:///{os.path.abspath(html_path).replace(os.sep, '/')}"
        await page.goto(file_url)
        
        # Wait for fonts/css/scripts to load
        await page.wait_for_load_state("networkidle")
        
        # Start animation and get duration
        # We pass the scene_json into the page context
        duration_s = await page.evaluate(
            "(data) => window.startAnimation(data)", 
            scene_json
        )
        
        # Wait for the animation to complete + 1s padding
        # In Playwright, time.sleep is blocking but since we only have one page, asyncio.sleep is better
        await asyncio.sleep(duration_s + 1.0)
        
        # Stop recording
        video_path = await page.video.path()
        await context.close()
        await browser.close()
        
    # Now transcode webm to mp4 via ffmpeg
    if os.path.exists(output_mp4):
        os.remove(output_mp4)
        
    # Run ffmpeg synchronously
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "22",
        "-pix_fmt", "yuv420p",
        output_mp4
    ]
    
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Cleanup webm
    try:
        os.remove(video_path)
    except:
        pass
        
    return output_mp4
