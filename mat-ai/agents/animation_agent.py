"""
Stage 6 — Visual Planning Agent
Route: Groq → OpenRouter
"""
import sys, os, json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_client import LLMClient

SYSTEM_PROMPT = """You are the Visual Planning Agent for a math education video platform.
Your job is to convert a storyboard into specific animation instructions for a rendering engine.

For each scene, define:
- What objects appear on screen
- Camera movements
- Animation actions
- Colors and layout hints

You MUST return ONLY valid JSON:
{
  "scenes": [
    {
      "scene": <number>,
      "title": "<scene title>",
      "objects": [
        {
          "id": "<unique id>",
          "type": "text" | "equation" | "shape" | "icon" | "chart" | "progress_bar" | "number_line",
          "content": "<content or label>",
          "position": {"x": "<left|center|right>", "y": "<top|center|bottom>"},
          "color": "<hex color>",
          "font_size": <number or null>
        }
      ],
      "camera": ["static" | "zoom_in" | "zoom_out" | "pan_left" | "pan_right" | "tracking"],
      "animations": [
        {
          "target": "<object id>",
          "action": "fade_in" | "fade_out" | "move" | "highlight" | "scale" | "write" | "transform",
          "delay": <seconds>,
          "duration": <seconds>
        }
      ],
      "background": "<hex color or gradient description>"
    }
  ]
}

Rules:
- Use dark backgrounds (#1a1a2e or #0f0f23) with bright accent colors.
- Equations should use "write" animation (like handwriting).
- Important results should use "highlight" animation.
- Return ONLY the JSON object. Nothing else."""

llm = LLMClient()

async def run_visual_planner_agent(storyboard: dict, intent: dict) -> dict:
    result = llm.generate_json(
        prompt=f"Create visual animation plans for this storyboard:\n\nTopic: {intent.get('topic', 'Math')}\n\nStoryboard:\n{json.dumps(storyboard, indent=2)}",
        system=SYSTEM_PROMPT,
        task="animation_planning"
    )
    return result
