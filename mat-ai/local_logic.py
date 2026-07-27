# -*- coding: utf-8 -*-
"""
local_logic.py — Zero-API deterministic processing
Intent detection, formula lookup, storyboard templates, animation planning.
ALL of this used to be separate LLM calls — now it's regex + lookup tables.
"""
import re


# ══════════════════════════════════════════════════════════════════════════════
# 1. INTENT / TOPIC DETECTION — pure regex, zero API calls
# ══════════════════════════════════════════════════════════════════════════════

TOPIC_PATTERNS = [
    ("differentiate",  r"\b(differentiate|derivative|d/dx)\b"),
    ("integrate",      r"\b(integrate|integral|antiderivative|∫)\b"),
    ("limit",          r"\blimit\s+of\b|\blim\b"),
    ("factor",         r"\b(factor|factorize|factorise)\b"),
    ("solve_equation", r"\bsolve\b.*=|=.*\bsolve\b|^[\w\s\+\-\*/\^\(\)]+=\s*[\w\s\+\-\*/\^\(\)]+$"),
    ("geometry",       r"\b(triangle|circle|square|rectangle|sphere|cube|cylinder|cone|area|perimeter|volume|radius|circumference)\b"),
    ("trigonometry",   r"\b(sin|cos|tan|sec|csc|cot|trigonometric|angle|degree|radian)\b"),
    ("statistics",     r"\b(mean|median|mode|standard deviation|variance|probability|distribution|binomial|poisson)\b"),
    ("word_problem",   r"\b(tank|vessel|train|speed|distance|mixture|alloy|profit|loss|percentage|age of|years old|ratio)\b"),
    ("arithmetic",     r"^[\d\s\+\-\*/\(\)\.\%\^]+$"),
]

COMPLEXITY_KEYWORDS = {
    "complex": ["limit", "integral", "proof", "prove", "derive", "theorem", "series", "convergence"],
    "medium":  ["differentiate", "factor", "solve", "simplify", "expand"],
    "simple":  ["add", "subtract", "multiply", "divide", "calculate", "evaluate"],
}

RENDERER_KEYWORDS = {
    "threejs": ["3d", "sphere", "cube", "cylinder", "cone", "vector", "cross product",
                "dot product", "3-dimensional", "surface area of sphere"],
    "plotly":  ["plot", "graph", "sketch", "draw the function", "curve", "y =", "f(x)"],
    "d3":      ["probability", "venn", "tree diagram", "normal distribution",
                "binomial", "bell curve", "standard deviation"],
    "p5":      ["fractal", "sierpinski", "mandelbrot", "fibonacci spiral", "julia set"],
    "manim":   ["limit of", "integral of", "area under", "geometric proof",
                "visualize", "riemann", "fundamental theorem"],
}


def detect_intent(question: str) -> dict:
    """
    Pure local intent detection. Zero API calls.
    Returns: {topic, complexity, output_type, renderer, sympy_pattern}
    """
    q = question.lower().strip()

    # Topic
    topic = "other"
    sympy_pattern = "other"
    for name, pattern in TOPIC_PATTERNS:
        if re.search(pattern, q, re.IGNORECASE):
            topic = _map_to_topic(name)
            sympy_pattern = _map_to_sympy_pattern(name)
            break

    # Complexity
    complexity = "simple"
    for level, keywords in COMPLEXITY_KEYWORDS.items():
        if any(kw in q for kw in keywords):
            complexity = level
            break

    # Renderer
    renderer = "katex"
    for r, keywords in RENDERER_KEYWORDS.items():
        if any(kw in q for kw in keywords):
            renderer = r
            break

    output_type = "animation" if renderer in ("manim", "p5") else (
        "graph" if renderer in ("plotly", "threejs", "d3") else "steps"
    )

    return {
        "topic": topic,
        "complexity": complexity,
        "output_type": output_type,
        "renderer": renderer,
        "sympy_pattern": sympy_pattern,
    }


def _map_to_topic(pattern_name: str) -> str:
    mapping = {
        "differentiate": "calculus", "integrate": "calculus", "limit": "calculus",
        "factor": "algebra", "solve_equation": "algebra",
        "geometry": "geometry", "trigonometry": "trigonometry",
        "statistics": "statistics", "word_problem": "word_problem",
        "arithmetic": "arithmetic",
    }
    return mapping.get(pattern_name, "other")


def _map_to_sympy_pattern(pattern_name: str) -> str:
    mapping = {
        "differentiate": "differentiate", "integrate": "integrate",
        "limit": "limit", "factor": "factor", "solve_equation": "solve",
        "arithmetic": "arithmetic",
    }
    return mapping.get(pattern_name, "other")


# ══════════════════════════════════════════════════════════════════════════════
# 2. FORMULA LOOKUP TABLE — no LLM needed for common formulas
# ══════════════════════════════════════════════════════════════════════════════

FORMULA_LOOKUP = {
    "area_circle":        {"formula": r"A = \pi r^{2}",                    "vars": ["r"]},
    "circumference":      {"formula": r"C = 2\pi r",                       "vars": ["r"]},
    "area_triangle":      {"formula": r"A = \frac{1}{2} b h",              "vars": ["b","h"]},
    "area_rectangle":     {"formula": r"A = l \times w",                   "vars": ["l","w"]},
    "perimeter_rectangle":{"formula": r"P = 2(l + w)",                     "vars": ["l","w"]},
    "volume_sphere":      {"formula": r"V = \frac{4}{3}\pi r^{3}",         "vars": ["r"]},
    "volume_cylinder":    {"formula": r"V = \pi r^{2} h",                  "vars": ["r","h"]},
    "volume_cone":        {"formula": r"V = \frac{1}{3}\pi r^{2} h",       "vars": ["r","h"]},
    "volume_cube":        {"formula": r"V = s^{3}",                       "vars": ["s"]},
    "quadratic_formula":  {"formula": r"x = \frac{-b \pm \sqrt{b^2-4ac}}{2a}", "vars": ["a","b","c"]},
    "speed_distance_time":{"formula": r"\text{Speed} = \frac{\text{Distance}}{\text{Time}}", "vars": ["d","t"]},
    "simple_interest":    {"formula": r"SI = \frac{P \times R \times T}{100}", "vars": ["P","R","T"]},
    "compound_interest":  {"formula": r"A = P\left(1+\frac{R}{100}\right)^{T}", "vars": ["P","R","T"]},
    "pythagorean":        {"formula": r"c^{2} = a^{2} + b^{2}",            "vars": ["a","b"]},
    "mixture_replacement":{"formula": r"\text{Remaining} = Q\left(1-\frac{R}{Q}\right)^{n}", "vars": ["Q","R","n"]},
    "percentage":         {"formula": r"\text{Percentage} = \frac{\text{Part}}{\text{Whole}} \times 100", "vars": ["part","whole"]},
    "profit_percent":     {"formula": r"\text{Profit\%} = \frac{\text{Profit}}{\text{CP}} \times 100", "vars": ["profit","cp"]},
}


def lookup_formula(topic: str, question: str) -> dict | None:
    """
    Match question against formula lookup table using keywords.
    Returns formula dict or None if no match (LLM/SymPy will handle it).
    """
    q = question.lower()

    keyword_map = {
        "area_circle":         ["area", "circle"],
        "circumference":       ["circumference"],
        "area_triangle":       ["area", "triangle"],
        "area_rectangle":      ["area", "rectangle"],
        "perimeter_rectangle": ["perimeter", "rectangle"],
        "volume_sphere":       ["volume", "sphere"],
        "volume_cylinder":     ["volume", "cylinder"],
        "volume_cone":         ["volume", "cone"],
        "volume_cube":         ["volume", "cube"],
        "speed_distance_time": ["speed", "distance"],
        "simple_interest":     ["simple interest"],
        "compound_interest":   ["compound interest"],
        "pythagorean":         ["pythagorean", "hypotenuse"],
        "mixture_replacement": ["mixture", "replaced", "vessel", "tank"],
        "percentage":          ["percentage", "percent"],
        "profit_percent":      ["profit", "loss"],
    }

    for key, keywords in keyword_map.items():
        if all(kw in q for kw in keywords):
            return {"key": key, **FORMULA_LOOKUP[key]}

    return None


# ══════════════════════════════════════════════════════════════════════════════
# 3. STORYBOARD TEMPLATES — local generation, no LLM
# ══════════════════════════════════════════════════════════════════════════════

STORYBOARD_TEMPLATES = {
    "algebra": [
        {"scene": 1, "name": "Topic",       "duration": 3, "visual": "title_card"},
        {"scene": 2, "name": "Given",       "duration": 4, "visual": "balance_scale_setup"},
        {"scene": 3, "name": "Formula",     "duration": 3, "visual": "formula_display"},
        {"scene": 4, "name": "Calculation", "duration": 8, "visual": "step_by_step"},
        {"scene": 5, "name": "Verification","duration": 3, "visual": "checkmark"},
        {"scene": 6, "name": "Answer",      "duration": 4, "visual": "answer_box"},
    ],
    "calculus": [
        {"scene": 1, "name": "Topic",       "duration": 3, "visual": "title_card"},
        {"scene": 2, "name": "Given",       "duration": 4, "visual": "function_curve"},
        {"scene": 3, "name": "Formula",     "duration": 3, "visual": "rule_display"},
        {"scene": 4, "name": "Calculation", "duration": 10,"visual": "step_by_step_with_curve"},
        {"scene": 5, "name": "Verification","duration": 3, "visual": "checkmark"},
        {"scene": 6, "name": "Answer",      "duration": 4, "visual": "answer_box"},
    ],
    "geometry": [
        {"scene": 1, "name": "Topic",       "duration": 3, "visual": "title_card"},
        {"scene": 2, "name": "Given",       "duration": 4, "visual": "shape_drawing"},
        {"scene": 3, "name": "Formula",     "duration": 3, "visual": "formula_display"},
        {"scene": 4, "name": "Calculation", "duration": 7, "visual": "substitute_values"},
        {"scene": 5, "name": "Verification","duration": 3, "visual": "checkmark"},
        {"scene": 6, "name": "Answer",      "duration": 4, "visual": "answer_box"},
    ],
    "word_problem": [
        {"scene": 1, "name": "Topic",       "duration": 3, "visual": "title_card"},
        {"scene": 2, "name": "Given",       "duration": 5, "visual": "scenario_illustration"},
        {"scene": 3, "name": "Formula",     "duration": 3, "visual": "formula_display"},
        {"scene": 4, "name": "Calculation", "duration": 9, "visual": "step_by_step"},
        {"scene": 5, "name": "Verification","duration": 3, "visual": "checkmark"},
        {"scene": 6, "name": "Answer",      "duration": 4, "visual": "answer_box"},
    ],
    "default": [
        {"scene": 1, "name": "Topic",       "duration": 3, "visual": "title_card"},
        {"scene": 2, "name": "Given",       "duration": 4, "visual": "problem_display"},
        {"scene": 3, "name": "Formula",     "duration": 3, "visual": "formula_display"},
        {"scene": 4, "name": "Calculation", "duration": 8, "visual": "step_by_step"},
        {"scene": 5, "name": "Verification","duration": 3, "visual": "checkmark"},
        {"scene": 6, "name": "Answer",      "duration": 4, "visual": "answer_box"},
    ],
}


def build_storyboard(topic: str, steps: list | dict, formula: str, final_answer: str, visual_plan: list = None) -> list:
    """
    Build storyboard from template + actual solved data. Zero API calls.
    Maps the lesson data into the scene structure.
    """
    if visual_plan:
        return visual_plan

    if isinstance(steps, dict):
        # Gracefully handle if LLM generated steps as an object instead of an array
        steps = list(steps.values())
        
    template = STORYBOARD_TEMPLATES.get(topic, STORYBOARD_TEMPLATES["default"])
    storyboard = []

    for scene_template in template:
        scene = dict(scene_template)  # copy

        if scene["name"] == "Topic":
            scene["content"] = {"title": topic.replace("_", " ").title()}
        elif scene["name"] == "Given":
            scene["content"] = {"steps": steps[:1] if steps else []}
        elif scene["name"] == "Formula":
            scene["content"] = {"formula": formula}
        elif scene["name"] == "Calculation":
            scene["content"] = {"steps": steps}
        elif scene["name"] == "Verification":
            scene["content"] = {"message": "Answer verified"}
        elif scene["name"] == "Answer":
            scene["content"] = {"final_answer": final_answer}

        storyboard.append(scene)

    return storyboard


# ══════════════════════════════════════════════════════════════════════════════
# 4. ANIMATION PLANNER — local, maps storyboard to visual/animation/camera specs
# ══════════════════════════════════════════════════════════════════════════════

VISUAL_STYLE_MAP = {
    "title_card":              {"visual": "centered_text", "animation": "fade_in", "camera": "static"},
    "balance_scale_setup":     {"visual": "balance_scale",  "animation": "draw_in", "camera": "static"},
    "function_curve":          {"visual": "axes_with_curve","animation": "draw_curve","camera": "zoom_in"},
    "shape_drawing":           {"visual": "geometric_shape","animation": "draw_in", "camera": "static"},
    "scenario_illustration":   {"visual": "scene_objects",  "animation": "fade_in", "camera": "static"},
    "problem_display":         {"visual": "text_block",     "animation": "fade_in", "camera": "static"},
    "formula_display":         {"visual": "math_tex",       "animation": "write",   "camera": "static"},
    "rule_display":            {"visual": "math_tex",       "animation": "write",   "camera": "static"},
    "step_by_step":            {"visual": "sequential_math","animation": "write_sequential","camera": "static"},
    "step_by_step_with_curve": {"visual": "sequential_math_with_graph","animation": "write_sequential","camera": "pan"},
    "substitute_values":       {"visual": "math_substitution","animation": "transform","camera": "static"},
    "checkmark":                {"visual": "checkmark_icon","animation": "scale_in", "camera": "static"},
    "answer_box":               {"visual": "highlighted_box","animation": "write_then_box","camera": "zoom_in"},
}


def plan_animation(storyboard: list) -> list:
    """
    For every scene, attach visual/animation/highlight/camera/duration spec.
    Zero API calls — pure lookup + merge.
    """
    plan = []
    for scene in storyboard:
        # If it's a new visual component structure from the LLM
        if "component" in scene:
            plan.append({
                "scene": scene.get("scene", 1),
                "name": scene.get("component"),
                "duration": scene.get("duration", 5), # default 5 seconds
                "content": scene.get("props", {}),
                "component": scene.get("component"),
                "animation": scene.get("animation", "fadeIn"),
                "camera": "static",
                "highlight_color": "#A89BFF"
            })
            continue

        style = VISUAL_STYLE_MAP.get(scene.get("visual", ""), {
            "visual": "text_block", "animation": "fade_in", "camera": "static"
        })
        plan.append({
            "scene": scene.get("scene", 1),
            "name": scene.get("name", ""),
            "duration": scene.get("duration", 5),
            "content": scene.get("content", {}),
            "visual": style["visual"],
            "animation": style["animation"],
            "camera": style["camera"],
            "highlight_color": _highlight_color_for_scene(scene.get("name", "")),
        })
    return plan


def _highlight_color_for_scene(scene_name: str) -> str:
    colors = {
        "Topic": "#E8EAF6", "Given": "#60A5FA", "Formula": "#F5A623",
        "Calculation": "#7C6FFF", "Verification": "#43D98F", "Answer": "#43D98F",
    }
    return colors.get(scene_name, "#E8EAF6")
