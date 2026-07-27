# -*- coding: utf-8 -*-
"""
pipeline.py — Optimized MatAI Pipeline
Max 2 API calls per request:
  1. Single merged generation call (Qwen via LLMClient)
  2. Single verification call (DeepSeek via LLMClient)
Everything else is local: intent, formula lookup, storyboard, animation plan, HTML video.
Caching + queue + provider rotation built in.
"""
import logging, time
from llm_client import LLMClient
from cache import get_cached, set_cached, get_cached_lesson, set_cached_lesson
from queue_worker import run_sync
from provider_health import is_available, mark_success, mark_rate_limited, get_ordered_providers
import local_logic
from html_video import render_html_video

try:
    from agents import solve_with_sympy
except ImportError:
    try:
        from mat_ai.agents.sympy_solver import solve_with_sympy
    except ImportError:
        solve_with_sympy = None

logger = logging.getLogger("Pipeline")
llm = LLMClient()


# ══════════════════════════════════════════════════════════════════════════════
# SINGLE MERGED GENERATION CALL
# Replaces: intent detection + question parser + math solver + lesson generator
#           + storyboard generator (all of these used to be separate LLM calls)
# ══════════════════════════════════════════════════════════════════════════════

_MERGED_GENERATION_SYSTEM = """You are MatAI's complete solving engine. In ONE response, do everything:
1. Parse the question (extract given, unknown, constraints)
2. Solve it step by step
3. Write a student-friendly lesson
4. Identify the formula used

Return ONLY valid JSON format, no markdown, no fences. Exact structure:
given: what is provided in the problem
unknown: what needs to be found
formula: the LaTeX formula used to solve this
summary: one sentence plain English answer
steps:
  - label: short title
    math: LaTeX math expression
    explanation: simple English max 15 words
final_answer: the final answer in LaTeX
quick_tip: one short tip for similar problems (max 15 words)
common_mistake: one common mistake students make on this type (max 15 words)
visual_plan: array of scenes mapping the problem into visual components. For each scene provide:
  - scene: integer index (1, 2, 3...)
  - component: string, ONE of [Tank, Bucket, WaterFlow, BarChart, AnswerCard, TextStep, IconMover, IconGroup, NumberLine, FractionBar]
  - animation: string (e.g. FillUp, Remove, Shrink)
  - props: dictionary of data specific to the component. 
    * For IconMover/IconGroup, use an emoji for the "icon" prop (e.g. {"icon": "🚂", "label": "60 km/h"} or {"icon": "🍎", "count": 5}).
    * For NumberLine use {"min": 0, "max": 10, "value": 5}.
    * For FractionBar use {"numerator": 3, "denominator": 4}.

Rules:
- If a VERIFIED ANSWER is provided, you MUST construct the steps to arrive EXACTLY at that answer. DO NOT invent a different answer.
- 3 to 6 steps, one operation per step
- Show ALL arithmetic explicitly — do not skip calculations
- Valid LaTeX in all math fields
- IF you include inline math in your explanation or summary fields, you MUST wrap it in $ signs for KaTeX rendering (e.g. $P_{last} = \\frac{x}{y}$).
- For word problems, the final_answer MUST include the appropriate units (e.g., litres, km/h) and be evaluated as a decimal (rounded to 2 decimal places) if it represents a real-world quantity.
- Pay close attention to wording: "repeated one more time" means the process happened a total of 2 times (n=2). "Repeated twice more" means a total of 3 times (n=3).
- Do NOT output a visual_plan that exceeds 8 scenes."""


def _python_solver_call(question: str) -> str:
    """Uses LLM to write a python solver script and executes it locally in an AST sandbox for exact arithmetic."""
    system_prompt = '''You are an expert math solver. Write a Python function `solve()` using `sympy` or standard math that mathematically solves the given problem.
Do NOT print the answer, just return it as a string from `solve()`.
CRITICAL: Do NOT use the `=` sign to define equations! You MUST use `sp.Eq(left_side, right_side)`.
Example:
```python
import sympy as sp
def solve():
    x = sp.Symbol('x')
    eq = sp.Eq(2*x + 5, 15)
    ans = sp.solve(eq, x)
    return str(ans[0]) if ans else ""
```
Return ONLY the Python code block.'''
    try:
        resp = llm.generate_text(prompt=f"PROBLEM: {question}", system=system_prompt, task="code")
        import re
        code = re.sub(r'```python|```', '', resp, flags=re.IGNORECASE).strip()
        
        try:
            from services.security.sandbox import safe_execute_code
        except ImportError:
            import sys, os
            sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
            from services.security.sandbox import safe_execute_code

        local_vars = safe_execute_code(code, timeout_seconds=5.0)
        if 'solve' in local_vars:
            ans = local_vars['solve']()
            if isinstance(ans, list) and len(ans) > 0:
                return str(ans[0])
            return str(ans)
    except Exception as e:
        logger.error(f"[Pipeline] Python solver failed security or execution check: {e}")
    return ""


def _generation_call(question: str, topic: str, verified_answer: str = "") -> dict:
    """The ONE generation API call. Replaces 5 separate LLM stages."""
    prompt = f"PROBLEM: {question}\nTOPIC: {topic}\n"
    if verified_answer:
        prompt += f"\nVERIFIED ANSWER: {verified_answer}\nYou MUST arrive at this final answer.\n"
    
    if topic != "word_problem":
        prompt += "\nCRITICAL VISUAL RULE: Because this is a standard math problem and not a word problem, you MUST ONLY use the 'TextStep' component in your visual_plan to explain the math step-by-step (and 'AnswerCard' for the final answer). DO NOT use visual metaphors like Tank, Bucket, IconMover, NumberLine, etc.\n"
    
    prompt += "\nSolve completely and return the full JSON format."
    return llm.generate_json(
        prompt=prompt,
        system=_MERGED_GENERATION_SYSTEM,
        task="math"
    )


# ══════════════════════════════════════════════════════════════════════════════
# SINGLE VERIFICATION CALL
# Replaces: separate verification stage
# ══════════════════════════════════════════════════════════════════════════════

_VERIFICATION_SYSTEM = """You are a math verification system. Check this solution for correctness.
Return ONLY valid JSON format, no markdown:
formula_correct: true/false
arithmetic_correct: true/false
logic_correct: true/false
final_answer_correct: true/false
corrected_answer: "if final_answer_correct is false, provide the correct answer here, else empty string"
overall_valid: true/false"""


def _verification_call(question: str, generated: dict) -> dict:
    """The ONE verification API call."""
    return llm.generate_json(
        prompt=f"""PROBLEM: {question}
FORMULA USED: {generated.get('formula','')}
STEPS: {generated.get('steps',[])}
FINAL ANSWER: {generated.get('final_answer','')}

Verify this solution.""",
        system=_VERIFICATION_SYSTEM,
        task="math"
    )


# ══════════════════════════════════════════════════════════════════════════════
# MAIN PIPELINE
# ══════════════════════════════════════════════════════════════════════════════

def solve_question(question: str, user_id: str = "anonymous", skip_video: bool = False) -> dict:
    """
    Main entry point. Returns complete result with at most 2 API calls
    (0 if cached).
    """
    t_start = time.time()

    # ── 1. Check cache first — zero API calls if hit ──────────────────────────
    cached = get_cached(question)
    if cached:
        logger.info(f"[Pipeline] Cache HIT — 0 API calls — {time.time()-t_start:.2f}s")
        cached["from_cache"] = True
        return cached

    # ── 2. Local intent detection — zero API calls ─────────────────────────────
    intent = local_logic.detect_intent(question)
    topic = intent["topic"]
    logger.info(f"[Pipeline] Local intent: {intent}")

    # ── 3. Try SymPy first (still zero API calls, deterministic) ───────────────
    sympy_result = None
    if solve_with_sympy:
        try:
            sympy_result = solve_with_sympy(question, topic)
        except Exception as e:
            logger.warning(f"[Pipeline] SymPy solver failed: {e}")

    # ── 4. Local formula lookup — zero API calls ────────────────────────────────
    formula_match = local_logic.lookup_formula(topic, question)

    # ── 4.5 Python execution solver for robust math — only 1 extra API call ──────
    verified_answer = ""
    if topic in ("word_problem", "arithmetic", "algebra"):
        try:
            logger.info(f"[Pipeline] Running python solver for topic {topic}")
            verified_answer = run_sync(_python_solver_call, question, timeout=120)
            if verified_answer:
                logger.info(f"[Pipeline] Python solver found verified answer: {verified_answer}")
        except Exception as e:
            logger.warning(f"[Pipeline] Python solver skipped/failed: {e}")

    # ── 5 & 6. Self-Healing Generation and Verification Loop ──────────────────────
    max_retries = 2
    generated = None
    verification = {"overall_valid": True}

    for attempt in range(max_retries):
        try:
            generated = run_sync(_generation_call, question, topic, verified_answer, timeout=300)
            mark_success("primary")
            
            # Normalize steps to ensure it is a list of dicts
            steps_data = generated.get("steps", [])
            if isinstance(steps_data, dict):
                generated["steps"] = [{"label": str(k), "math": v.get("math", "") if isinstance(v, dict) else str(v), "explanation": ""} for k, v in steps_data.items()]
            elif isinstance(steps_data, str):
                generated["steps"] = [{"label": "Step", "math": steps_data, "explanation": ""}]
            elif not isinstance(steps_data, list):
                generated["steps"] = []

            # Override final_answer with SymPy if available
            if sympy_result and sympy_result.get("success"):
                generated["final_answer"] = sympy_result["answer_latex"]
            if formula_match:
                generated["formula"] = formula_match["formula"]

            # Verify the generated steps
            verification = run_sync(_verification_call, question, generated, timeout=300)
            
            # Check for hallucination
            if not verification.get("overall_valid", True) or not verification.get("arithmetic_correct", True):
                logger.warning(f"[Pipeline] Verification failed on attempt {attempt+1}: {verification}")
                
                # If verifier found the correct answer, strictly enforce it on retry
                if verification.get("corrected_answer"):
                    verified_answer = verification["corrected_answer"]
                    
                if attempt < max_retries - 1:
                    logger.info("[Pipeline] Regenerating to fix hallucinated steps...")
                    continue
                    
            # If verification passed, or out of retries, apply corrected answer and break
            if not verification.get("overall_valid", True) and verification.get("corrected_answer"):
                generated["final_answer"] = verification["corrected_answer"]
                
            break

        except Exception as e:
            logger.error(f"[Pipeline] Generation attempt {attempt+1} failed: {e}")
            if "429" in str(e) or "rate" in str(e).lower():
                mark_rate_limited("primary")
            if attempt == max_retries - 1:
                if not generated:
                    return {
                        "success": False,
                        "error": "The AI models are currently experiencing high traffic. Please try again in a few moments."
                    }
                break

    # ── 7. Local storyboard generation — zero API calls ─────────────────────────
    storyboard = local_logic.build_storyboard(
        topic=topic,
        steps=generated.get("steps", []),
        formula=generated.get("formula", ""),
        final_answer=generated.get("final_answer", ""),
        visual_plan=generated.get("visual_plan", [])
    )

    # ── 8. Local animation planning — zero API calls ─────────────────────────────
    animation_plan = local_logic.plan_animation(storyboard)

    # ── 9. Assemble final result ─────────────────────────────────────────────────
    result = {
        "success": True,
        "from_cache": False,
        "intent": intent,
        "given": generated.get("given", ""),
        "unknown": generated.get("unknown", ""),
        "formula": generated.get("formula", ""),
        "summary": generated.get("summary", ""),
        "steps": generated.get("steps", []),
        "final_answer": generated.get("final_answer", ""),
        "quick_tip": generated.get("quick_tip", ""),
        "common_mistake": generated.get("common_mistake", ""),
        "verification": verification,
        "storyboard": storyboard,
        "animation_plan": animation_plan,
        "sympy_verified": bool(sympy_result and sympy_result.get("success")),
        "api_calls_used": 2,
        "elapsed_seconds": round(time.time() - t_start, 2),
    }

    # ── 10. Cache the lesson JSON — enables video regeneration with 0 API calls ──
    set_cached_lesson(question, {
        "storyboard": storyboard,
        "animation_plan": animation_plan,
        "final_answer": result["final_answer"],
    })

    # ── 11. Generate video locally (no API calls) ────────────────────────────────
    if not skip_video:
        if topic in ["word_problem", "arithmetic", "algebra", "geometry", "statistics"]:
            from scene_builder import build_scenes
            from motion_canvas import render_infographic
            import uuid
            
            mc_scenes = build_scenes(result, topic)
            result["video_path"] = render_infographic(mc_scenes, uid=uuid.uuid4().hex[:10])
            logger.info(f"[Pipeline] Motion Canvas HTML infographic generated: {result['video_path']}")
        else:
            result["video_path"] = generate_video_from_lesson(question, animation_plan, result["final_answer"])

    # ── 12. Cache the full result ─────────────────────────────────────────────────
    set_cached(question, result)

    logger.info(f"[Pipeline] Completed — 2 API calls — {time.time()-t_start:.2f}s")
    return result


def generate_video_from_lesson(question: str, animation_plan: list, final_answer: str, uid: str = None) -> str:
    """
    Generate HTML video purely from lesson data — ZERO API calls.
    Can be called independently to regenerate video from cached lesson,
    even if all LLM providers are down.
    """
    import uuid as uuid_lib
    from html_video import html_to_mp4_local
    uid = uid or uuid_lib.uuid4().hex[:10]

    html_path = render_html_video(
        animation_plan=animation_plan,
        problem=question,
        final_answer=final_answer,
        uid=uid
    )
    logger.info(f"[Pipeline] HTML video generated locally: {html_path}")
    
    mp4_path = html_to_mp4_local(html_path, uid)
    if mp4_path:
        logger.info(f"[Pipeline] Converted to MP4 successfully: {mp4_path}")
        return mp4_path
    
    return html_path


def regenerate_video_only(question: str) -> dict:
    """
    Regenerate video from cached lesson JSON without ANY API call.
    Use this when providers are down but the user already has a cached lesson.
    """
    lesson = get_cached_lesson(question)
    if not lesson:
        return {"success": False, "error": "No cached lesson found for this question. Solve it first."}

    video_path = generate_video_from_lesson(
        question=question,
        animation_plan=lesson["animation_plan"],
        final_answer=lesson["final_answer"]
    )
    return {"success": True, "video_path": video_path, "api_calls_used": 0}
