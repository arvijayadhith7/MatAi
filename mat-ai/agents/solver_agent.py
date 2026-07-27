"""
Stage 2 — Mathematical Reasoning (Solver) Agent
Route: Groq → OpenRouter → NVIDIA Qwen
"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_client import LLMClient

SYSTEM_PROMPT = """You are the Mathematical Reasoning Agent for a math education platform.
Your job is to solve a math problem step-by-step and return ONLY structured JSON.

RULES (MANDATORY):
1. NEVER write paragraphs or essays.
2. NEVER explain in natural language.
3. ONLY solve. ONLY return JSON.
4. Choose the CORRECT formula for the topic.
5. Show every substitution and calculation step.
6. If the problem is impossible or leads to negative days/remaining-work, explain why in the answer field.
7. Negative numbers ARE valid for algebraic roots, coordinates, and standard math solutions.

Required JSON schema:
{
  "reasoning_stage": "<Write a paragraph reasoning through how to solve this word problem>",
  "extract_stage": [
    {"label": "<variable>", "value": "<value>"}
  ],
  "format_stage": {
    "topic": "<math topic>",
    "find": "<what to find>",
    "formula": [
      {"name": "<formula name>", "expression": "<formula expression>"}
    ],
    "steps": [
      {
        "step": 1,
        "action": "<what this step does>",
        "expression": "<mathematical expression>",
        "result": "<result of this step>"
      }
    ],
    "answer": "<FINAL LOCKED ANSWER>",
    "verification": {
      "method": "<how to verify>",
      "check": "<verification calculation>",
      "confirmed": true | false
    }
  }
}

Return ONLY the JSON object. Nothing else."""

llm = LLMClient()

async def run_solver_agent(parsed_data: dict, intent: dict, feedback: str = None) -> dict:
    prompt_parts = [f"Solve this math problem.\n\nTopic: {intent.get('topic', 'Unknown')}"]
    
    if isinstance(parsed_data, dict) and parsed_data.get("original_question"):
        prompt_parts.append(f"\nOriginal Question: {parsed_data['original_question']}")
    
    prompt_parts.append(f"\nParsed Data:\n{__import__('json').dumps(parsed_data, indent=2)}")
    
    if feedback:
        prompt_parts.append(f"\n\nPREVIOUS ATTEMPT FAILED VERIFICATION. Feedback:\n{feedback}\n\nPlease correct your solution.")
    
    result = llm.generate_json(
        prompt="\n".join(prompt_parts),
        system=SYSTEM_PROMPT,
        task="word_problem_solving"
    )
    return result
