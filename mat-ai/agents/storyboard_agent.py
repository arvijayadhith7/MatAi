import json
import logging
from llm_client import LLMClient

logger = logging.getLogger("Agents")

_STORYBOARD_PROMPT = """You are the MAT AI Storyboard Agent.
Your job is to convert a mathematical solution into a structured JSON storyboard for our HTML GSAP video renderer.

Available Components:
- EquationCard: properties: { "equation": "<latex math>" }
- AnswerCard: properties: { "answer": "<final text answer>" }
- MilkTank: properties: { "capacity": <number>, "fill": <number>, "label": "<text>" }
- FractionBar: properties: { "part1_label": "<text>", "part2_label": "<text>", "part1_pct": <number>, "part2_pct": <number> }

Available Animations:
- fadeIn, popIn, fadeInAndFill, drain, split

The user's math problem and the solved steps are provided below.
Output a JSON storyboard matching this exact schema:
{
  "scenes": [
    {
      "scene_id": 1,
      "component": "ComponentType",
      "props": { ... },
      "animation": "animationName"
    }
  ]
}

Problem: {problem}
Topic: {topic}
Verified Answer: {verified_answer}

RETURN ONLY VALID JSON. No markdown fences. No explanations.
"""

async def run_storyboard_agent(structured_lesson: dict) -> dict:
    """Generates a JSON storyboard mapping the lesson to HTML GSAP components."""
    logger.info("Running HTML Storyboard Generator...")
    
    problem = structured_lesson.get("problem_description", "Unknown problem")
    topic = structured_lesson.get("topic", "Math")
    ans = structured_lesson.get("final_answer", "")
    
    client = LLMClient()
    prompt = _STORYBOARD_PROMPT.format(
        problem=problem, 
        topic=topic,
        verified_answer=ans
    )
    
    try:
        response = client.generate_json(prompt, task_name="storyboard_generation")
        if isinstance(response, str):
            response = json.loads(response)
        
        # Validate schema
        if "scenes" not in response:
            return _graceful_fallback(ans)
        
        return response
    except Exception as e:
        logger.error(f"Storyboard Agent failed: {e}")
        return _graceful_fallback(ans)

def _graceful_fallback(ans: str) -> dict:
    return {
        "scenes": [
            {
                "scene_id": 1,
                "component": "EquationCard",
                "props": { "equation": "Solution\\ generated..." },
                "animation": "fadeIn"
            },
            {
                "scene_id": 2,
                "component": "AnswerCard",
                "props": { "answer": ans },
                "animation": "popIn"
            }
        ]
    }
