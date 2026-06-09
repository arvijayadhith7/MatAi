# -*- coding: utf-8 -*-
"""
dust.py v3 — Story-Based Manim Animation Engine
Generates narrative-driven Manim animations with visual metaphors,
shape recipes, narration text, and adaptive pacing.
"""
import os, re, subprocess, sys, glob, time, uuid, shutil
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

load_dotenv()

RENDERS_DIR = os.path.join("static", "renders")
SCENE_FILE  = "generated_scene.py"
os.makedirs(RENDERS_DIR, exist_ok=True)

from llm_client import NvidiaNimLLM

def _get_llm(temperature=0.2):
    return NvidiaNimLLM(temperature=temperature)

def _find_newest_mp4(root):
    files = glob.glob(os.path.join(root, "**", "*.mp4"), recursive=True)
    # Exclude partial movie files
    files = [f for f in files if "partial_movie_files" not in f]
    return max(files, key=os.path.getmtime) if files else None

def _copy_to_flat(src, uid):
    dest = os.path.join(RENDERS_DIR, f"{uid}.mp4")
    shutil.copy2(src, dest)
    return dest

def _strip_fences(raw):
    raw = re.sub(r'<think>.*?</think>', '', raw, flags=re.DOTALL).strip()
    if '<think>' in raw:
        raw = raw.split('<think>')[0].strip()
    raw = raw.strip()
    raw = re.sub(r'^```python', '', raw, flags=re.IGNORECASE).strip()
    raw = re.sub(r'^```', '', raw).strip()
    raw = re.sub(r'```$', '', raw).strip()
    return raw

# ── MASTER PROMPT ─────────────────────────────────────────────────────────────
_PROMPT = PromptTemplate.from_template(
"""You are a Manim Community Edition v0.20 expert AND a visual storytelling teacher.
Generate a COMPLETE, ERROR-FREE Python animation script that TEACHES through narrative.

═══════════════════════════════════════════════════════════════
NARRATIVE ANIMATION STRUCTURE (MANDATORY — every video MUST follow this)
═══════════════════════════════════════════════════════════════

Your animation MUST have exactly 3 ACTS:

ACT 1 — STORY SCENE (the hook):
  Build a real-world visual metaphor using shapes.
  Example: For speed/distance, build a train from rectangles + circles,
  animate it moving along a DashedLine, show a stick figure watching.
  Add narration Text at the bottom explaining the scene.
  Use self.wait(3) to let the student absorb.

ACT 2 — INSIGHT SCENE (the "aha!" moment):
  Freeze the story and highlight the key insight.
  Example: Draw a Brace under the train showing "Length = Distance traveled".
  Add narration: "In 12 seconds, the train covers exactly its own length!"
  This bridges the visual story to the mathematical formula.

ACT 3 — MATH SCENE (the derivation):
  FadeOut the story scene completely.
  Show clean mathematical steps (max 3 lines at a time).
  End with final answer in GREEN with SurroundingRectangle.

═══════════════════════════════════════════════════════════════
SHAPE RECIPE LIBRARY — reusable patterns for building story scenes
═══════════════════════════════════════════════════════════════

# TRAIN (use for speed/distance problems):
train_body = Rectangle(width=4, height=0.8, color=BLUE, fill_opacity=0.8)
wheel1 = Circle(radius=0.25, color=WHITE, fill_opacity=1).next_to(train_body, DOWN, buff=-0.1).shift(LEFT * 1.2)
wheel2 = Circle(radius=0.25, color=WHITE, fill_opacity=1).next_to(train_body, DOWN, buff=-0.1).shift(RIGHT * 1.2)
train = VGroup(train_body, wheel1, wheel2)

# PERSON / STICK FIGURE (use for observer in motion problems):
head = Circle(radius=0.15, color=YELLOW, fill_opacity=1)
body_line = Line(head.get_bottom(), head.get_bottom() + DOWN * 0.6, color=YELLOW)
person = VGroup(head, body_line)

# ROAD / TRACK:
track = DashedLine(start=LEFT * 6.5, end=RIGHT * 6.5, color=GRAY, dash_length=0.3)

# BALANCE SCALE (use for equation solving):
fulcrum = Triangle(color=WHITE, fill_opacity=0.5).scale(0.4)
beam = Line(LEFT * 2.5, RIGHT * 2.5, color=WHITE, stroke_width=4)

# PIZZA / PIE (use for fractions):
pizza = Circle(radius=1.5, color=ORANGE, fill_opacity=0.3)

# TIMER TEXT (animate with .become()):
timer = Text("⏱ 0s", font_size=24, color=YELLOW)
# To update: timer.become(Text("⏱ 5s", font_size=24, color=YELLOW).move_to(timer))

# NARRATION TEXT (always at bottom of screen):
narration = Text("Your narration here", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)

═══════════════════════════════════════════════════════════════
HARD RULES — every violation causes a crash
═══════════════════════════════════════════════════════════════

1. Class: exactly `class MyScene(Scene):`
2. Import: ONLY `from manim import *` — nothing else
3. NO MathTex, NO Tex, NO LaTeX strings (r"..." with backslashes)
   Use ONLY Text() with Unicode: x², x³, √, π, θ, ±, ≤, ≥, ≠, →
4. VALID COLOR NAMES only:
   WHITE, BLACK, GRAY, BLUE, BLUE_B, BLUE_D, GREEN, GREEN_B,
   TEAL, RED, ORANGE, YELLOW, PURPLE, PINK, GOLD, MAROON
   NO: INDIGO, CYAN, VIOLET, LIGHT_BLUE (these crash)
5. VGroup arrange syntax:
   CORRECT:   VGroup(a,b,c).arrange(DOWN, buff=0.5)
   WRONG:     VGroup(a,b,c).arrange(DOWN, buff=0.5, center=True)
6. SurroundingRectangle syntax:
   CORRECT:   SurroundingRectangle(obj, color=GREEN, buff=0.2)
   WRONG:     SurroundingRectangle(obj, GREEN, 0.2)
7. Every object must be ADDED before playing:
   self.play(FadeIn(obj))    ← correct
   self.add(obj)             ← also fine for static
8. Screen bounds: x ∈ [-6.5, 6.5], y ∈ [-3.5, 3.5]
9. FadeOut every group before showing the next group
10. You MUST follow the `Visual approach` exactly. Draw shapes as instructed.
11. STRICT ZONING SYSTEM (CRITICAL TO PREVENT TEXT/SHAPE OVERLAP):
    The Manim screen spans y from -4 (bottom) to +4 (top). You MUST respect these zones:
    - TITLE ZONE (y = 3.0 to 4.0): `title.to_edge(UP, buff=0.3)`. Nothing else goes here.
    - VISUAL ZONE (y = -1.5 to 2.5): All shapes, tanks, trains, and their labels go here.
         * MAX SHAPE HEIGHT: 3.0. MAX SHAPE WIDTH: 8.0.
         * Explicitly center large shapes slightly lower: `shape.move_to(DOWN * 0.5)`
         * If a shape has a label above it (`.next_to(shape, UP)`), the shape MUST be shifted down so the label stays below y=2.5.
    - NARRATION ZONE (y = -3.0 to -4.0): `Text("...").to_edge(DOWN, buff=0.4)`.
    - MATH ZONE: When calculating, FadeOut the visual zone and put math at `ORIGIN`.
    - CLAMPING: NEVER place any object or coordinate below y=-3.5 or above y=3.5. If you are stacking items (e.g. arrows below a tank), and it goes below y=-3.0, you MUST FadeOut the old items before drawing new ones.
12. PACING & STEP-BY-STEP: {pacing_instruction}
    - Animate elements sequentially. Play one or two FadeIns at a time, followed by a wait.
    - Do NOT dump 6 objects on the screen at once.
13. SAFE SHAPES: Do not use Table, Matrix, or Array classes. Use VGroup of Squares with Text.
14. ARC CLASS: Use `radius`, `start_angle`, and `angle`. Do NOT use `end_angle`.
15. GEOMETRY / COORDINATES: Project directly — Line(P, [P[0],0,0]) not complex numpy math.
16. CURVE PLOTTING: Use `axes.plot(lambda x: f(x))` on axes, or `FunctionGraph(lambda x: f(x))` standalone.
17. SCREEN SPACE: Max 3 math lines at once. FadeOut before showing more. Nothing below y = -2.8.
18. MULTIPLE OBJECTS: If arranging many items (like multiple pipes), scale them down e.g., `Rectangle(width=0.5, height=1.5)` so they fit without breaking the zones.
19. NARRATION TEXT: Every major scene MUST have a narration Text() at `.to_edge(DOWN, buff=0.4)` explaining what's happening. FadeOut narration before changing it.
20. OVERRIDE SIZES: If the visual approach asks for a shape (e.g. Tank) with height=6 or width=6, IGNORE it. You must enforce max height=3.0.

═══════════════════════════════════════════════════════════════
ADDITIONAL SHAPE RECIPES
═══════════════════════════════════════════════════════════════

# TANK & PIPES (for work/tank problems):
tank = Rectangle(width=3, height=3, color=BLUE).move_to(DOWN * 0.5)
pipe1 = Rectangle(width=0.5, height=1.5, color=GREEN).next_to(tank, LEFT, buff=0)
pipe2 = Rectangle(width=0.5, height=1.5, color=RED).next_to(tank, RIGHT, buff=0)
water = Rectangle(width=3, height=1.5, color=BLUE, fill_opacity=0.5).move_to(tank.get_bottom() + UP * 0.75)

═══════════════════════════════════════════════════════════════
EXAMPLE: CLEAN STORY-BASED ANIMATION
═══════════════════════════════════════════════════════════════

```python
from manim import *

class MyScene(Scene):
    def construct(self):
        # ── ACT 1: STORY SCENE ──
        title = Text("Speed, Distance & Time", font_size=36, color=BLUE)
        title.to_edge(UP, buff=0.3)
        self.play(FadeIn(title))

        # Build the train
        train_body = Rectangle(width=4, height=0.8, color=BLUE, fill_opacity=0.8)
        wheel1 = Circle(radius=0.25, color=WHITE, fill_opacity=1).next_to(train_body, DOWN, buff=-0.1).shift(LEFT * 1.2)
        wheel2 = Circle(radius=0.25, color=WHITE, fill_opacity=1).next_to(train_body, DOWN, buff=-0.1).shift(RIGHT * 1.2)
        train = VGroup(train_body, wheel1, wheel2).shift(LEFT * 4)

        # Build the track and person
        track = DashedLine(start=LEFT * 6.5, end=RIGHT * 6.5, color=GRAY, dash_length=0.3).shift(DOWN * 0.5)
        head = Circle(radius=0.15, color=YELLOW, fill_opacity=1).shift(RIGHT * 2 + UP * 0.5)
        body_line = Line(head.get_bottom(), head.get_bottom() + DOWN * 0.6, color=YELLOW)
        person = VGroup(head, body_line)

        narration1 = Text("Watch the train pass the man...", font_size=20, color=YELLOW)
        narration1.to_edge(DOWN, buff=0.4)

        self.play(FadeIn(track), FadeIn(person), FadeIn(narration1))
        self.play(FadeIn(train))
        self.play(train.animate.shift(RIGHT * 8), run_time=3)
        self.wait(2)

        # ── ACT 2: INSIGHT SCENE ──
        self.play(FadeOut(narration1))
        train.move_to(ORIGIN + UP * 0.5)
        self.play(FadeIn(train))

        brace = Brace(train_body, DOWN, color=GREEN)
        brace_label = Text("Train Length = 180m", font_size=20, color=GREEN).next_to(brace, DOWN)

        narration2 = Text("The train covers its own length in 12 seconds!", font_size=20, color=YELLOW)
        narration2.to_edge(DOWN, buff=0.4)

        self.play(Create(brace), FadeIn(brace_label), FadeIn(narration2))
        self.wait(3)

        # ── ACT 3: MATH SCENE ──
        story_group = VGroup(train, track, person, brace, brace_label, narration2)
        self.play(FadeOut(story_group))

        eq1 = Text("Speed = Distance ÷ Time", font_size=28, color=WHITE)
        eq2 = Text("Speed = 180 ÷ 12", font_size=28, color=YELLOW)
        eq3 = Text("Speed = 15 m/s", font_size=32, color=GREEN)
        math_group = VGroup(eq1, eq2, eq3).arrange(DOWN, buff=0.5).move_to(ORIGIN)

        self.play(FadeIn(eq1))
        self.wait(1)
        self.play(FadeIn(eq2))
        self.wait(1)
        self.play(FadeIn(eq3))

        final_box = SurroundingRectangle(eq3, color=GREEN, buff=0.2)
        self.play(Create(final_box))
        self.wait(3)
```


Now write the complete script for this problem.
Return ONLY raw Python code — no markdown, no explanation, no fences.

Problem: {problem_description}
Steps to animate: {solution_steps}
Visual approach: {visual_hints}
Animation director notes: {animation_notes}""")

_FIXER = PromptTemplate.from_template(
"""Fix this Manim v0.20 Python code. It produced the error below.

RULES:
- Class must be MyScene(Scene)
- from manim import * ONLY
- NO MathTex/Tex/LaTeX
- Valid colors: WHITE BLACK GRAY BLUE BLUE_B BLUE_D GREEN GREEN_B
  TEAL RED ORANGE YELLOW PURPLE PINK GOLD MAROON
- VGroup(a,b).arrange(DOWN, buff=0.5) — no extra kwargs
- SurroundingRectangle(obj, color=GREEN, buff=0.2)
- FadeOut every group before next FadeIn
- STRICT ZONES: 
  * TITLE: `to_edge(UP, buff=0.3)` (y=3.0 to 4.0). Nothing else here.
  * SHAPES: Center at `DOWN * 0.5`. Max height 3.0, Max width 8.0.
  * LABELS: If `next_to(shape, UP)`, shift shape DOWN so label stays below y=2.5.
  * NARRATION: `to_edge(DOWN, buff=0.4)` (y=-3.0 to -4.0).
- SAFE SHAPES: No Table, Matrix, Array. Use VGroup of Squares with Text.
- Final answer: VGroup(answer, box).move_to(ORIGIN)
- Arc: Use start_angle and angle only. NOT end_angle.
- Geometry: Use coordinate mapping e.g. Line(P, [P[0],0,0])
- Curve plotting: Use axes.plot() or FunctionGraph(), NOT ParametricFunction with scalar returns.
- Screen space: Max 3 math lines at once. FadeOut before more. Nothing below y = -2.8.
- Shape overlap: Text never overlaps Rectangles. Use .arrange(RIGHT, buff=0.5).
- ALL math equations MUST be in VGroup arranged vertically.
- Narration Text: use .to_edge(DOWN, buff=0.4) for narration text.

- Return ONLY fixed Python code. No explanation. No fences.

Broken code:
{code}

Error:
{error}

Fixed code:""")

def _generate_code(structured, animation_script="", user_id="anonymous"):
    """Generate Manim code with story-based narrative and adaptive pacing."""
    from memory import get_student_weakness_data

    weakness = get_student_weakness_data(user_id)
    pace = weakness.get("learning_pace", "normal")

    # Build pacing instruction based on student level
    if pace == "slow":
        pacing = "SLOW LEARNER — use self.wait(3) after every scene, self.wait(2) after every math step. Add extra narration text explaining WHY each step is done."
    elif pace == "fast":
        pacing = "FAST LEARNER — use self.wait(1) between scenes, self.wait(0.5) between math steps. Skip basic narration, focus on the key insight."
    else:
        pacing = "NORMAL PACE — use self.wait(2) after story scenes, self.wait(1) after math steps."

    # Extract voiceover/narration hints from the animation script (if available)
    animation_notes = ""
    if animation_script:
        # Extract voiceover lines to use as narration Text() in the Manim scene
        voiceover_lines = re.findall(r'Voiceover:\s*["""](.+?)["""]', animation_script, re.IGNORECASE)
        if voiceover_lines:
            animation_notes = "NARRATION TEXT TO INCLUDE (show these as Text() at bottom of screen):\n"
            for i, line in enumerate(voiceover_lines[:6], 1):  # Cap at 6 narration beats
                animation_notes += f"  {i}. \"{line}\"\n"
        else:
            animation_notes = "No specific narration provided. Generate appropriate narration Text() for each scene."
    else:
        animation_notes = "No animation script provided. Generate appropriate narration Text() for each scene."

    llm = _get_llm(0.2)
    raw = llm.invoke(_PROMPT.format(
        problem_description=structured.get("problem_description",""),
        solution_steps=structured.get("solution_steps",""),
        visual_hints=structured.get("visual_hints",""),
        animation_notes=animation_notes,
        pacing_instruction=pacing,
    )).content
    code = _strip_fences(raw)

    # DEBUG: print generated code
    enc = sys.stdout.encoding or "utf-8"
    print("\n" + "="*60)
    print("GENERATED MANIM CODE:")
    print("="*60)
    print(code.encode(enc, errors="replace").decode(enc))
    print("="*60 + "\n")

    return code

def _fix_code(code, error):
    llm = _get_llm(0.1)
    raw = llm.invoke(_FIXER.format(
        code=code, error=error[:3000]
    )).content
    fixed = _strip_fences(raw)
    enc = sys.stdout.encoding or "utf-8"
    print("\n" + "="*60)
    print("FIXED MANIM CODE:")
    print("="*60)
    print(fixed[:1000].encode(enc, errors="replace").decode(enc))
    print("="*60 + "\n")

    return fixed

def check_and_fix_code(code, uid, max_retries=5):
    current_code = code
    for attempt in range(1, max_retries + 1):
        print(f"\n[Render] == Attempt {attempt}/{max_retries} ==")

        with open(SCENE_FILE, "w", encoding="utf-8") as f:
            f.write(current_code)

        cmd = [
            sys.executable, "-m", "manim",
            SCENE_FILE, "MyScene",
            "-ql",
            "--media_dir", RENDERS_DIR,
            "--disable_caching",
        ]
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=180,
            )
        except subprocess.TimeoutExpired:
            print("[Render] TIMEOUT after 180s")
            current_code = _fix_code(current_code, "Subprocess timed out after 180 seconds.")
            continue

        if result.returncode == 0:
            mp4 = _find_newest_mp4(RENDERS_DIR)
            if mp4:
                dest = _copy_to_flat(mp4, uid)
                url = "/" + dest.replace("\\", "/")
                print(f"[Render] SUCCESS -> {url}")
                return url
            error_text = "Manim exited 0 but no final .mp4 found."
            print(f"[Render] {error_text}")
        else:
            raw_error = (result.stderr or "") + "\n" + (result.stdout or "")
            error_lines = []
            for line in raw_error.splitlines():
                if "%|" in line or "it/s" in line or "Animation " in line or "\r" in line:
                    continue
                error_lines.append(line)
            error_text = "\n".join(error_lines).strip()

            # Find and extract the traceback part starting from generated_scene.py
            for idx, line in enumerate(error_lines):
                if "generated_scene.py" in line:
                    error_text = "\n".join(error_lines[idx:]).strip()
                    break

            print(f"[Render] FAILED on attempt {attempt}")
            enc = sys.stdout.encoding or "utf-8"
            safe_error = error_text[:1200].encode(enc, errors="replace").decode(enc)
            print(f"[Render] ERROR:\n{safe_error}")

        if attempt < max_retries:
            print(f"[Render] Sending to fixer agent (attempt {attempt})...")
            current_code = _fix_code(current_code, error_text)
            time.sleep(1)

    print("[Render] All retries exhausted. Returning empty.")
    return ""

def run_animation_pipeline(structured, animation_script="", user_id="anonymous"):
    uid = uuid.uuid4().hex
    print(f"\n[Pipeline] Starting - uid={uid}")
    code = _generate_code(structured, animation_script=animation_script, user_id=user_id)
    return check_and_fix_code(code, uid)
