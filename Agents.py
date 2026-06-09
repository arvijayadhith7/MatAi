# -*- coding: utf-8 -*-
"""
Agents.py v3 — AI Teacher Engine
Transforms MatAI from a formula-slideshow solver into a personalized AI tutor.
Generates narrative-driven visual hints (STORY → INSIGHT → MATH),
adaptive animation scripts, and comprehension quizzes.
"""
import os, re, json
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

load_dotenv()

from llm_client import NvidiaNimLLM
from toon_encoder import toon_encode_for_prompt

def _get_llm(temperature=0.2):
    return NvidiaNimLLM(temperature=temperature)

def _safe_print(label, text):
    safe = str(text).encode("utf-8", errors="replace").decode("utf-8")
    print(f"[{label}] {safe[:300]}")

def _safe_parse_json(raw):
    raw = re.sub(r'<think>.*?</think>', '', raw, flags=re.DOTALL).strip()
    if '<think>' in raw:
        raw = raw.split('<think>')[0].strip()
    raw = raw.strip()

    # Auto-fix "visual_hints": { "string1", "string2" } into a list [ "string1", "string2" ]
    match_vh = re.search(r'"visual_hints"\s*:\s*\{\s*(?:"[^"]*"\s*,\s*)*"[^"]*"\s*\}', raw, re.DOTALL)
    if match_vh:
        span = match_vh.span()
        sub = raw[span[0]:span[1]]
        sub_fixed = sub.replace('{', '[', 1)
        last_brace = sub_fixed.rfind('}')
        if last_brace != -1:
            sub_fixed = sub_fixed[:last_brace] + ']' + sub_fixed[last_brace+1:]
        raw = raw[:span[0]] + sub_fixed + raw[span[1]:]

    raw = re.sub(r'^```(?:json)?', '', raw, flags=re.IGNORECASE).strip()
    raw = re.sub(r'```$', '', raw).strip()
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        raw = match.group(0)

    parsed = json.loads(raw, strict=False)

    # Ensure solution_steps and visual_hints are formatted as strings if they are lists
    if isinstance(parsed.get("solution_steps"), list):
        parsed["solution_steps"] = "\n".join(parsed["solution_steps"])
    if isinstance(parsed.get("visual_hints"), list):
        parsed["visual_hints"] = "\n".join(parsed["visual_hints"])

    return parsed

# ── STORY-BASED VISUAL HINT TEMPLATES ─────────────────────────────────────────
# These force the LLM to generate NARRATIVE scenes, not formula slideshows.
# Structure: STORY PHASE → INSIGHT PHASE → MATH PHASE

VISUAL_HINT_EXAMPLES = """
EXAMPLE VISUAL HINTS BY TOPIC — use these as your template.
Every hint MUST follow the 3-ACT structure: STORY PHASE → INSIGHT PHASE → MATH PHASE.

ALGEBRA / EQUATIONS (e.g. solve 2x + 4 = 10):
  "STORY PHASE: Build a balance scale scene.
   Draw a Triangle at bottom-center as the fulcrum.
   Draw a horizontal Line on top as the beam.
   On the LEFT side: draw 2 small Square boxes labeled 'x' and 4 small Circle weights.
   On the RIGHT side: draw 10 small Circle weights.
   Narration text at bottom: 'Imagine a perfectly balanced scale.'
   Wait 3 seconds for the student to absorb.

   INSIGHT PHASE: Animate removing 4 Circle weights from BOTH sides simultaneously.
   The scale stays balanced. Show narration: 'Remove equal weight from both sides — it stays balanced!'
   Highlight the remaining objects: 2 boxes on left, 6 weights on right.
   Wait 2 seconds.

   MATH PHASE: FadeOut the scale scene.
   Show the equation: '2x + 4 = 10' in WHITE at top.
   Show step: 'Subtract 4 from both sides' in YELLOW.
   Show: '2x = 6' in YELLOW.
   Show: 'x = 3' in GREEN with SurroundingRectangle."

TRIGONOMETRY / UNIT CIRCLE (e.g. find sin 35°):
  "STORY PHASE: Build a Ferris wheel scene.
   Draw a large Circle as the wheel. Draw small Circle 'cabins' at 0°, 90°, 180°, 270°.
   Draw a DashedLine as the ground.
   Animate one cabin moving along the wheel to 35°.
   Narration: 'How HIGH above the ground is this cabin?'
   Wait 3 seconds.

   INSIGHT PHASE: Draw a vertical Line from the cabin down to the ground in RED.
   Label it 'height = sin(θ)'. Draw a horizontal line from center to the projection.
   Narration: 'The height of any point on a circle IS the sine of the angle!'
   Wait 2 seconds.

   MATH PHASE: FadeOut the Ferris wheel.
   Draw a clean unit circle. Mark 35°. Draw the vertical projection.
   Show calculation: 'sin(35°) ≈ 0.574' in GREEN with SurroundingRectangle."

FRACTIONS / ARITHMETIC (e.g. 1/2 + 1/3):
  "STORY PHASE: Build a pizza sharing scene.
   Draw 2 Circle 'pizzas' side by side.
   First pizza: draw a Line cutting it in half, shade one half in BLUE.
   Label: 'You eat 1/2'.
   Second pizza: draw 2 Lines cutting it in thirds, shade one third in GREEN.
   Label: 'Friend eats 1/3'.
   Narration: 'How much pizza was eaten in total?'
   Wait 3 seconds.

   INSIGHT PHASE: Draw a third Circle below. Cut it into 6 equal slices.
   Narration: 'To compare, cut both into the SAME number of slices — 6 each!'
   Shade 3 slices BLUE (= 1/2) and 2 slices GREEN (= 1/3).
   Count total: 5 out of 6 shaded.
   Wait 2 seconds.

   MATH PHASE: FadeOut pizza scene.
   Show: '1/2 + 1/3' in WHITE.
   Show: '= 3/6 + 2/6' in YELLOW.
   Show: '= 5/6' in GREEN with SurroundingRectangle."

SPEED / DISTANCE / TIME:
  "STORY PHASE: Build a train scene.
   Draw a long Rectangle(width=4, height=0.8, color=BLUE) as the train body.
   Add 2 small Circle(radius=0.25, color=WHITE) as wheels underneath.
   Draw a DashedLine across the screen as the track.
   Draw a stick figure person: Circle(radius=0.15) head + Line body, standing near the track.
   Animate the train sliding RIGHT along the track past the person.
   Show a timer counting up: '1s... 2s... 3s...' as the train moves.
   Narration: 'The train takes 12 seconds to completely pass this man.'
   Wait 3 seconds.

   INSIGHT PHASE: Freeze the scene. Draw a Brace under the train labeled 'Train Length = L'.
   Draw an Arrow showing the distance traveled.
   Narration: 'In 12 seconds, the train covered exactly its own length. So Distance = Length!'
   Wait 2 seconds.

   MATH PHASE: FadeOut the scene.
   Show: 'Speed = Distance ÷ Time' in WHITE.
   Show: 'Speed = 180 ÷ 12' in YELLOW.
   Show: 'Speed = 15 m/s' in GREEN with SurroundingRectangle."

GEOMETRY / TRIANGLES (e.g. find area of triangle):
  "STORY PHASE: Draw a house scene.
   Rectangle(width=3, height=2) as the house body.
   Polygon (triangle) on top as the roof.
   Narration: 'How much material do we need for this triangular roof?'
   Wait 3 seconds.

   INSIGHT PHASE: Separate the triangle from the house. Enlarge it.
   Draw a DashedLine for the height from apex to base.
   Label base 'b' and height 'h' with Brace objects.
   Narration: 'The area of any triangle needs just two measurements: base and height.'
   Wait 2 seconds.

   MATH PHASE: FadeOut the house.
   Show formula: 'Area = ½ × base × height' in WHITE.
   Substitute values and solve."

CALCULUS / DERIVATIVES:
  "STORY PHASE: Draw a hill scene.
   Use FunctionGraph to draw a curve (the hill).
   Draw a small Circle 'ball' on the curve.
   Animate the ball rolling along the curve.
   Narration: 'How steep is the hill at this exact point?'
   Wait 3 seconds.

   INSIGHT PHASE: Draw a tangent Line at the ball's position.
   Narration: 'The steepness at any point IS the derivative — the slope of this tangent line!'
   Show the tangent line rotating as the ball moves to show slope changes.
   Wait 2 seconds.

   MATH PHASE: FadeOut the hill.
   Show the function and derivative calculation step by step."
"""

# ── STUDENT PROFILE ADAPTATION RULES ─────────────────────────────────────────
STUDENT_ADAPTATION_RULES = """
STUDENT PROFILE ADAPTATION — adjust your visual hints based on this data:

Student Level: {current_level}
Learning Pace: {learning_pace}
Learning Style: {learning_style}
Weak Topics: {weak_topics}
Common Errors: {common_errors}

ADAPTATION RULES:
| Condition | What to Change |
|-----------|---------------|
| Level = Beginner | Use MORE story steps, add extra narration, explain every "why" |
| Level = Advanced | SKIP the story phase, go straight to INSIGHT, add shortcut methods |
| Pace = slow | Add extra wait times, break complex steps into smaller sub-steps |
| Pace = fast | Compress steps, fewer narration pauses |
| Style = visual | Emphasize diagrams and shapes, minimize on-screen text |
| Common errors include sign mistakes | Add a "⚠️ WATCH OUT" step highlighting the sign issue |
| Common errors include skipping steps | Break each step into explicit sub-steps, add recap |
"""

# ── Pre-processor prompt ──────────────────────────────────────────────────────
_PREPROCESS_PROMPT = PromptTemplate.from_template(
"""You are MatAI's AI Teacher — a visual storytelling expert who teaches math through narrative and visual metaphors. Analyze the student's question and produce structured output for a personalized math animation.

{visual_hint_examples}

{student_adaptation}

---
COLOR RULES:
| Purpose                  | Color       |
|--------------------------|-------------|
| Main equation / formula  | WHITE       |
| Key variable / highlight | BLUE        |
| Steps / working          | YELLOW      |
| Warning / important note | ORANGE      |
| Final answer             | GREEN       |
| Error / cancellation     | RED         |
| Axis / grid              | GRAY        |
| Background               | BLACK       |

MANIM OBJECTS YOU CAN USE:
- Shapes: Circle, Rectangle, Square, Polygon, Line, Arrow, Arc, Brace, DashedLine
- Text: Text, MathTex, Tex (Use Text for narration and labels)
- Effects: SurroundingRectangle, Cross, Underline
- Layout: VGroup, HGroup, LEFT, RIGHT, UP, DOWN, ORIGIN
- Animation: FadeIn, FadeOut, Write, DrawBorderThenFill, Transform, MoveAlongPath, Indicate, Create

RULES:
- KEEP IT SIMPLE: A good visual metaphor uses 2-3 clean shapes max. Do not clutter the screen with dozens of pipes, arrows, and labels.
- SHAPE SIZES: NEVER suggest a shape with height > 3.0 or width > 6.0.
- STEP-BY-STEP: Your visual hints MUST introduce elements sequentially. Say "FadeIn the tank. Wait. Then FadeIn pipe A. Wait."
- LABEL PLACEMENT: NEVER place labels at ORIGIN if a shape is there. Use `.next_to(Y, UP)` or `.next_to(Y, DOWN)`.
- MATH LAYOUT: All mathematical steps MUST be in a vertical VGroup using `.arrange(DOWN)`.
- Always end with a green SurroundingRectangle around the final answer.
- Do NOT show all steps at once — clear previous elements with FadeOut before new phases.
- HEIGHT & SCREEN CONSTRAINT: Max 3 lines of math on screen at once.
- NARRATION TEXT: Include narration text instructions (what the "teacher voice" would say at each moment).

CRITICAL 3-ACT STRUCTURE:
Your "visual_hints" MUST follow this exact structure:
1. STORY PHASE — A real-world visual metaphor that makes the concept tangible
2. INSIGHT PHASE — The "aha moment" that bridges the story to the math
3. MATH PHASE — The actual calculation, clean and well-laid-out

---

Now analyze this question: {question}

Return ONLY a raw JSON object — no markdown, no explanation, no code fences.

The "visual_hints" field is the MOST IMPORTANT field.
It MUST start with "STORY PHASE:" and contain all three acts.
Be specific about: shape types, colors, positions, labels, narration text, wait times.

Return this exact schema:
{{
  "problem_description": "<one sentence: what this problem is asking>",
  "solution_steps": "<numbered list of exact mathematical steps with calculated values>",
  "visual_hints": "<detailed 3-act scene description: STORY PHASE, INSIGHT PHASE, MATH PHASE>"
}}""")


def _process_question(question, user_id="anonymous"):
    """Pre-process question with student profile awareness."""
    from memory import get_student_weakness_data

    weakness = get_student_weakness_data(user_id)
    student_adaptation = STUDENT_ADAPTATION_RULES.format(
        current_level=weakness["current_level"],
        learning_pace=weakness["learning_pace"],
        learning_style=weakness["learning_style"],
        weak_topics=", ".join(weakness["weak_topics"]),
        common_errors=", ".join(weakness["common_errors"]),
    )

    llm = _get_llm(temperature=0.1)
    prompt = _PREPROCESS_PROMPT.format(
        question=question,
        visual_hint_examples=VISUAL_HINT_EXAMPLES,
        student_adaptation=student_adaptation,
    )
    raw = llm.invoke(prompt).content
    _safe_print("PreProcess", raw)
    return _safe_parse_json(raw)

_EXPLAIN_PROMPT = PromptTemplate.from_template(
"""You are an expert math tutor. Provide a very simple, direct, and easy-to-understand step-by-step explanation.

Problem: {problem_description}
Solution steps: {solution_steps}

Instructions:
- Explain the solution in short, simple steps.
- Avoid long, verbose paragraphs or excessive filler text.
- Use clear math equations and simple, everyday language.
- Explain the rule or formula used in 1 short sentence per step.
- Keep it extremely concise and easy to read.

Write the explanation as clear steps.""")


def solution_explainer_chain(problem_description, solution_steps):
    llm = _get_llm(temperature=0.5)
    raw = llm.invoke(_EXPLAIN_PROMPT.format(
        problem_description=problem_description,
        solution_steps=solution_steps,
    )).content
    raw = re.sub(r'<think>.*?</think>', '', raw, flags=re.DOTALL).strip()
    if '<think>' in raw:
        raw = raw.split('<think>')[0].strip()
    _safe_print("Explainer", raw)
    return raw

# ── HTML formatter ────────────────────────────────────────────────────────────
_HTML_PROMPT = PromptTemplate.from_template(
"""Convert this math explanation into clean, readable HTML for a dark-themed website.

Rules:
- <h3 style="color:#6C63FF"> for step headers
- <p style="color:#C0C0D8;line-height:1.8"> for body paragraphs
- <strong style="color:#a49bff"> for key math terms and formulas
- <code style="background:#0D0D14;color:#6C63FF;padding:2px 6px;border-radius:4px"> for expressions
- <em style="color:#8888AA"> for the analogy section
- <div style="background:#161622;border:1px solid #6C63FF33;border-radius:8px;padding:12px;margin:12px 0">
  for the final answer box
- Return ONLY valid HTML. No DOCTYPE. No html/body tags. No markdown. No fences.

Text: {text}""")

def solution_to_html(text):
    llm = _get_llm(temperature=0.1)
    raw = llm.invoke(_HTML_PROMPT.format(text=text)).content.strip()
    raw = re.sub(r'<think>.*?</think>', '', raw, flags=re.DOTALL).strip()
    if '<think>' in raw:
        raw = raw.split('<think>')[0].strip()
    raw = re.sub(r'^```html?', '', raw, flags=re.IGNORECASE).strip()
    raw = re.sub(r'```$', '', raw).strip()
    _safe_print("HTML", raw)
    return raw

# ── Animation Script Generator ────────────────────────────────────────────────
_ANIMATION_SCRIPT_PROMPT = PromptTemplate.from_template(
"""You are MatAI's Animation Script Generator.

Your job is to convert a math problem and student profile into a precise, step-by-step animation script for a Motion Canvas developer to implement.

You do NOT write code. You write clear, structured animation instructions that a developer can follow to build the scene in Motion Canvas.

Always respond in this exact structure:

### SCENE_OVERVIEW
- Topic: [math topic]
- Total estimated duration: [X seconds]
- Difficulty level: [Beginner / Intermediate / Advanced]
- Personalization applied: [list what was adjusted based on student weakness]

### CANVAS_SETUP
- Background color: [hex]
- Canvas size: 1920 x 1080
- Primary text color: [hex]
- Accent highlight color: [hex]
- Warning highlight color: [hex]
- Font: [font name, size]

### ANIMATION_STEPS

Each step must follow this format exactly:

STEP [N] — [Step Title]
- Duration: [X seconds]
- What appears: [describe every element that appears on screen]
- Animation: [describe exactly how it enters — fade in, draw, slide, scale up, etc.]
- Highlight: [which word, symbol, or object gets highlighted and in what color]
- Voiceover: "[exact words the AI voice will speak]"
- Pacing note: [fast / normal / slow — based on student level]
- Camera: [static / zoom in / pan to X / focus on Y]

### TRANSITION_RULES
- Between steps: [fade / wipe / hold / zoom out]
- Duration of each transition: [X ms]
- Exception: [any step that uses a different transition]

### ACCESSIBILITY_NOTES
- [accessibility note 1]
- [accessibility note 2]
- [accessibility note 3]

## PERSONALIZATION RULES

Use the student weakness data to adjust the script:

| Student Level     | Adjustments to Apply                                              |
|-------------------|-------------------------------------------------------------------|
| Weak in topic     | Slower pacing, more visual steps, extra example at the end       |
| Intermediate      | Normal pacing, standard steps                                     |
| Advanced          | Faster pacing, skip basic steps, add proof or shortcut at end    |
| Makes sign errors | Highlight +/- symbols in red, add a dedicated "watch out" step   |
| Skips steps       | Break each step into smaller sub-steps, add recap at end         |
| Visual learner    | Add more diagram frames, reduce text on screen                   |

## RULES

DO:
- Write voiceover in second person ("Now you can see...", "Notice how...")
- Keep each step to one concept only
- Use simple, clear language for beginner levels
- Always end with a "Key Takeaway" step that summarizes the solution
- Always include a "Common Mistake" step based on the student's weakness data

DO NOT:
- Write Motion Canvas code
- Use cinematic language ("dramatic zoom", "epic reveal")
- Combine multiple math concepts in one step
- Use passive voice in voiceover
- Skip the Canvas Setup section

---

---

Now generate the animation script for:

{problem_data}

{student_data}""")


def generate_animation_script(structured, user_id="anonymous"):
    """
    Generate a structured animation script for a Motion Canvas developer.
    Uses the student's weakness data from memory for personalization.
    """
    from memory import get_student_weakness_data

    weakness = get_student_weakness_data(user_id)
    llm = _get_llm(temperature=0.3)

    raw = llm.invoke(_ANIMATION_SCRIPT_PROMPT.format(
        problem_data=toon_encode_for_prompt({
            "problem_description": structured.get("problem_description", ""),
            "solution_steps": structured.get("solution_steps", "")
        }, "Math Problem Data"),
        student_data=toon_encode_for_prompt(weakness, "Student Weakness Data")
    )).content

    raw = re.sub(r'<think>.*?</think>', '', raw, flags=re.DOTALL).strip()
    if '<think>' in raw:
        raw = raw.split('<think>')[0].strip()

    _safe_print("AnimScript", raw)
    return raw


# ── Quiz Generation Chain ─────────────────────────────────────────────────────
_QUIZ_PROMPT = PromptTemplate.from_template(
"""You are MatAI's Quiz Generator — an AI teacher who creates comprehension-check questions AFTER explaining a math concept.

Your goal is NOT to test memorization. Your goal is to verify the student truly UNDERSTOOD the concept by asking questions that require applying the same logic to a slightly different scenario.

Problem that was just taught:

{problem_data}

{student_data}

Generate exactly 2 quiz questions.

QUESTION DESIGN RULES:
- Question 1: A "twist" on the original problem (change one number or condition)
- Question 2: A conceptual question testing WHY a step was done (not WHAT)
- For Beginner students: make options clearly distinct, include one obviously wrong "trap" option
- For Advanced students: make options closer together, require careful reasoning
- Each question must have exactly 4 options
- The "correct" field is the 0-based index of the correct option
- The "explanation" must explain WHY the correct answer is right AND why the most common wrong answer is wrong

Return ONLY a raw JSON object with this exact schema:
{{
  "questions": [
    {{
      "question": "<the question text>",
      "options": ["<option A>", "<option B>", "<option C>", "<option D>"],
      "correct": <0-based index>,
      "explanation": "<why correct answer is right, and why the trap answer is wrong>"
    }}
  ]
}}

No markdown. No code fences. No explanation outside the JSON.""")


def generate_quiz(structured, user_id="anonymous"):
    """Generate comprehension-check quiz questions based on the solved problem."""
    from memory import get_student_weakness_data

    weakness = get_student_weakness_data(user_id)
    llm = _get_llm(temperature=0.4)

    try:
        raw = llm.invoke(_QUIZ_PROMPT.format(
            problem_data=toon_encode_for_prompt({
                "problem_description": structured.get("problem_description", ""),
                "solution_steps": structured.get("solution_steps", "")
            }, "Math Problem Data"),
            student_data=toon_encode_for_prompt(weakness, "Student Weakness Data")
        )).content

        raw = re.sub(r'<think>.*?</think>', '', raw, flags=re.DOTALL).strip()
        if '<think>' in raw:
            raw = raw.split('<think>')[0].strip()

        _safe_print("Quiz", raw)
        quiz_data = _safe_parse_json(raw)

        # Validate structure
        if "questions" not in quiz_data or not isinstance(quiz_data["questions"], list):
            raise ValueError("Missing 'questions' array in quiz response")

        for q in quiz_data["questions"]:
            if not all(k in q for k in ("question", "options", "correct", "explanation")):
                raise ValueError(f"Malformed quiz question: {q}")
            q["correct"] = int(q["correct"])

        return quiz_data

    except Exception as e:
        _safe_print("QuizError", str(e))
        # Return a safe fallback quiz
        return {
            "questions": [
                {
                    "question": "Did you understand the solution steps shown above?",
                    "options": [
                        "Yes, I understood every step",
                        "I understood most of it",
                        "I need to review some steps",
                        "I didn't understand the approach"
                    ],
                    "correct": 0,
                    "explanation": "Great! If you understood every step, try solving a similar problem on your own to reinforce your learning."
                }
            ]
        }


# ── AgentManager ──────────────────────────────────────────────────────────────
def AgentManager(question, **kwargs):
    _safe_print("Agent", f"Question: {question}")
    user_id = kwargs.get("user_id", "anonymous")

    # Step 1: Pre-process with student profile awareness
    structured = _process_question(question, user_id=user_id)
    _safe_print("Structured", json.dumps(structured, ensure_ascii=False))

    problem_description = structured.get("problem_description", question)
    solution_steps      = structured.get("solution_steps", "")

    # Step 2: Generate text explanation
    text_solution = solution_explainer_chain(problem_description, solution_steps)

    # Step 3: Generate Animation Script (for the infographic tab)
    animation_script = generate_animation_script(structured, user_id=user_id)

    # Step 4: Generate the Manim video — now with animation_script for narration/pacing
    from dust import run_animation_pipeline
    video_url = run_animation_pipeline(structured, animation_script=animation_script, user_id=user_id)

    # Step 5: Generate comprehension quiz
    quiz_data = generate_quiz(structured, user_id=user_id)

    # Step 6: Format HTML
    html_solution = solution_to_html(text_solution)

    # Step 7: Get student level for frontend badge
    from memory import get_student_weakness_data
    weakness = get_student_weakness_data(user_id)

    return {
        "html_solution":    html_solution,
        "video_url":        video_url,
        "video_path":       video_url,
        "animation_script": animation_script,
        "quiz":             quiz_data,
        "student_level":    weakness["current_level"],
    }
