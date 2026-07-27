"""
Stage 9 — FFmpeg Composer
Concatenates MP4 chunks, generates Voiceover via TTS, and muxes them into a final video.
"""
import os
import subprocess
from gtts import gTTS

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STORAGE_DIR = os.path.join(BASE_DIR, "mat-ai", "storage", "videos")
RENDERS_DIR = os.path.join(BASE_DIR, "static", "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)
FFMPEG_EXE = os.path.join(BASE_DIR, "ffmpeg-bin", "bin", "ffmpeg.exe" if os.name == "nt" else "ffmpeg")

def generate_voiceover(script: str, job_id: str) -> str:
    """Generates an MP3 voiceover from the script using gTTS."""
    if not script.strip():
        return ""
        
    print(f"[FFmpeg Composer] Generating voiceover for job {job_id}...")
    audio_path = os.path.join(STORAGE_DIR, f"voice_{job_id}.mp3")
    try:
        tts = gTTS(text=script, lang='en', slow=False)
        tts.save(audio_path)
        print(f"[FFmpeg Composer] Saved voiceover to {audio_path}")
        return audio_path
    except Exception as e:
        print(f"[FFmpeg Composer] Voiceover generation failed: {e}")
        return ""

async def compose_video(video_chunks: list, audio_path: str, job_id: str) -> str:
    """
    Concatenates video chunks and muxes with audio.
    Returns the final relative path to the video (e.g. '/static/renders/...mp4').
    """
    if not video_chunks:
        return ""
        
    print(f"[FFmpeg Composer] Composing {len(video_chunks)} chunks for job {job_id}...")
    
    # If there are multiple chunks, concatenate them
    concat_video_path = video_chunks[0]
    if len(video_chunks) > 1:
        list_file = os.path.join(STORAGE_DIR, f"concat_{job_id}.txt")
        with open(list_file, "w") as f:
            for chunk in video_chunks:
                f.write(f"file '{os.path.abspath(chunk)}'\n")
        
        concat_video_path = os.path.join(STORAGE_DIR, f"concat_out_{job_id}.mp4")
        concat_cmd = [
            FFMPEG_EXE, "-y", "-f", "concat", "-safe", "0",
            "-i", list_file, "-c", "copy", concat_video_path
        ]
        try:
            subprocess.run(concat_cmd, capture_output=True, check=True)
        except subprocess.CalledProcessError as e:
            print(f"[FFmpeg Composer] Concatenation failed: {e.stderr}")
            concat_video_path = video_chunks[0]  # Fallback to first chunk

    final_filename = f"{job_id}_final.mp4"
    final_dest = os.path.join(RENDERS_DIR, final_filename)
    
    if not audio_path:
        # Just copy the video if no audio
        import shutil
        shutil.copy2(concat_video_path, final_dest)
        return f"/static/renders/{final_filename}"
        
    # Mux video and audio
    mux_cmd = [
        FFMPEG_EXE, "-y",
        "-i", concat_video_path,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        final_dest
    ]
    try:
        subprocess.run(mux_cmd, capture_output=True, check=True)
        print(f"[FFmpeg Composer] Successfully composed {final_dest}")
        return f"/static/renders/{final_filename}"
    except subprocess.CalledProcessError as e:
        print(f"[FFmpeg Composer] Muxing failed: {e.stderr}")
        return ""
