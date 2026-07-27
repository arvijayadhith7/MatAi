import asyncio
from mat_ai.renderer.html_renderer.renderer import render_html_scene

async def main():
    json_str = '{"scenes": [{"duration": 2, "items": [{"id": "1", "component": "EquationCard", "props": {"text": "Test"}, "animation": "fadeIn"}]}]}'
    print(await render_html_scene(json_str, "test_job_123"))

asyncio.run(main())
