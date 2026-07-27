"""
Stage 1 — Intent Analysis Agent
Route: Groq → OpenRouter → NVIDIA Qwen
"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_client import LLMClient

SYSTEM_PROMPT = """You are the Intent Analysis Agent for a math education platform.
Your job is to analyze a user's natural language math question and classify it.

You MUST return ONLY valid JSON. No markdown, no explanation, no paragraphs.

Required JSON schema:
{
  "intent": "solve_math" | "solve_math_video" | "explain_formula" | "practice_quiz",
  "subject": "Mathematics",
  "topic": "<detected topic e.g. Time and Work, Algebra, Geometry, Probability, Mixture, Distance, Trigonometry, Calculus, Statistics, Number Theory>",
  "subtopic": "<specific subtopic>",
  "difficulty": "Easy" | "Medium" | "Hard",
  "language": "<detected language>",
  "needs_solution": true | false,
  "needs_visualization": true | false,
  "needs_voice": false,
  "key_entities": ["<list of math entities found in question>"],
  "likely_formulas": ["<list of formulas likely needed>"]
}

Rules:
- Always detect the mathematical topic accurately.
- If the question mentions video, animation, or visual, set needs_visualization to true.
- needs_voice is always false.
- Return ONLY the JSON object. Nothing else."""

llm = LLMClient()

async def run_intent_agent(question: str) -> dict:
    result = llm.generate_json(
        prompt=f"Analyze this math question:\n\n{question}",
        system=SYSTEM_PROMPT,
        route_priority=["groq", "openrouter", "nvidia"]
    )
    return result
