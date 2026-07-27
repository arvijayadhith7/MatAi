# -*- coding: utf-8 -*-
"""
scene_builder.py — Converts lesson JSON into Motion Canvas scene list.
Zero API calls. Pure local logic.
Maps topic → correct slide types → correct data extraction.
"""
from local_logic import lookup_formula


def build_scenes(lesson: dict, topic: str) -> list:
    """
    Entry point. Returns a list of scene dicts for motion_canvas.render_infographic().
    Each scene has: {type, duration, content}
    """
    builders = {
        "word_problem":  _scenes_word_problem,
        "algebra":       _scenes_algebra,
        "geometry":      _scenes_geometry,
        "trigonometry":  _scenes_trigonometry,
        "statistics":    _scenes_statistics,
        "calculus":      _scenes_calculus,
        "arithmetic":    _scenes_arithmetic,
    }
    builder = builders.get(topic, _scenes_default)
    return builder(lesson)


# ── WORD PROBLEMS (Profit/Loss, Speed, Mixture, Age, Percentage) ──────────────

def _scenes_word_problem(lesson: dict) -> list:
    problem      = lesson.get("problem_description", lesson.get("given", ""))
    steps        = lesson.get("steps", [])
    final_answer = lesson.get("final_answer", "")
    formula      = lesson.get("formula", "")
    given        = lesson.get("given", "")
    topic_label  = _detect_word_subtopic(problem)

    scenes = []

    # Scene 1 — Title
    scenes.append({
        "type": "TitleSlide", "duration": 4,
        "content": {
            "title":    problem[:120],
            "subtitle": f"Mathematics · {topic_label}",
            "bullets":  [_keyword_from_topic(topic_label)],
        }
    })

    # Scene 2 — SplitCards: show the two main values from given
    pair = _extract_value_pair(given, topic_label)
    if pair:
        scenes.append({
            "type": "SplitCards", "duration": 5,
            "content": {
                "title": "Identify the given values",
                "left":  pair[0],
                "right": pair[1],
            }
        })

    # Scene 3 — EquationCard: first 2 steps + result
    if steps:
        step1 = steps[0]
        step2 = steps[1] if len(steps) > 1 else {}
        scenes.append({
            "type": "EquationCard", "duration": 5,
            "content": {
                "title":    f"Find the {_find_target(topic_label)}",
                "cards":    [
                    {"label": _extract_label(step1.get("label","")),
                     "value": step1.get("math","")},
                ] + ([{"label": _extract_label(step2.get("label","")),
                       "value": step2.get("math","")}] if step2 else []),
                "equation": steps[0].get("math", ""),
                "result":   steps[-1].get("math", final_answer) if len(steps) > 1 else final_answer,
                "result_color": "#E65C00",
            }
        })

    # Scene 4 — ComparisonChart + formula + green answer
    remaining_steps = [s.get("math","") for s in steps[1:]]
    scenes.append({
        "type": "ComparisonChart", "duration": 6,
        "content": {
            "title":  "Compare and calculate",
            "bars":   _extract_bars(given, topic_label),
            "steps":  [formula] + remaining_steps[-2:],
            "answer": final_answer,
        }
    })

    return scenes


# ── ALGEBRA ────────────────────────────────────────────────────────────────────

def _scenes_algebra(lesson: dict) -> list:
    steps   = lesson.get("steps", [])
    answer  = lesson.get("final_answer", "")
    summary = lesson.get("summary", "")
    formula = lesson.get("formula", "")

    return [
        {
            "type": "TitleSlide", "duration": 4,
            "content": {
                "title":    lesson.get("problem_description", "Algebra Problem"),
                "subtitle": "Mathematics · Algebra",
                "bullets":  ["equation solving"],
            }
        },
        {
            "type": "EquationCard", "duration": 5,
            "content": {
                "title":    "Step-by-step solution",
                "cards":    [{"label": s.get("label",""), "value": s.get("math","")} for s in steps[:2]],
                "equation": formula or (steps[0].get("math","") if steps else ""),
                "result":   steps[1].get("math","") if len(steps) > 1 else answer,
                "result_color": "#E65C00",
            }
        },
        {
            "type": "ComparisonChart", "duration": 6,
            "content": {
                "title":  "Final working",
                "bars":   [],
                "steps":  [s.get("math","") for s in steps[2:]],
                "answer": answer,
            }
        }
    ]


# ── GEOMETRY ──────────────────────────────────────────────────────────────────

def _scenes_geometry(lesson: dict) -> list:
    steps   = lesson.get("steps", [])
    answer  = lesson.get("final_answer", "")
    formula = lesson.get("formula", "")

    return [
        {
            "type": "TitleSlide", "duration": 4,
            "content": {
                "title":    lesson.get("problem_description","Geometry Problem"),
                "subtitle": "Mathematics · Geometry",
                "bullets":  ["shape calculation"],
            }
        },
        {
            "type": "SplitCards", "duration": 5,
            "content": {
                "title": "Given measurements",
                "left":  {"label":"Formula","icon":"📐","value": formula},
                "right": {"label":"Given",  "icon":"📏","value": steps[0].get("math","") if steps else ""},
            }
        },
        {
            "type": "ComparisonChart", "duration": 6,
            "content": {
                "title":  "Calculation",
                "bars":   [],
                "steps":  [s.get("math","") for s in steps[1:]],
                "answer": answer,
            }
        }
    ]


# ── TRIGONOMETRY ──────────────────────────────────────────────────────────────

def _scenes_trigonometry(lesson: dict) -> list:
    steps   = lesson.get("steps", [])
    answer  = lesson.get("final_answer", "")

    return [
        {
            "type": "TitleSlide", "duration": 4,
            "content": {
                "title":    lesson.get("problem_description","Trigonometry Problem"),
                "subtitle": "Mathematics · Trigonometry",
                "bullets":  ["trigonometric identity"],
            }
        },
        {
            "type": "EquationCard", "duration": 6,
            "content": {
                "title":    "Step-by-step solution",
                "cards":    [{"label": s.get("label",""), "value": s.get("math","")} for s in steps],
                "equation": steps[0].get("math","") if steps else "",
                "result":   answer,
                "result_color": "#1e8e3e",
            }
        }
    ]


# ── STATISTICS ────────────────────────────────────────────────────────────────

def _scenes_statistics(lesson: dict) -> list:
    problem = lesson.get("problem_description", "")
    steps   = lesson.get("steps", [])
    answer  = lesson.get("final_answer", "")
    import re
    nums = re.findall(r"\b(\d+(?:\.\d+)?)\b", problem)
    bars = [{"label": f"Value {i+1}", "value": float(n)} for i, n in enumerate(nums[:6])]

    return [
        {
            "type": "TitleSlide", "duration": 4,
            "content": {
                "title":    problem[:120],
                "subtitle": "Mathematics · Statistics",
                "bullets":  ["descriptive statistics"],
            }
        },
        {
            "type": "ComparisonChart", "duration": 7,
            "content": {
                "title":  "Data and calculation",
                "bars":   bars,
                "steps":  [s.get("math","") for s in steps],
                "answer": answer,
            }
        }
    ]


# ── CALCULUS ──────────────────────────────────────────────────────────────────

def _scenes_calculus(lesson: dict) -> list:
    steps   = lesson.get("steps", [])
    answer  = lesson.get("final_answer", "")
    formula = lesson.get("formula", "")

    return [
        {
            "type": "TitleSlide", "duration": 4,
            "content": {
                "title":    lesson.get("problem_description","Calculus Problem"),
                "subtitle": "Mathematics · Calculus",
                "bullets":  ["differentiation / integration"],
            }
        },
        {
            "type": "EquationCard", "duration": 6,
            "content": {
                "title":    "Applying the rule",
                "cards":    [{"label": s.get("label",""), "value": s.get("math","")} for s in steps[:3]],
                "equation": formula,
                "result":   answer,
                "result_color": "#1e8e3e",
            }
        }
    ]


# ── ARITHMETIC ────────────────────────────────────────────────────────────────

def _scenes_arithmetic(lesson: dict) -> list:
    return _scenes_default(lesson)


# ── DEFAULT ───────────────────────────────────────────────────────────────────

def _scenes_default(lesson: dict) -> list:
    steps   = lesson.get("steps", [])
    answer  = lesson.get("final_answer", "")

    return [
        {
            "type": "TitleSlide", "duration": 4,
            "content": {
                "title":    lesson.get("problem_description","Math Problem"),
                "subtitle": "Mathematics",
                "bullets":  [],
            }
        },
        {
            "type": "EquationCard", "duration": 5,
            "content": {
                "title":    "Solution",
                "cards":    [{"label": s.get("label",""), "value": s.get("math","")} for s in steps[:4]],
                "equation": steps[0].get("math","") if steps else "",
                "result":   answer,
                "result_color": "#1e8e3e",
            }
        }
    ]


# ── Helpers ───────────────────────────────────────────────────────────────────

def _detect_word_subtopic(problem: str) -> str:
    p = problem.lower()
    if "profit" in p or "loss" in p:            return "Profit and Loss"
    if "speed" in p or "distance" in p:         return "Speed, Distance & Time"
    if "mixture" in p or "vessel" in p:         return "Mixtures and Alligation"
    if "age" in p or "years old" in p:          return "Age Problems"
    if "percent" in p:                          return "Percentage"
    if "simple interest" in p:                  return "Simple Interest"
    if "compound interest" in p:               return "Compound Interest"
    if "work" in p and "day" in p:             return "Time and Work"
    if "pipe" in p or "cistern" in p:          return "Pipes and Cisterns"
    return "Word Problem"


def _keyword_from_topic(topic_label: str) -> str:
    return topic_label.lower().replace(" and ", " & ").replace(",", "")


def _find_target(topic_label: str) -> str:
    targets = {
        "Profit and Loss":         "profit percentage",
        "Speed, Distance & Time":  "speed",
        "Mixtures and Alligation": "remaining quantity",
        "Age Problems":            "age",
        "Percentage":              "percentage",
        "Simple Interest":         "interest",
        "Compound Interest":       "amount",
    }
    return targets.get(topic_label, "answer")


def _extract_label(label_str: str) -> str:
    import re
    return re.sub(r"^Step\s*\d+[:\-\s]*", "", label_str).strip()


def _extract_value_pair(given: str, topic_label: str):
    """Try to extract two key values for SplitCards from the given field."""
    import re
    nums = re.findall(r"[\₹\$]?\s*(\d+(?:\.\d+)?)", given)
    if len(nums) < 2:
        return None

    if "Profit" in topic_label or "Loss" in topic_label:
        return [
            {"label": "Cost Price (CP)",    "icon": "🛒", "value": f"\\text{{CP}} = \\text{{₹}}{nums[0]}"},
            {"label": "Selling Price (SP)", "icon": "💰", "value": f"\\text{{SP}} = \\text{{₹}}{nums[1]}"},
        ]
    if "Speed" in topic_label:
        return [
            {"label": "Distance", "icon": "🛣️",  "value": f"\\text{{D}} = {nums[0]}"},
            {"label": "Time",     "icon": "⏱️",  "value": f"\\text{{T}} = {nums[1]}"},
        ]
    if "Interest" in topic_label:
        return [
            {"label": "Principal", "icon": "🏦", "value": f"P = {nums[0]}"},
            {"label": "Rate",      "icon": "📊", "value": f"R = {nums[1]}\\%"},
        ]
    # Generic
    return [
        {"label": "Value 1", "icon": "1️⃣", "value": nums[0]},
        {"label": "Value 2", "icon": "2️⃣", "value": nums[1]},
    ]


def _extract_bars(given: str, topic_label: str) -> list:
    import re
    nums = re.findall(r"(\d+(?:\.\d+)?)", given)
    if len(nums) >= 2:
        if "Profit" in topic_label:
            return [
                {"label": f"Cost Price = ₹{nums[0]}",   "value": float(nums[0])},
                {"label": f"Profit = ₹{float(nums[1])-float(nums[0]):.0f}", "value": float(nums[1])-float(nums[0])},
            ]
        return [{"label": f"Value {i+1}", "value": float(n)} for i, n in enumerate(nums[:3])]
    return []
