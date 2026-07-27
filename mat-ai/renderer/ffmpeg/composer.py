"""
Stage 9 — FFmpeg Video Composer
Combines rendered scene segments into a single final MP4.
"""
import os
import subprocess
import uuid

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORAGE_DIR = os.path.join(BASE_DIR, "mat-ai", "storage", "videos")
os.makedirs(STORAGE_DIR, exist_ok=True)


async def compose_video(video_paths: list, job_id: str) -> str:
    """
    Takes a list of video segment paths and concatenates them into one final MP4.
    Returns the path to the final composed video.
    """
    if not video_paths:
        print("[Composer] No video segments to compose.")
        return ""
    
    # If only one segment, just return it directly
    if len(video_paths) == 1:
        return video_paths[0]
    
    output_path = os.path.join(STORAGE_DIR, f"final_{job_id}.mp4")
    
    # Create a concat file for FFmpeg
    concat_file = os.path.join(STORAGE_DIR, f"concat_{job_id}.txt")
    with open(concat_file, "w") as f:
        for vp in video_paths:
            # FFmpeg concat demuxer requires forward slashes and escaped paths
            safe_path = vp.replace("\\", "/")
            f.write(f"file '{safe_path}'\n")
    
    try:
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_file,
            "-c", "copy",
            output_path
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode != 0:
            print(f"[Composer] FFmpeg failed:\n{result.stderr}")
            # Fallback: return the first segment
            return video_paths[0] if video_paths else ""
        
        print(f"[Composer] Final video: {output_path}")
        
        # Cleanup concat file
        os.remove(concat_file)
        
        return output_path
        
    except FileNotFoundError:
        print("[Composer] FFmpeg not found. Returning first segment.")
        return video_paths[0] if video_paths else ""
    except Exception as e:
        print(f"[Composer] Error: {e}")
        return video_paths[0] if video_paths else ""
