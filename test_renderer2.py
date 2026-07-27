import sys
import os
sys.path.insert(0, 'mat-ai')
import asyncio
from renderer.html_renderer.renderer import render_html_scene

ffmpeg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ffmpeg-bin", "bin")
if ffmpeg_path not in os.environ["PATH"]:
    os.environ["PATH"] = ffmpeg_path + os.pathsep + os.environ["PATH"]

async def main():
    json_str = '{"scenes": [{"duration": 2, "items": [{"id": "1", "component": "EquationCard", "props": {"text": "Test"}, "animation": "fadeIn"}]}]}'
    print(await render_html_scene(json_str, "test_job_123"))

asyncio.run(main())
