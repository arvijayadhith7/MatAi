import asyncio
import os
import sys

# Ensure mat-ai is in path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mat-ai"))

from orchestrator import run_asset_agent, render_manim_scene
from renderer.motion_canvas.renderer import render_motion_canvas_scene
from renderer.ffmpeg_composer import compose_video, generate_voiceover

async def test_full_pipeline():
    print("Testing Pipeline Rendering Only...")
    job_id = "test_mc_manim"
    
    # Fake Asset Gen JSON
    assets_json = {
        "scenes": [
            {
                "engine": "manim",
                "content": '''from manim import *
class MathScene(Scene):
    def construct(self):
        title = Text("Test Manim", font_size=48, color=YELLOW)
        self.play(Write(title))
        self.wait(1)'''
            },
            {
                "engine": "motion_canvas",
                "content": {
                    "title": "Test Motion Canvas",
                    "data": [
                        {"action": "Intro", "result": "100"}
                    ]
                }
            }
        ]
    }
    
    video_chunks = []
    
    print("1. Rendering Manim...")
    try:
        manim_path = await render_manim_scene(assets_json["scenes"][0]["content"], job_id)
        if manim_path: video_chunks.append(manim_path)
    except Exception as e:
        print(f"Manim error: {e}")

    print("2. Rendering Motion Canvas...")
    try:
        mc_path = await render_motion_canvas_scene(assets_json["scenes"][1]["content"], job_id, 1)
        if mc_path: video_chunks.append(mc_path)
    except Exception as e:
        print(f"Motion Canvas error: {e}")

    print("3. Composing with FFmpeg...")
    audio_path = generate_voiceover("Welcome to the test.", job_id)
    final_video = await compose_video(video_chunks, audio_path, job_id)
    
    print("\n\n--- RESULTS ---")
    print(f"Video Path: {final_video}")

if __name__ == "__main__":
    asyncio.run(test_full_pipeline())
