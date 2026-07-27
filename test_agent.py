import sys
import os
import asyncio
sys.path.insert(0, 'mat-ai')
from agent_pipeline import AgentManager
from renderer.html_renderer.renderer import render_html_scene

async def test():
    q = "A vessel contains 60 litres of milk. 20 litres of the mixture is removed and replaced with water. Again, 20 litres of the new mixture is removed and replaced with water. This process is repeated one more time. How much milk remains in the vessel?"
    result = AgentManager(q)
    print("STRUCTURED:", result['structured'])
    
    if result['needs_video'] and result['renderer'] == 'manim':
        from agent_pipeline import generate_html_storyboard
        sb = generate_html_storyboard(q, "word_problem", result['structured'].get('steps', []), result['structured'].get('final_answer', ''), "")
        print("STORYBOARD:", sb)
        video_url = await render_html_scene(sb, "test_job")
        print("VIDEO URL:", video_url)

asyncio.run(test())
