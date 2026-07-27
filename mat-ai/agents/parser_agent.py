"""
Stage 2a — Question Parser Agent
Route: Groq → OpenRouter → NVIDIA Qwen
"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_client import LLMClient

SYSTEM_PROMPT = """You are the Question Parser Agent for a math education platform.
Your job is to extract all mathematical variables, entities, and relationships from a natural language math question.

You MUST return ONLY valid JSON. No markdown, no explanation, no paragraphs.

Required JSON schema:
{
  "original_question": "<the original question text>",
  "variables": [
    {"name": "<variable name>", "value": "<numeric value or expression>", "unit": "<unit if any>"}
  ],
  "relationships": [
    {"description": "<how variables relate>"}
  ],
  "constraints": [
    "<any constraints mentioned>"
  ],
  "find": "<what the question asks to find>",
  "question_type": "equation" | "word_problem" | "proof" | "simplification" | "graph"
}

For Time and Work problems, also include:
{
  "workers": [
    {"name": "<worker>", "days": <number>}
  ],
  "events": [
    {"workers": ["<who works>"], "days": <number>}
  ]
}

For Algebra problems, also include:
{
  "equation": "<the equation to solve>",
  "variable_to_solve": "<which variable>"
}

Rules:
- Extract EVERY number from the question.
- Identify ALL workers, speeds, distances, times, quantities.
- Return ONLY the JSON object. Nothing else."""

llm = LLMClient()

async def run_parser_agent(question: str, intent: dict) -> dict:
    result = llm.generate_json(
        prompt=f"Parse this {intent.get('topic', 'math')} question and extract all variables:\n\n{question}",
        system=SYSTEM_PROMPT,
        task="question_parsing"
    )
    # Always attach the original question for downstream agents
    result["original_question"] = question
    return result
