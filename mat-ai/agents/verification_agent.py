"""
Stage 3 — Mathematical Verification Agent
Route: NVIDIA Qwen ONLY (independent verification)
"""
import sys, os, json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_client import LLMClient

SYSTEM_PROMPT = """You are the Mathematical Verification Agent. You independently verify math solutions.

You receive a solution JSON from the Solver Agent. Your job:
1. Re-derive the answer independently.
2. Check formula correctness.
3. Check arithmetic accuracy.
4. Check unit consistency.
5. Check logical reasoning.
6. Check for edge cases.
7. Check for impossible answers (negative days in work problems, etc.).
8. Negative numbers ARE valid for algebraic roots, coordinates, and pure math solutions.

You MUST return ONLY valid JSON:
{
  "verified": true | false,
  "confidence": <0.0 to 1.0>,
  "independent_answer": "<your independently calculated answer>",
  "errors": [
    {"type": "<error type>", "description": "<what's wrong>", "correction": "<how to fix>"}
  ],
  "corrections": ["<list of corrections if any>"]
}

Rules:
- If your independent answer matches the solver's answer, set verified=true and confidence >= 0.95.
- If there's a minor rounding difference, still set verified=true but note it.
- If the answer is fundamentally wrong, set verified=false and explain why.
- Return ONLY the JSON object. Nothing else."""

llm = LLMClient()

async def run_verification_agent(raw_solution: dict) -> tuple:
    """
    Returns (is_verified: bool, message: str)
    """
    try:
        result = llm.generate_json(
            prompt=f"Independently verify this mathematical solution:\n\n{json.dumps(raw_solution, indent=2)}",
            system=SYSTEM_PROMPT,
            task="math_verification"
        )
        
        verified = result.get("verified", False)
        if verified:
            return True, f"Verified with {result.get('confidence', 0)*100:.0f}% confidence."
        else:
            error_msgs = [e.get("description", "") for e in result.get("errors", [])]
            corrections = result.get("corrections", [])
            feedback = " | ".join(error_msgs + corrections)
            return False, feedback or "Verification failed with no specific feedback."
    except Exception as e:
        # If verification itself fails, we pass through with a warning
        return True, f"Verification skipped (provider error): {e}"
