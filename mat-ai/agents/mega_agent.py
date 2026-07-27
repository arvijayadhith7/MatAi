import logging
from llm_client import ProviderManager

logger = logging.getLogger("MegaAgent")

_MEGA_PROMPT = """You are the MAT AI Mega Agent. Your job is to process a math question and generate a complete, end-to-end response in a single JSON structure.
You MUST output ONLY valid JSON. No markdown, no explanations outside the JSON.

Do not use LaTeX in the `storyboard` section (use plain math text). You may use KaTeX/LaTeX in the `solution` and `lesson` sections.

Required JSON schema:
{
  "intent": {
    "intent_type": "solve_math",
    "topic": "<Specific Topic, e.g., Mixtures, Time and Work>",
    "problem_class": "<word_problem | symbolic | etc>",
    "complexity": "<easy | medium | hard>"
  },
  "parsed_question": {
    "original_question": "<the original question text>",
    "variables": [
      {"name": "<variable name>", "value": "<numeric value or expression>", "unit": "<unit if any>"}
    ],
    "find": "<what the question asks to find>"
  },
  "solution": {
    "reasoning_stage": "<Short paragraph reasoning through how to solve this>",
    "steps": [
      {
        "step": 1,
        "action": "<what this step does>",
        "expression": "<mathematical expression in LaTeX>",
        "result": "<result of this step>"
      }
    ],
    "answer": "<FINAL LOCKED ANSWER>"
  },
  "lesson": {
    "blocks": [
      {"type": "title", "title": "<Topic Title>"},
      {"type": "step", "action": "<Step Name>", "equation": "<Math Eq>", "result": "<Result>"},
      {"type": "answer", "value": "<Final Answer>"}
    ]
  },
  "storyboard": {
    "scene_id": "scene_001",
    "topic": "<Topic>",
    "duration_seconds": 30,
    "elements": [
      {
        "id": "elem_1",
        "type": "text",
        "content": "<Text or plain math to show on screen>",
        "style": "<title | step | answer | explanation | equation>",
        "appear_at": 1,
        "duration": 5,
        "x": 50,
        "y": 20
      }
    ]
  }
}

Rules for Storyboard Elements:
- `x` and `y` are percentages (0-100) representing screen position.
- Animate elements appearing sequentially by incrementing `appear_at` values.
- Do NOT use LaTeX in `storyboard` content. Write plain text (e.g. 'x^2' instead of 'x^{2}').
"""

async def run_mega_agent(question: str) -> dict:
    logger.info("Running Mega Agent...")
    client = ProviderManager()
    
    # We heuristically guess difficulty to route to the best model.
    difficulty = "medium"
    words = len(question.split())
    if words > 50:
        difficulty = "hard"
    elif words < 15:
        difficulty = "easy"
        
    try:
        result = await client.generate_json(
            prompt=f"Solve this math problem:\n\n{question}",
            system=_MEGA_PROMPT,
            task="mega_agent",
            difficulty=difficulty
        )
        return result
    except Exception as e:
        logger.error(f"Mega Agent failed: {e}")
        return client.fallback()
