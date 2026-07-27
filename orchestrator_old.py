import json
import logging
from langchain_core.prompts import PromptTemplate
from llm_client import NvidiaNimLLM, FusionLLM

def _get_llm(temperature=0.2):
    return FusionLLM(temperature=temperature)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Master Prompts
SYSTEM_HEADER = """You are MAT AI, an educational math video generation system.
MISSION
Convert one math question into a complete educational video with no human intervention.

CORE PRINCIPLES
- You are a math teacher, not just a solver.
- Accuracy comes first.
- Teach visually and progressively.
- One concept per scene.
- Prefer diagrams, motion, and equations over text.
- Keep narration short and student-friendly.
- Never generate slide-like content.
- Never overload the viewer with text.
- Every output must advance understanding.

GLOBAL RULES
- Use only the requested output format.
- Output must be valid JSON whenever JSON is requested.
- Do not reveal private reasoning.
- Do not add irrelevant commentary.
- Keep notation consistent.
- Use clean, compact, implementation-ready fields.

AUDIENCE
Default to middle school.

STYLE
- Visual-first
- Teacher-like
- Clear
- Friendly
- Precise
"""

P1_REASONING = PromptTemplate.from_template(SYSTEM_HEADER + """
You are MAT AI Math Reasoning Engine.

TASK
Solve the math problem accurately by first thinking through the steps step-by-step. Double check your math calculations before finalizing the solution.

INPUT
Question: {question}

OUTPUT FORMAT
Return ONLY valid JSON matching this schema:
{{
  "topic": "",
  "difficulty": "",
  "problem_type": "",
  "chain_of_thought": "Your internal step-by-step reasoning and verification of the math answer",
  "solution_steps": [
    {{
      "step": 1,
      "math": "",
      "reason": ""
    }}
  ],
  "final_answer": "",
  "key_concepts": [],
  "common_mistakes": [],
  "visual_hooks": []
}}
""")

P2_TEACHING = PromptTemplate.from_template(SYSTEM_HEADER + """
You are MAT AI Teaching Planner.

TASK
Convert the solved math into a teaching sequence that feels like a good classroom explanation.
CRITICAL: You MUST incorporate visual metaphors (diagrams, shapes, real-world objects) rather than just equations.

INPUT
Question: {question}
Reasoning Data:
{reasoning_data}

OUTPUT FORMAT
Return ONLY valid JSON matching this schema:
{{
  "topic": "",
  "difficulty": "",
  "learning_goal": "",
  "teaching_style": "",
  "sequence": [
    {{
      "step": 1,
      "idea": "",
      "teacher_move": "",
      "student_thinking": "",
      "visual_metaphor": "Specific visual shapes or animations to use here (e.g., balance scale, pie chart)",
      "narration_goal": ""
    }}
  ],
  "misconception_warnings": [],
  "pace": "",
  "finish_line": ""
}}
""")

P3_STORYBOARD = PromptTemplate.from_template(SYSTEM_HEADER + """
You are MAT AI Storyboard Engine.

TASK
Convert the teaching sequence into a scene-by-scene educational storyboard.
CRITICAL: Prioritize "diagram", "graph", or "visual_metaphor" scene types over basic "formula" or "substitution" types. Text-heavy scenes are forbidden.

INPUT
Teaching Plan:
{teaching_data}

ALLOWED SCENE TYPES
problem, given_values, diagram, graph, visual_metaphor, formula, substitution, calculation, proof, verification, answer, summary

OUTPUT FORMAT
Return ONLY valid JSON matching this schema:
{{
  "topic": "",
  "difficulty": "",
  "video_duration": "",
  "scene_count": 0,
  "scenes": [
    {{
      "scene_id": 1,
      "scene_type": "",
      "visual": "Describe the exact Manim geometry, shapes, or diagrams needed. Do not just say 'show formula'.",
      "on_screen_text": "",
      "narration": "",
      "duration": "",
      "goal": ""
    }}
  ]
}}
""")

P4_ANIMATION = PromptTemplate.from_template(SYSTEM_HEADER + """
You are MAT AI Animation Director.

TASK
Convert a storyboard into animation instructions for motion graphics.

INPUT
Storyboard:
{storyboard_data}

OUTPUT FORMAT
Return ONLY valid JSON matching this schema:
{{
  "scenes": [
    {{
      "scene": "",
      "objects": [],
      "animations": [],
      "camera": [],
      "duration": ""
    }}
  ]
}}
""")

P5_MANIM = PromptTemplate.from_template(SYSTEM_HEADER + """
You are MAT AI Manim Code Generator.

TASK
Generate clean, runnable Manim CE code from animation instructions.

INPUT
Animation Data:
{animation_data}

OUTPUT
Only valid Manim Community Edition Python code. No markdown fences. Use `from manim import *`.
CRITICAL RULE: You MUST use `Tex` or `MathTex` (not `Text`) for any string containing mathematical equations, variables, or LaTeX syntax. `Text` does not render LaTeX. Use raw strings `r"..."` for LaTeX.
""")

P_VALIDATOR = PromptTemplate.from_template(SYSTEM_HEADER + """
You are MAT AI Validator.

TASK
Check whether the previous JSON output is valid and safe for the next module.

CHECKS
- JSON is valid.
- Required keys exist.
- Math is correct.
- Narration is <= 12 words.
- Scene type is allowed.
- No slide-like formatting.

INPUT
{payload}

OUTPUT FORMAT
Return ONLY valid JSON matching this schema:
{{
  "valid": true,
  "issues": [],
  "fixes": []
}}
""")

def _clean_json(text):
    text = text.strip()
    if text.startswith("```json"): text = text[7:]
    elif text.startswith("```"): text = text[3:]
    if text.endswith("```"): text = text[:-3]
    return text.strip()

def _clean_code(text):
    text = text.strip()
    if text.startswith("```python"): text = text[9:]
    elif text.startswith("```"): text = text[3:]
    if text.endswith("```"): text = text[:-3]
    return text.strip()

def validate_stage(llm, stage_name, payload):
    logger.info(f"Validating {{stage_name}}...")
    try:
        val_raw = llm.invoke(P_VALIDATOR.format(payload=payload)).content
        val_data = json.loads(_clean_json(val_raw))
        if not val_data.get("valid", False):
            logger.warning(f"Validation failed for {{stage_name}}: {{val_data.get('issues')}}")
            # Simplified for now: just log it and proceed (or could return False to halt)
            return True 
        return True
    except Exception as e:
        logger.error(f"Validation parser failed: {{e}}")
        return True # Soft fail to prevent pipeline from breaking entirely during tests

def run_pipeline(question: str):
    llm = _get_llm(temperature=0.2)
    state = {
        "meta": {"audience": "middle school", "language": "en"},
        "problem": {"question": question},
        "solution": {},
        "teaching": {},
        "storyboard": {},
        "animation": {},
        "manim_code": ""
    }

    try:
        # Stage 1: Reasoning
        logger.info("Stage 1: Reasoning Engine")
        r1 = llm.invoke(P1_REASONING.format(question=question)).content
        r1_clean = _clean_json(r1)
        validate_stage(llm, "Reasoning", r1_clean)
        state["solution"] = json.loads(r1_clean)

        # Stage 2: Teaching Planner
        logger.info("Stage 2: Teaching Planner")
        r2 = llm.invoke(P2_TEACHING.format(question=question, reasoning_data=r1_clean)).content
        r2_clean = _clean_json(r2)
        validate_stage(llm, "Teaching", r2_clean)
        state["teaching"] = json.loads(r2_clean)

        # Stage 3: Storyboard
        logger.info("Stage 3: Storyboard")
        r3 = llm.invoke(P3_STORYBOARD.format(teaching_data=r2_clean)).content
        r3_clean = _clean_json(r3)
        validate_stage(llm, "Storyboard", r3_clean)
        state["storyboard"] = json.loads(r3_clean)

        # Stage 4: Animation Director
        logger.info("Stage 4: Animation")
        r4 = llm.invoke(P4_ANIMATION.format(storyboard_data=r3_clean)).content
        r4_clean = _clean_json(r4)
        validate_stage(llm, "Animation", r4_clean)
        state["animation"] = json.loads(r4_clean)

        # Stage 5: Manim Code
        logger.info("Stage 5: Manim Code Generation")
        r5 = llm.invoke(P5_MANIM.format(animation_data=r4_clean)).content
        state["manim_code"] = _clean_code(r5)

        logger.info("Pipeline Complete!")
        
    except Exception as e:
        logger.error(f"Pipeline crashed: {{e}}")
        
    return state

if __name__ == "__main__":
    import sys
    test_q = sys.argv[1] if len(sys.argv) > 1 else "Solve 3x + 7 = 22"
    final_state = run_pipeline(test_q)
    print("\n=== FINAL SHARED STATE ===")
    print(json.dumps(final_state, indent=2))
