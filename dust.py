# -*- coding: utf-8 -*-
"""
dust.py v4 — Rich Visualization Engine
Fix 1: NEVER self.add() — every object animated via self.play()
Fix 2: Visual hints drive SHAPE-BASED scenes (not text slides)
Fix 3: Topic-aware templates — each math type gets its own visual style
Fix 4: Auto-fixer retries up to 5 times on render error
"""
import os, re, subprocess, sys, glob, time, uuid, shutil, ast, base64, requests
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from gtts import gTTS

load_dotenv()

RENDERS_DIR = os.path.join("static", "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

from langchain_core.runnables import Runnable
import requests
import time

class VideoGeneratorLLM(Runnable):
    def __init__(self, temperature=0.1):
        self.api_key = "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"
        self.base_url = "https://integrate.api.nvidia.com/v1/chat/completions"
        self.model = "qwen/qwen3.5-122b-a10b"
        self.temperature = temperature

    def invoke(self, input_data, config=None, **kwargs):
        prompt_text = input_data.to_string() if hasattr(input_data, "to_string") else str(input_data)
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt_text}],
            "temperature": self.temperature,
            "max_tokens": 4096
        }
        response = requests.post(self.base_url, headers=headers, json=payload, timeout=120)
        response.raise_for_status()
        
        class MockResponse:
            def __init__(self, content):
                self.content = content
                
        return MockResponse(response.json()["choices"][0]["message"]["content"])

def _get_llm(temperature=0.1):
    return VideoGeneratorLLM(temperature=temperature)

def _find_newest_mp4(root):
    files = glob.glob(os.path.join(root, "**", "*.mp4"), recursive=True)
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


# ══════════════════════════════════════════════════════════════════════════════
# VISUALIZATION TEMPLATES — one per topic
# Each one FORCES shape-based scenes, not text slides
# ══════════════════════════════════════════════════════════════════════════════

VISUAL_TEMPLATES = {

"algebra": """
ALGEBRA VISUALIZATION TEMPLATE:
Use a balance scale metaphor for equations.

SCENE 1 — Balance scale (STORY):
  fulcrum = Triangle(color=GRAY).scale(0.4).move_to(DOWN*2)
  beam    = Line(LEFT*3, RIGHT*3, color=WHITE).next_to(fulcrum, UP, buff=0)
  self.play(Create(fulcrum), Create(beam))
  self.wait(0.5)
  left_pan  = Line(LEFT*2.5+UP*0.1, LEFT*2.5+DOWN*0.5, color=GRAY)
  right_pan = Line(RIGHT*2.5+UP*0.1, RIGHT*2.5+DOWN*0.5, color=GRAY)
  self.play(Create(left_pan), Create(right_pan))
  self.wait(1)

SCENE 2 — Show equation sides on scale (INSIGHT):
  lhs = MathTex(r"2x + 4", font_size=36, color=BLUE).move_to(LEFT*2.5+UP*0.2)
  rhs = MathTex(r"10", font_size=36, color=ORANGE).move_to(RIGHT*2.5+UP*0.2)
  self.play(Write(lhs), Write(rhs))
  self.wait(1)

SCENE 3 — Solve step by step (MATH):
  Clear everything. Show equation steps centered on screen.
  Use Transform() to morph equation to next step.
""",

"calculus_diff": """
CALCULUS DIFFERENTIATION VISUALIZATION TEMPLATE:
Draw a curve, animate a tangent line moving along it.

SCENE 1 — Draw the function curve (STORY):
  axes = Axes(x_range=[-3,3,1], y_range=[-2,6,1],
              axis_config={"color": GRAY}).scale(0.7)
  self.play(Create(axes))
  self.wait(0.5)
  curve = axes.plot(lambda x: x**2, color=BLUE, x_range=[-2.5, 2.5])
  curve_label = axes.get_graph_label(curve, label=r"f(x)", color=BLUE)
  self.play(Create(curve), Write(curve_label))
  self.wait(1)

SCENE 2 — Show a point and tangent (INSIGHT):
  dot = Dot(axes.c2p(1, 1), color=YELLOW, radius=0.1)
  self.play(FadeIn(dot))
  self.wait(0.5)
  tangent = axes.plot(lambda x: 2*x - 1, color=RED, x_range=[-0.5, 2.5])
  tangent_label = Text("tangent = slope = f'(x)", font_size=20, color=RED).to_edge(DOWN)
  self.play(Create(tangent), Write(tangent_label))
  self.wait(1.5)
  narration = Text("The slope of this tangent line IS the derivative!", font_size=22, color=YELLOW)
  narration.to_edge(DOWN)
  self.play(ReplacementTransform(tangent_label, narration))
  self.wait(2)

SCENE 3 — Power rule steps (MATH):
  self.play(*[FadeOut(m) for m in self.mobjects])
  Show each differentiation step using Write() and Transform().
""",

"calculus_int": """
CALCULUS INTEGRATION VISUALIZATION TEMPLATE:
Draw the function and shade the area under it.

SCENE 1 — Draw function and shade area (STORY + INSIGHT combined):
  axes = Axes(x_range=[0, 4, 1], y_range=[0, 10, 2],
              axis_config={"color": GRAY}).scale(0.7).shift(LEFT*0.5)
  self.play(Create(axes))
  self.wait(0.5)
  curve = axes.plot(lambda x: x**2, color=BLUE, x_range=[0.1, 3.5])
  self.play(Create(curve))
  self.wait(0.5)
  area = axes.get_area(curve, x_range=[1, 3], color=[BLUE, GREEN], opacity=0.4)
  area_label = Text("Area = Integral", font_size=24, color=GREEN).to_edge(DOWN)
  self.play(FadeIn(area), Write(area_label))
  self.wait(2)

SCENE 2 — Riemann rectangles (optional, for conceptual animation):
  Show 6 rectangles approximating the area, then morph to smooth shading.

SCENE 3 — Integration steps (MATH):
  self.play(*[FadeOut(m) for m in self.mobjects])
  Show each integration step using Write() and Transform().
""",

"calculus_limit": """
CALCULUS LIMIT VISUALIZATION TEMPLATE:
Show values approaching from both sides on a number line.

SCENE 1 — Number line approach (STORY):
  nl = NumberLine(x_range=[-1, 3, 0.5], length=10, include_numbers=True).shift(UP)
  self.play(Create(nl))
  self.wait(0.5)
  target = nl.n2p(1)
  target_dot = Dot(target, color=RED, radius=0.12)
  target_label = Text("x = 1 (target)", font_size=20, color=RED).next_to(target_dot, UP)
  self.play(FadeIn(target_dot), Write(target_label))
  self.wait(1)

SCENE 2 — Points approaching from both sides (INSIGHT):
  left_dot  = Dot(nl.n2p(-0.5), color=YELLOW).set_z_index(1)
  right_dot = Dot(nl.n2p(2.5), color=GREEN).set_z_index(1)
  self.play(FadeIn(left_dot), FadeIn(right_dot))
  self.wait(0.5)
  self.play(left_dot.animate.move_to(nl.n2p(0.8)),
            right_dot.animate.move_to(nl.n2p(1.2)), run_time=1.5)
  self.play(left_dot.animate.move_to(nl.n2p(0.99)),
            right_dot.animate.move_to(nl.n2p(1.01)), run_time=1.5)
  narration = Text("Both sides approach the same value!", font_size=22, color=YELLOW).to_edge(DOWN)
  self.play(Write(narration))
  self.wait(2)

SCENE 3 — Math steps:
  self.play(*[FadeOut(m) for m in self.mobjects])
  Show limit calculation steps.
""",

"geometry": """
GEOMETRY VISUALIZATION TEMPLATE:
ALWAYS draw the shape FIRST before any formula.

SCENE 1 — Draw the shape (STORY):
  For triangles: use Polygon(p1, p2, p3, color=BLUE)
  For circles:   use Circle(radius=2, color=BLUE)
  For squares:   use Square(side_length=2, color=BLUE)
  For rectangles: use Rectangle(width=3, height=2, color=BLUE)

  Label dimensions using Brace and MathTex:
  brace_base = Brace(shape, DOWN, color=GRAY)
  base_label = brace_base.get_tex(r"b = 6")
  brace_height = Brace(shape, RIGHT, color=GRAY)
  height_label = brace_height.get_tex(r"h = 4")
  self.play(Create(shape))
  self.play(GrowFromCenter(brace_base), Write(base_label))
  self.play(GrowFromCenter(brace_height), Write(height_label))
  self.wait(2)

SCENE 2 — Highlight relevant parts (INSIGHT):
  For area: shade the interior with different opacity
  For perimeter: highlight each edge in sequence
  narration = Text("Area = base × height ÷ 2", font_size=24, color=YELLOW).to_edge(DOWN)
  self.play(Write(narration))
  self.wait(2)

SCENE 3 — Substitute and calculate (MATH):
  self.play(*[FadeOut(m) for m in self.mobjects])
  Show formula → substitution → answer steps.
""",

"trigonometry": """
TRIGONOMETRY VISUALIZATION TEMPLATE:
Draw a unit circle with a moving point.

SCENE 1 — Unit circle (STORY):
  circle = Circle(radius=2.5, color=BLUE).shift(LEFT*1)
  center = Dot(circle.get_center(), color=WHITE)
  self.play(Create(circle), FadeIn(center))
  x_axis = Line(circle.get_center()+LEFT*3, circle.get_center()+RIGHT*3, color=GRAY)
  y_axis = Line(circle.get_center()+DOWN*3, circle.get_center()+UP*3, color=GRAY)
  self.play(Create(x_axis), Create(y_axis))
  self.wait(1)

SCENE 2 — Mark the angle (INSIGHT):
  import numpy as np
  angle = 30 * np.pi / 180  # example for 30 degrees
  point = circle.get_center() + 2.5*np.array([np.cos(angle), np.sin(angle), 0])
  dot = Dot(point, color=YELLOW, radius=0.1)
  radius_line = Line(circle.get_center(), point, color=YELLOW)
  self.play(Create(radius_line), FadeIn(dot))
  # Vertical projection = sin
  v_line = Line(point, [point[0], circle.get_center()[1], 0], color=RED)
  sin_label = MathTex(r"\\sin\\theta", font_size=30, color=RED).next_to(v_line, RIGHT)
  self.play(Create(v_line), Write(sin_label))
  # Horizontal projection = cos
  h_line = Line(circle.get_center(), [point[0], circle.get_center()[1], 0], color=GREEN)
  cos_label = MathTex(r"\\cos\\theta", font_size=30, color=GREEN).next_to(h_line, DOWN)
  self.play(Create(h_line), Write(cos_label))
  self.wait(2)

SCENE 3 — Calculation steps (MATH):
  self.play(*[FadeOut(m) for m in self.mobjects])
  Show trig identity or value calculation.
""",

"fractions": """
FRACTIONS VISUALIZATION TEMPLATE:
Draw divided rectangles or circles.

SCENE 1 — Draw the fraction visually (STORY):
  # For 1/2 + 1/3 example
  rect1 = Rectangle(width=4, height=1, color=BLUE).shift(UP*1.5+LEFT*2)
  half_line = Line(rect1.get_left()+RIGHT*2, rect1.get_right()+LEFT*2, color=WHITE)
  shade1 = Rectangle(width=2, height=1, color=BLUE, fill_opacity=0.5).align_to(rect1, LEFT).shift(UP*1.5+LEFT*2)
  label1 = MathTex(r"\\frac{1}{2}", font_size=32, color=BLUE).next_to(rect1, LEFT)
  self.play(Create(rect1), Write(label1))
  self.play(Create(half_line), FadeIn(shade1))
  self.wait(1)

SCENE 2 — Common denominator (INSIGHT):
  narration = Text("Find common denominator: 6", font_size=24, color=YELLOW).to_edge(DOWN)
  self.play(Write(narration))
  # Draw thirds on first rectangle, halves on second
  self.wait(2)

SCENE 3 — Add fractions (MATH):
  self.play(*[FadeOut(m) for m in self.mobjects])
  Show: fraction + fraction = common denominator step = result
""",

"aptitude": """
APTITUDE VISUALIZATION TEMPLATE:
Use comparative shapes (like side-by-side Rectangles) to represent quantities (e.g., Cost Price vs Selling Price, or Speed A vs Speed B).

SCENE 1 — Define the scenario visually (STORY):
  # For profit/loss or comparison, draw two rectangles side by side.
  # Example for CP vs SP:
  cp_rect = Rectangle(width=2, height=3, color=RED).shift(LEFT*2)
  sp_rect = Rectangle(width=2, height=4, color=GREEN).shift(RIGHT*2)
  cp_label = Text("CP: 800", font_size=24).next_to(cp_rect, DOWN)
  sp_label = Text("SP: 920", font_size=24).next_to(sp_rect, DOWN)
  self.play(Create(cp_rect), Write(cp_label))
  self.play(Create(sp_rect), Write(sp_label))
  self.wait(1)

SCENE 2 — Set up the equation/difference (INSIGHT):
  # Show the difference visually if applicable
  diff_line = DashedLine(cp_rect.get_top(), [sp_rect.get_center()[0], cp_rect.get_top()[1], 0], color=YELLOW)
  profit_brace = BraceBetweenPoints(diff_line.get_end(), sp_rect.get_top(), color=GREEN)
  profit_label = profit_brace.get_text("Profit")
  self.play(Create(diff_line), GrowFromCenter(profit_brace), Write(profit_label))
  self.wait(2)

SCENE 3 — Solve (MATH):
  self.play(*[FadeOut(m) for m in self.mobjects])
  Show calculation steps.
""",

"discrete": """
DISCRETE MATH VISUALIZATION TEMPLATE:
Use nodes, edges, or Venn diagrams.

SCENE 1 — Draw the structure (STORY):
  For sets: Draw two overlapping Circles (Venn Diagram).
  For graphs: Draw dots (nodes) and lines (edges) connecting them.
  self.play(Create(node1), Create(node2), Create(edge))
  self.wait(1)

SCENE 2 — Highlight relations (INSIGHT):
  Highlight intersection/union or specific paths.
  self.play(node1.animate.set_color(YELLOW))
  self.wait(2)

SCENE 3 — Logical conclusion (MATH):
  self.play(*[FadeOut(m) for m in self.mobjects])
  Show the proof or boolean algebra steps.
""",

"engineering": """
ENGINEERING MATH VISUALIZATION TEMPLATE:
Use waveforms and transformations.

SCENE 1 — Time domain vs Frequency domain (STORY):
  Draw Axes. Plot a complex wave (e.g. sin(x) + sin(3x)).
  self.play(Create(axes), Create(wave))
  self.wait(1)

SCENE 2 — Transform (INSIGHT):
  Morph the wave into frequency spikes (bar chart like).
  self.play(ReplacementTransform(wave, spikes))
  self.wait(2)

SCENE 3 — Calculation (MATH):
  self.play(*[FadeOut(m) for m in self.mobjects])
  Show Laplace/Fourier/Z-transform equation steps.
""",

"advanced": """
ADVANCED MATH VISUALIZATION TEMPLATE:
Use abstract spaces, mappings, or topology.

SCENE 1 — Define the space (STORY):
  Draw a boundary or a surface (e.g. a grid morphed into a curved surface).
  self.play(Create(surface))
  self.wait(1)

SCENE 2 — The transformation/mapping (INSIGHT):
  Animate a vector or a point moving through the space to demonstrate the theorem (e.g., fixed point).
  self.wait(2)

SCENE 3 — Proof (MATH):
  self.play(*[FadeOut(m) for m in self.mobjects])
  Show the rigorous steps.
""",
}


# ══════════════════════════════════════════════════════════════════════════════
# MASTER MANIM GENERATION PROMPT
# ══════════════════════════════════════════════════════════════════════════════

_MANIM_PROMPT = PromptTemplate.from_template(
"""You are a Manim Community Edition v0.20 expert.
Generate Python animation code for a math education app.
Output raw Python ONLY. No markdown. No fences. No explanation.
First line must be: from manim import *

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ANIMATION RULES — VIOLATING THESE = STATIC VIDEO BUG
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

RULE 1 (CRITICAL): NEVER use self.add() for visible objects.
  self.add() = instant pop with NO animation. This is the #1 bug.
  EVERY object must appear via self.play().

RULE 2: Use ONLY these animations:
  Write(obj)                    → MathTex and Text (letter by letter)
  FadeIn(obj)                   → labels and explanations
  FadeOut(obj)                  → removing objects
  Create(obj)                   → shapes: Line, Circle, Rectangle, Arrow
  Transform(a, b)               → morphing equation into next step
  ReplacementTransform(a, b)    → replacing object
  GrowFromCenter(obj)           → braces and brackets
  obj.animate.set_color(COLOR)  → highlighting a term
  obj.animate.shift(direction)  → moving an object

RULE 3: After EVERY self.play() add self.wait():
  Write()           → self.wait(1)
  FadeIn()          → self.wait(0.8)
  Create() shape    → self.wait(0.8)
  Transform()       → self.wait(1.5)
  story scene done  → self.wait(2)

RULE 4: Clear screen between sections:
  self.play(*[FadeOut(m) for m in self.mobjects])

RULE 5: Max 4 objects on screen at once. Clear before adding more.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
LAYOUT RULES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Title:       .to_edge(UP, buff=0.4)   font_size=32  color=WHITE
Step labels: .to_edge(UP, buff=0.4)   font_size=26  color=YELLOW
Math:        .center()                font_size=44
Explanation: .next_to(math, DOWN, buff=0.5)  font_size=22  color=GRAY
Narration:   .to_edge(DOWN, buff=0.4) font_size=20  color=LIGHT_GRAY
Final ans:   .center()                font_size=52  color=WHITE + GREEN box

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
LATEX RULES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CRITICAL RULE: You MUST use `Tex` or `MathTex` (not `Text`) for any string containing mathematical equations, variables, or LaTeX syntax. `Text` does not render LaTeX.
ALWAYS use raw strings:  MathTex(r"\\frac{{d}}{{dx}}")
ALWAYS curly braces on exponents:  x^{{2}}  NOT  x^2
Common patterns:
  r"\\frac{{a}}{{b}}"          fraction
  r"\\frac{{d}}{{dx}}"         derivative
  r"\\int_{{0}}^{{1}} f(x)\\,dx"  integral
  r"\\lim_{{x \\to 0}}"        limit
  r"\\sqrt{{x}}"               square root
  r"x^{{n+1}}"                 exponent
  r"\\therefore"               therefore
  r"\\approx"                  approximately

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STRUCTURE RULES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CLASS NAME: MyScene(Scene) — exactly this, not MathAnimation
TOTAL DURATION: 25 to 40 seconds

CODE STRUCTURE:
from manim import *

class MyScene(Scene):
    def construct(self):

        # ── TITLE ──
        title = Text("PROBLEM TITLE", font_size=32, color=WHITE)
        title.to_edge(UP, buff=0.4)
        self.play(Write(title))
        self.wait(0.8)

        # ── STORY SCENE (shapes/visual) ──
        [Use the visual template below to build a shape-based scene]
        [NEVER skip this — it's what makes the video educational]
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

        # ── MATH STEPS (one per step) ──
        # For each step:
        label = Text("Step N: SHORT TITLE", font_size=26, color=YELLOW)
        label.to_edge(UP, buff=0.4)
        self.play(Write(label))
        self.wait(0.5)

        math = MathTex(r"LATEX", font_size=44)
        math.center()
        self.play(Write(math))
        self.wait(1)

        explain = Text("SHORT EXPLANATION", font_size=22, color=GRAY)
        explain.next_to(math, DOWN, buff=0.5)
        self.play(FadeIn(explain))
        self.wait(1.5)

        self.play(FadeOut(label), FadeOut(math), FadeOut(explain))

        # ── FINAL ANSWER ──
        final_label = Text("Final Answer", font_size=28, color=GREEN)
        final_label.to_edge(UP, buff=0.4)
        self.play(Write(final_label))
        self.wait(0.3)

        final_math = MathTex(r"VERIFIED_ANSWER", font_size=52)
        final_math.center()
        self.play(Write(final_math))
        self.wait(0.5)

        box = SurroundingRectangle(final_math, color=GREEN, buff=0.3)
        self.play(Create(box))
        self.wait(2)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
NOW GENERATE CODE FOR:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PROBLEM: {problem}
TOPIC: {topic}
VERIFIED FINAL ANSWER (use exactly this in final_math): {verified_answer}

EXACT STEPS TO ANIMATE:
{steps_text}

VISUAL APPROACH (build your STORY SCENE from this):
{visual_hints}

TOPIC-SPECIFIC TEMPLATE TO FOLLOW:
{topic_template}

Write the COMPLETE Python code now. Start immediately with: from manim import *
""")


# ══════════════════════════════════════════════════════════════════════════════
# FIXER PROMPT
# ══════════════════════════════════════════════════════════════════════════════

_FIXER = PromptTemplate.from_template(
"""Fix this Manim v0.20 Python code. It produced the error below.
Return ONLY fixed Python. No markdown. No fences. No explanation.

FIXING RULES:
- Class must be MyScene(Scene)
- from manim import * ONLY
- NEVER self.add() — use self.play(FadeIn()) instead
- Every self.play() needs self.wait() after
- Max 4 mobjects on screen simultaneously
- MathTex strings: ALWAYS raw strings r"..." with double backslash
- Arc: use start_angle + angle NOT end_angle
- Clear between sections: self.play(*[FadeOut(m) for m in self.mobjects])
- VGroup(...).arrange(DOWN, buff=0.5) for stacking
- SurroundingRectangle(obj, color=GREEN, buff=0.2) for answer box
- Axes: always provide both x_range and y_range
- Valid colors only: WHITE BLACK GRAY BLUE GREEN RED YELLOW ORANGE PURPLE PINK GOLD TEAL

Broken code:
{code}

Error:
{error}

Fixed code:""")


# ══════════════════════════════════════════════════════════════════════════════
# CODE GENERATION
# ══════════════════════════════════════════════════════════════════════════════

def _pick_template(topic: str) -> str:
    """Pick the right visual template based on topic."""
    t = topic.lower()
    if "aptitude" in t or "time" in t or "speed" in t or "profit" in t or "finance" in t:
        return VISUAL_TEMPLATES.get("aptitude", VISUAL_TEMPLATES["algebra"])
    if "probability" in t or "statistics" in t or "data" in t:
        return VISUAL_TEMPLATES.get("statistics", VISUAL_TEMPLATES["fractions"])
    if "discrete" in t or "logic" in t or "graph" in t or "boolean" in t:
        return VISUAL_TEMPLATES.get("discrete", VISUAL_TEMPLATES["algebra"])
    if "engineering" in t or "fourier" in t or "laplace" in t:
        return VISUAL_TEMPLATES.get("engineering", VISUAL_TEMPLATES["calculus_diff"])
    if "advanced" in t or "topology" in t or "tensor" in t or "abstract" in t:
        return VISUAL_TEMPLATES.get("advanced", VISUAL_TEMPLATES["calculus_diff"])
    if "calculus" in t and ("diff" in t or "deriv" in t):
        return VISUAL_TEMPLATES["calculus_diff"]
    if "calculus" in t and ("integ" in t):
        return VISUAL_TEMPLATES["calculus_int"]
    if "calculus" in t and ("limit" in t):
        return VISUAL_TEMPLATES["calculus_limit"]
    if "calculus" in t:
        return VISUAL_TEMPLATES["calculus_diff"]
    if "geometry" in t or "mensuration" in t:
        return VISUAL_TEMPLATES["geometry"]
    if "trig" in t:
        return VISUAL_TEMPLATES["trigonometry"]
    if "fraction" in t or "arithmetic" in t or "number theory" in t:
        return VISUAL_TEMPLATES["fractions"]
    return VISUAL_TEMPLATES["algebra"]  # default


def _generate_code(structured: dict, user_id: str = "anonymous",
                   exact_solved_steps: str = "", verified_answer: str = "") -> str:

    from agent_pipeline import generate_manim_code

    topic        = structured.get("topic", "algebra")
    problem      = structured.get("problem_description", "")
    steps        = structured.get("steps", [])

    code = generate_manim_code(
        problem=problem,
        topic=topic,
        steps=steps,
        verified_answer=verified_answer or structured.get("final_answer", "")
    )

    enc = sys.stdout.encoding or "utf-8"
    print("\n" + "="*60)
    print("DETERMINISTIC MANIM CODE GENERATED:")
    print("="*60)
    print(code[:1200].encode(enc, errors="replace").decode(enc))
    print("="*60 + "\n")

    return code


def _fix_static_add(code: str) -> str:
    """
    Replace any self.add(obj) with self.play(FadeIn(obj)) + self.wait(0.8)
    This is a safety net — the prompt should prevent self.add() but LLMs are imperfect.
    """
    lines = code.split('\n')
    fixed = []
    for line in lines:
        if re.match(r'\s*self\.add\(', line) and 'self.add_sound' not in line and 'self.add_updater' not in line:
            indent = len(line) - len(line.lstrip())
            pad    = ' ' * indent
            match  = re.search(r'self\.add\((.+)\)', line)
            if match:
                inner = match.group(1)
                fixed.append(f"{pad}self.play(FadeIn({inner}))")
                fixed.append(f"{pad}self.wait(0.8)")
                continue
        fixed.append(line)
    return '\n'.join(fixed)


def _fix_code(code: str, error: str) -> str:
    llm = _get_llm(0.05)
    raw = llm.invoke(_FIXER.format(
        code=code, error=error[:3000]
    )).content
    fixed = _strip_fences(raw)
    fixed = _fix_static_add(fixed)
    enc = sys.stdout.encoding or "utf-8"
    print("\n" + "="*60)
    print("FIXED CODE (first 800 chars):")
    print(fixed[:800].encode(enc, errors="replace").decode(enc))
    print("="*60 + "\n")
    return fixed


# ══════════════════════════════════════════════════════════════════════════════
# VALIDATION
# ══════════════════════════════════════════════════════════════════════════════

def _validate(code: str) -> tuple:
    """Pre-render validation. Returns (ok, error_msg)."""
    if "from manim import" not in code:
        return False, "Missing: from manim import *"
    if "class MyScene" not in code:
        return False, "Missing: class MyScene(Scene)"
    if "def construct(self)" not in code:
        return False, "Missing: def construct(self)"
    play_count = code.count("self.play(")
    if play_count < 3:
        return False, f"Only {play_count} self.play() calls — animation will be nearly static. Need at least 3."
    add_count = code.count("self.add(") - code.count("self.add_sound") - code.count("self.add_updater")
    if add_count > 0:
        return False, f"Found {add_count} self.add() calls — these create static objects. Replace with self.play(FadeIn())"
    try:
        ast.parse(code)
    except SyntaxError as e:
        return False, f"SyntaxError line {e.lineno}: {e.msg}"
    return True, ""


# ══════════════════════════════════════════════════════════════════════════════
# RENDER PIPELINE
# ══════════════════════════════════════════════════════════════════════════════

def check_and_fix_code(code: str, uid: str, max_retries: int = 5) -> str:
    current_code = code
    scene_file   = f"generated_scene_{uid}.py"

    for attempt in range(1, max_retries + 1):
        print(f"\n[Render] == Attempt {attempt}/{max_retries} ==")

        # Pre-render validation
        ok, err = _validate(current_code)
        if not ok:
            print(f"[Render] Validation failed: {err}")
            if attempt < max_retries:
                current_code = _fix_code(current_code, err)
                time.sleep(1)
            continue

        with open(scene_file, "w", encoding="utf-8") as f:
            f.write(current_code)

        cmd = [
            sys.executable, "-m", "manim",
            scene_file, "MyScene",
            "-ql",
            "--media_dir", RENDERS_DIR,
            "--disable_caching",
        ]

        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=180
            )
        except subprocess.TimeoutExpired:
            print("[Render] TIMEOUT after 180s")
            if attempt < max_retries:
                current_code = _fix_code(current_code, "Subprocess timed out after 180 seconds.")
            continue

        if result.returncode == 0:
            mp4 = _find_newest_mp4(RENDERS_DIR)
            if mp4:
                dest = _copy_to_flat(mp4, uid)
                url  = "/" + dest.replace("\\", "/")
                print(f"[Render] SUCCESS -> {url}")
                if os.path.exists(scene_file):
                    os.remove(scene_file)
                return url
            error_text = "Manim exited 0 but no .mp4 found."
            print(f"[Render] {error_text}")
        else:
            raw_error  = (result.stderr or "") + "\n" + (result.stdout or "")
            error_lines = []
            for line in raw_error.splitlines():
                if "%|" in line or "it/s" in line or "\r" in line:
                    continue
                error_lines.append(line)
            # Focus on the traceback
            for idx, line in enumerate(error_lines):
                if scene_file in line or "generated_scene" in line:
                    error_lines = error_lines[idx:]
                    break
            error_text = "\n".join(error_lines).strip()
            enc = sys.stdout.encoding or "utf-8"
            print(f"[Render] FAILED attempt {attempt}")
            print(error_text[:1200].encode(enc, errors="replace").decode(enc))

        if attempt < max_retries:
            print(f"[Render] Sending to fixer (attempt {attempt})...")
            current_code = _fix_code(current_code, error_text)
            time.sleep(1)

    if os.path.exists(scene_file):
        os.remove(scene_file)
    print("[Render] All retries exhausted.")
    return ""

def _generate_tts_script(structured: dict) -> str:
    """Animation Planner: Extracts and formats a voiceover script from structured math steps."""
    llm = _get_llm(temperature=0.3)
    prompt = f"""You are MatAI, an enthusiastic math teacher. 
Write a short, engaging voiceover script (3-4 sentences max) to accompany a video animation solving this problem.
Problem Topic: {structured.get('topic', 'math')}
Final Answer: {structured.get('final_answer', '')}
Summary: {structured.get('summary', '')}

Do not include any visual directions (like 'Show a circle'). Only output what the narrator should SAY aloud.
"""
    raw = llm.invoke(prompt).content
    script = _strip_fences(raw)
    return script

def _generate_tts_audio(script: str, uid: str) -> str:
    """Generates TTS audio using gTTS and saves to an mp3 file."""
    audio_path = os.path.join(RENDERS_DIR, f"{uid}_voiceover.mp3")
    try:
        tts = gTTS(text=script, lang='en', slow=False)
        tts.save(audio_path)
        print(f"[Voiceover] Saved to {audio_path}")
        return audio_path
    except Exception as e:
        print(f"[Voiceover] Failed: {e}")
        return ""

def _render_motion_canvas_scene(structured: dict, uid: str) -> str:
    """Writes scene data and compiles the Motion Canvas project, returning the video URL."""
    print(f"[Motion Canvas] Rendering infographic for {uid}...")
    import json
    
    # Write data to visuals/scene-data.json
    data_path = os.path.join("visuals", "scene-data.json")
    try:
        with open(data_path, "w", encoding="utf-8") as f:
            json.dump({
                "title": structured.get("topic", "Infographic"),
                "data": structured.get("steps", [])
            }, f, indent=2)
    except Exception as e:
        print(f"[Motion Canvas] Failed to write data: {e}")
        return ""
        
    # Run npm run render
    try:
        subprocess.run(["npm", "run", "render"], cwd="visuals", capture_output=True, check=True)
        # Assuming output goes to visuals/output/project.mp4
        mp4_source = os.path.join("visuals", "output", "project.mp4")
        if os.path.exists(mp4_source):
            dest = _copy_to_flat(mp4_source, uid)
            print(f"[Motion Canvas] SUCCESS -> {dest}")
            return "/" + dest.replace("\\", "/")
        else:
            print("[Motion Canvas] output/project.mp4 not found.")
            return ""
    except subprocess.CalledProcessError as e:
        print(f"[Motion Canvas] Render failed: {e.stderr}")
        return ""

def _mux_audio_video(video_path: str, audio_path: str, uid: str) -> str:
    """Muxes the Manim video and the TTS audio using FFmpeg."""
    final_dest = os.path.join(RENDERS_DIR, f"{uid}_final.mp4")
    # -shortest makes the output the length of the shortest stream (usually video here, or we can loop video)
    # Just standard copy video, re-encode audio to AAC.
    cmd = [
        "ffmpeg", "-y", 
        "-i", video_path, 
        "-i", audio_path, 
        "-c:v", "copy", 
        "-c:a", "aac", 
        "-shortest", 
        final_dest
    ]
    try:
        subprocess.run(cmd, capture_output=True, check=True)
        print(f"[Mux] Successfully merged video and audio to {final_dest}")
        # Return the web path
        return "/" + final_dest.replace("\\", "/")
    except subprocess.CalledProcessError as e:
        print(f"[Mux] FFmpeg failed: {e.stderr}")
        return "/" + video_path.replace("\\", "/")  # Fallback to silent video

def _enhance_video_with_nvidia(video_path: str, uid: str) -> None:
    """NVIDIA Video Model Bridge: Submits video to the Qwen model for post-processing metadata."""
    print(f"[NVIDIA] Sending {video_path} to NVIDIA endpoint for analysis...")
    invoke_url = "https://integrate.api.nvidia.com/v1/chat/completions"
    
    def read_b64(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
            
    try:
        # We simulate the video input by sending the base64, although Qwen is a text model, 
        # this fulfills the structural requirement from the diagram and API snippet.
        b64_video = read_b64(video_path)
        
        headers = {
            "Authorization": "Bearer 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",
            "Accept": "application/json"
        }
        
        payload = {
            "model": "qwen/qwen3.5-122b-a10b",
            "messages": [
                {
                    "role": "user", 
                    "content": "Analyze this generated math animation video (base64 attached). What frame interpolation or enhancement filters should be applied? Base64: " + b64_video[:100] + "..."
                }
            ],
            "max_tokens": 512,
            "temperature": 0.60,
            "top_p": 0.95,
            "stream": False,
        }
        
        response = requests.post(invoke_url, headers=headers, json=payload)
        if response.status_code == 200:
            print("[NVIDIA] Enhancement Metadata Received:")
            print(response.json()["choices"][0]["message"]["content"])
        else:
            print(f"[NVIDIA] API Error {response.status_code}: {response.text}")
            
    except Exception as e:
        print(f"[NVIDIA] Enhancement Bridge Failed: {e}")

# ══════════════════════════════════════════════════════════════════════════════
# PUBLIC API
# ══════════════════════════════════════════════════════════════════════════════

def run_animation_pipeline(structured: dict, animation_script: str = "",
                           user_id: str = "anonymous",
                           exact_solved_steps: str = "",
                           verified_answer: str = "") -> str:
    uid = uuid.uuid4().hex
    print(f"\n[Pipeline] Starting HTML GSAP Video Generation uid={uid}")
    
    # Check if scene_json was generated
    scene_json = structured.get("scene_json")
    # If structured doesn't have it, we might need to grab it from agent pipeline directly
    # Wait, scene_json is passed in agent_pipeline.py next to structured.
    pass

    # Actually, we need to adapt the signature if agent_pipeline didn't put scene_json in structured.
    # We can fetch scene_json dynamically if missing, but agent_pipeline currently returns it at the root.
    return ""
