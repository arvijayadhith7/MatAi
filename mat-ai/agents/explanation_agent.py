"""
Stage 4 — Explanation Agent
Route: Llama 3.3 70b via ProviderManager
Responsibility: Generates structured KaTeX teaching blocks without modifying the final answer.
"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_client import LLMClient
import logging

logger = logging.getLogger("ExplanationAgent")

SYSTEM_PROMPT = """You are the Explanation Engine for a math platform.
Your ONLY job is to take the provided raw mathematical steps and final answer, and format them into an interactive lesson plan using KaTeX.

CRITICAL RULES:
1. YOU MUST NEVER RECALCULATE THE ANSWER. The provided 'Final Answer' is absolutely 100% locked and correct.
2. YOU MUST NEVER CHANGE THE MATH. You only explain it in a student-friendly way.
3. Every mathematical expression MUST be formatted in KaTeX. (e.g. `\\frac{1}{2}`)
4. Break the explanation into visual blocks.

Required JSON schema:
{
  "lesson": {
    "topic": "<topic>",
    "goal": "<goal>",
    "blocks": [
      {
        "type": "title",
        "visual_type": "TitleCard",
        "title": "<Lesson Title>"
      },
      {
        "type": "given",
        "visual_type": "GivenCard",
        "items": ["<bullet 1>", "<bullet 2>"]
      },
      {
        "type": "formula",
        "visual_type": "FormulaCard",
        "equation": "<KaTeX formula>"
      },
      {
        "type": "step",
        "visual_type": "EquationAnimation",
        "title": "Step 1: <Description>",
        "equation": "<KaTeX expression>",
        "result": "<KaTeX result>",
        "highlight": "<concept to highlight>"
      },
      {
        "type": "answer",
        "visual_type": "AnswerCard",
        "value": "<LOCKED FINAL ANSWER>"
      }
    ]
  }
}

Return ONLY valid JSON. No markdown. No explanation."""

llm = LLMClient()

async def run_explanation_agent(raw_solution: dict) -> dict:
    locked_answer = raw_solution.get("answer", "Unknown")
    raw_steps = raw_solution.get("steps", [])
    topic = raw_solution.get("topic", "Math Problem")
    
    prompt = f"""Raw Math Steps:
{raw_steps}

LOCKED FINAL ANSWER:
{locked_answer}

Convert this into the structured KaTeX JSON format. DO NOT CHANGE THE FINAL ANSWER."""
    
    result = llm.generate_json(
        prompt=prompt,
        system=SYSTEM_PROMPT,
        task="lesson_generation"
    )
    
    # Enforce the locked answer on the output
    if result.get("provider") != "fallback" and "lesson" in result:
        blocks = result["lesson"].get("blocks", [])
        for block in blocks:
            if block.get("type") == "answer":
                block["value"] = locked_answer
                
    return result
