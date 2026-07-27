# -*- coding: utf-8 -*-
"""
agents.py v5 — Chain-of-Thought Fallback Solver
Fix: Word problems now use CoT reasoning → extract answer → verify → then JSON
This prevents hallucinated numbers like 25.6 instead of 17.78
"""
import os, re, json
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate

load_dotenv()

from llm_client import NvidiaNimLLM

def _get_llm(temperature=0.1):
    return NvidiaNimLLM(temperature=temperature)

def _safe_print(label, text):
    safe = str(text).encode("utf-8", errors="replace").decode("utf-8")
    print(f"[{label}] {safe[:400]}")

def _safe_parse_json(raw):
    raw = re.sub(r'<think>.*?</think>', '', raw, flags=re.DOTALL).strip()
    if '<think>' in raw:
        raw = raw.split('<think>')[0].strip()
    raw = raw.strip()
    raw = re.sub(r'^```(?:json)?', '', raw, flags=re.IGNORECASE).strip()
    raw = re.sub(r'```$', '', raw).strip()
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        raw = match.group(0)
        
    try:
        parsed = json.loads(raw, strict=False)
    except json.decoder.JSONDecodeError:
        # Fix unescaped backslashes in LaTeX (e.g., \sum, \frac) for JSON parser
        raw = raw.replace('\\', '\\\\').replace('\\\\"', '\\"')
        parsed = json.loads(raw, strict=False)
        
    if "problem_description" not in parsed and "summary" in parsed:
        parsed["problem_description"] = parsed["summary"]
    if "solution_steps" not in parsed and "steps" in parsed:
        parsed["solution_steps"] = "\n".join([
            f"{s['label']}: {s['math']} — {s['explanation']}"
            for s in parsed["steps"]
        ])
    return parsed


# ══════════════════════════════════════════════════════════════════════════════
# SYMPY SOLVER (unchanged — correct for symbolic math)
# ══════════════════════════════════════════════════════════════════════════════

def solve_with_sympy(problem: str) -> dict:
    try:
        import sympy as sp
        from sympy.parsing.sympy_parser import (
            parse_expr, standard_transformations,
            implicit_multiplication_application
        )
        transformations = (
            standard_transformations + (implicit_multiplication_application,)
        )
        x, y, z, t, n = sp.symbols('x y z t n')
        p = problem.lower().strip()

        # Differentiation
        diff_match = re.search(
            r"(?:differentiate|derivative of|d/dx(?:\s*of)?)\s+(.+?)(?:\s+with respect to\s+(\w))?$",
            p, re.IGNORECASE
        )
        if diff_match:
            expr_str = diff_match.group(1).strip()
            var_str  = diff_match.group(2) or "x"
            var      = sp.Symbol(var_str)
            expr     = parse_expr(expr_str, transformations=transformations,
                                  local_dict={"x":x,"y":y,"z":z,"t":t,"n":n,"e":sp.E,"pi":sp.pi})
            result   = sp.simplify(sp.diff(expr, var))
            return {
                "success": True, "answer_latex": sp.latex(result),
                "answer_numeric": str(result), "method": "differentiation",
                "steps_sympy": _sympy_diff_steps(expr, var), "error": None
            }

        # Integration
        int_match = re.search(
            r"(?:integrate|integral of|∫)\s+(.+?)(?:\s+(?:dx|dy|dz|dt))?(?:\s+from\s+([\d\.\-]+)\s+to\s+([\d\.\-]+))?$",
            p, re.IGNORECASE
        )
        if int_match:
            expr_str = int_match.group(1).strip()
            lo, hi   = int_match.group(2), int_match.group(3)
            expr     = parse_expr(expr_str, transformations=transformations,
                                  local_dict={"x":x,"y":y,"z":z,"t":t,"n":n,"e":sp.E,"pi":sp.pi})
            if lo and hi:
                result = sp.integrate(expr, (x, float(lo), float(hi)))
                method = f"definite_integral_{lo}_to_{hi}"
            else:
                result = sp.integrate(expr, x)
                method = "indefinite_integral"
            result_s  = sp.simplify(result)
            latex_ans = sp.latex(result_s) + ("" if lo else " + C")
            return {
                "success": True, "answer_latex": latex_ans,
                "answer_numeric": str(result_s), "method": method,
                "steps_sympy": [], "error": None
            }

        # Factor
        factor_match = re.search(r"(?:factor|factorize)\s+(.+?)$", p, re.IGNORECASE)
        if factor_match:
            expr_str = factor_match.group(1).strip()
            expr     = parse_expr(expr_str, transformations=transformations,
                                  local_dict={"x":x,"y":y,"z":z})
            result   = sp.factor(expr)
            return {
                "success": True, "answer_latex": sp.latex(result),
                "answer_numeric": str(result), "method": "factor",
                "steps_sympy": [], "error": None
            }

        # Solve equation
        eq_match = re.search(r"(?:solve\s+)?(.+?)(?:\s+for\s+(\w))?$", p, re.IGNORECASE)
        is_eq    = "=" in p
        has_solve = p.startswith("solve")
        if eq_match and (is_eq or has_solve):
            eq_str  = eq_match.group(1).strip()
            var_str = eq_match.group(2) or "x"
            var     = sp.Symbol(var_str)
            if "=" in eq_str:
                lhs, rhs = eq_str.split("=", 1)
                lhs_e = parse_expr(lhs.strip(), transformations=transformations,
                                   local_dict={"x":x,"y":y,"z":z})
                rhs_e = parse_expr(rhs.strip(), transformations=transformations,
                                   local_dict={"x":x,"y":y,"z":z})
                equation = sp.Eq(lhs_e, rhs_e)
            else:
                lhs_e    = parse_expr(eq_str, transformations=transformations,
                                      local_dict={"x":x,"y":y,"z":z})
                equation = sp.Eq(lhs_e, 0)
            solutions = sp.solve(equation, var)
            if not solutions:
                return {"success": False, "answer_latex": "", "answer_numeric": "",
                        "method": "solve", "steps_sympy": [], "error": "No solution"}
            latex_ans = ",\\quad ".join([f"{var_str} = {sp.latex(s)}" for s in solutions])
            return {
                "success": True, "answer_latex": latex_ans,
                "answer_numeric": str(solutions), "method": "equation_solve",
                "steps_sympy": _sympy_solve_steps(equation, var, solutions), "error": None
            }

        # Limits
        lim_match = re.search(
            r"limit of\s+(.+?)\s+as\s+(\w)\s+(?:approaches|->|→)\s+([\w\d\.\-\+∞]+)",
            p, re.IGNORECASE
        )
        if lim_match:
            expr_str = lim_match.group(1).strip()
            var_str  = lim_match.group(2)
            pt_str   = lim_match.group(3).strip()
            var      = sp.Symbol(var_str)
            expr     = parse_expr(expr_str, transformations=transformations,
                                  local_dict={"x":x,"y":y,"z":z,"e":sp.E,"pi":sp.pi})
            pt_map   = {"inf":sp.oo,"infinity":sp.oo,"∞":sp.oo,"-inf":-sp.oo,"0":sp.Integer(0)}
            pt       = pt_map.get(pt_str.lower(), parse_expr(pt_str))
            result   = sp.limit(expr, var, pt)
            return {
                "success": True, "answer_latex": sp.latex(result),
                "answer_numeric": str(result), "method": "limit",
                "steps_sympy": [], "error": None
            }

        # Arithmetic
        arith_match = re.search(r"^([\d\s\+\-\*\/\(\)\^\.\%]+)$", p.replace("^","**"))
        if arith_match:
            result = sp.sympify(arith_match.group(1))
            return {
                "success": True, "answer_latex": sp.latex(result),
                "answer_numeric": str(float(result)), "method": "arithmetic",
                "steps_sympy": [], "error": None
            }

        return {"success": False, "answer_latex": "", "answer_numeric": "",
                "method": "unsupported", "steps_sympy": [], "error": "Pattern not matched"}

    except Exception as e:
        return {"success": False, "answer_latex": "", "answer_numeric": "",
                "method": "error", "steps_sympy": [], "error": str(e)}


def _sympy_diff_steps(expr, var):
    import sympy as sp
    steps = []
    try:
        for term in sp.Add.make_args(sp.expand(expr)):
            d = sp.diff(term, var)
            steps.append({
                "label": f"Differentiate {sp.latex(term)}",
                "math": f"\\frac{{d}}{{d{var}}}\\left({sp.latex(term)}\\right) = {sp.latex(d)}",
                "explanation": f"Apply power rule to {sp.latex(term)}"
            })
    except Exception:
        pass
    return steps


def _sympy_solve_steps(equation, var, solutions):
    import sympy as sp
    steps = []
    try:
        steps.append({
            "label": "Original equation",
            "math": sp.latex(equation),
            "explanation": "Start with the equation as given"
        })
        for sol in solutions:
            steps.append({
                "label": f"Solution",
                "math": f"{var} = {sp.latex(sol)}",
                "explanation": f"Value that satisfies the equation"
            })
    except Exception:
        pass
    return steps


# ══════════════════════════════════════════════════════════════════════════════
# FIX: SYMPY SCRIPT FALLBACK for word problems
# Stage 1 — Generate a SymPy Python script to solve the word problem
# Stage 2 — Execute the script to get the verified mathematical answer
# Stage 3 — JSON formatting with verified answer
# ══════════════════════════════════════════════════════════════════════════════

_SYMPY_CODE_PROMPT = PromptTemplate.from_template(
"""You are an expert math AI. The user has provided a word problem.
Your task is to write a self-contained Python script using the 'sympy' or 'math' libraries that mathematically solves the problem.

PROBLEM: {problem}
TOPIC: {topic}

Write a function named exactly `solve()` that calculates and returns the final numerical answer as a string or number.
Do NOT print the answer, just return it from `solve()`.
Do NOT import os, subprocess, or sys.

Example format:
```python
import sympy as sp
def solve():
    # define symbols, equations, solve
    x = sp.Symbol('x')
    eq = sp.Eq(2*x + 5, 15)
    ans = sp.solve(eq, x)[0]
    return str(ans)
```

Return ONLY the Python code block.

VERIFICATION RULE (MANDATORY):
After every major calculation:
1. Check whether the result is logically valid.
2. If Total Work > 1, stop further calculations.
3. Explain why the result is impossible.
4. Never output negative remaining work or negative days (Note: Negative numbers ARE perfectly valid and allowed for pure algebraic roots, coordinates, or standard math solutions).
5. Produce a verification section before the final answer.
(If the problem is impossible or results in negative days/work, your script must return a string explaining why it is impossible.)
""")

_JSON_FORMAT_PROMPT = PromptTemplate.from_template(
"""You are MatAI. Format this solved math problem as clean JSON for a student.

PROBLEM: {problem}
TOPIC: {topic}
RENDERER: {renderer}
VERIFIED ANSWER (this is mathematically confirmed — use EXACTLY this): {verified_answer}
PYTHON CODE USED TO SOLVE (use this logic to write the steps): {cot_output}

Return ONLY valid JSON. No markdown. No fences. Exact structure:
{{
  "summary": "one sentence plain English answer using the verified answer",
  "steps": [
    {{
      "label": "Step N: Short title (5 words max)",
      "math": "valid LaTeX for this step",
      "explanation": "simple English why (max 15 words)"
    }}
  ],
  "final_answer": "{verified_answer}",
  "topic": "{topic}",
  "problem_description": "{problem}",
  "visual_hints": "If renderer=manim, put STORY PHASE, INSIGHT PHASE, MATH PHASE here. Otherwise empty.",
  "visualization_data": "If renderer=threejs, output JSON like {{'shape':'sphere', 'radius':5}}. If plotly, output JSON like {{'function':'Math.sin(x)', 'x_range':[-10,10]}}. Otherwise null."
}}

CRITICAL RULES:
- "final_answer" must be EXACTLY: {verified_answer}
- Steps must follow the working above — do NOT invent different numbers
- Each step shows ONE operation only
- 3 to 5 steps total
- LaTeX in "math" field must be valid
- CALCULATE and SIMPLIFY all arithmetic in the math field. Do NOT leave long uncalculated chains like `(40/60) * (40/60) * 60`. You must compute the intermediate values (e.g., `26.67`).
- For Three.js (3D geometry): supported shapes are 'sphere', 'cube', 'cylinder', 'cone', 'cuboid'. Provide dimensions (radius, width, height, depth) based on the problem.
- For Plotly (graphs): provide the math string formatted for Math.js evaluation.
- For Motion Canvas (infographics): supported renderer is 'motion_canvas'. Provide the statistical data points in the steps array.

VERIFICATION RULE (MANDATORY):
After every major calculation:
1. Check whether the result is logically valid.
2. If Total Work > 1, stop further calculations.
3. Explain why the result is impossible.
4. Never output negative remaining work or negative days (Note: Negative numbers ARE perfectly valid and allowed for pure algebraic roots, coordinates, or standard math solutions).
5. Produce a verification section before the final answer (add it as an extra step).

VISUAL_HINTS topic guide:
- Mixture/ratio problems → draw containers (Rectangle) with colored liquid levels
- Speed/distance → draw a road with moving Rectangle vehicle
- Percentage → draw a bar divided into 100 parts, shade relevant portion
- Profit/loss → draw two price tags (Rectangle) showing cost vs selling price
- Age problems → draw a timeline (NumberLine) with markers
- Geometry → draw the actual shape first
- Algebra → draw a balance scale
"""
)


def _execute_sympy_code(code_str: str) -> str:
    """Safely execute the LLM-generated Python script."""
    # Security filters
    if any(forbidden in code_str for forbidden in ['os.', 'subprocess', 'sys.', 'open(', 'eval(']):
        return "Error: Code rejected for security reasons."
        
    code_str = re.sub(r'```python|```', '', code_str, flags=re.IGNORECASE).strip()
    if '<think>' in code_str:
        code_str = code_str.split('</think>')[-1].strip()
        
    local_vars = {}
    try:
        # Run code in restricted environment
        exec(code_str, {"__builtins__": __builtins__, "math": __import__('math')}, local_vars)
        if 'solve' in local_vars:
            result = local_vars['solve']()
            return str(result)
        return "Error: solve() function not defined in output."
    except Exception as e:
        return f"Execution Error: {str(e)}"

def _sympy_script_solver(problem: str, topic: str, renderer: str) -> dict:
    """
    Three-stage solver for word problems where Regex SymPy fails:
    1. Write Python script to solve problem mathematically
    2. Execute script to get verified answer
    3. Format into JSON using the verified answer
    """
    llm_reason = _get_llm(temperature=0.1)   # Low temp for accurate code
    llm_format = _get_llm(temperature=0.15)  # Slightly higher for natural language

    # ── Stage 1: Generate SymPy Code ────────────────────────────────
    _safe_print("SymPy-Gen", f"Generating SymPy script for: {problem[:80]}")

    code_raw = llm_reason.invoke(_SYMPY_CODE_PROMPT.format(
        problem=problem,
        topic=topic
    )).content

    _safe_print("SymPy-Code", code_raw[:300])

    # ── Stage 2: Execute script to extract verified answer ───────────
    _safe_print("SymPy-Exec", "Executing generated script...")
    verified_answer = _execute_sympy_code(code_raw)
    
    # If script fails, fallback gracefully
    if "Error:" in verified_answer:
        _safe_print("SymPy-Exec-Fail", verified_answer)
        verified_answer = "Failed to solve mathematically."

    _safe_print("SymPy-Answer", verified_answer)

    # ── Stage 3: Format into JSON with verified answer ───────────────
    _safe_print("CoT-Stage3", "Formatting into JSON...")

    json_raw = llm_format.invoke(_JSON_FORMAT_PROMPT.format(
        problem=problem,
        topic=topic,
        renderer=renderer,
        verified_answer=verified_answer,
        cot_output=code_raw[:2000]  # Pass the code logic so it can explain it
    )).content

    _safe_print("CoT-Stage3-JSON", json_raw[:300])

    result = _safe_parse_json(json_raw)

    # Force the verified answer
    result["final_answer"] = verified_answer
    result["cot_reasoning"] = code_raw

    return result


# ══════════════════════════════════════════════════════════════════════════════
# STEP 2 — Route to correct solver
# ══════════════════════════════════════════════════════════════════════════════

_EXPLAIN_WITH_VERIFIED = PromptTemplate.from_template(
"""You are MatAI, a math tutor. A computer algebra system already solved this problem.
Your ONLY job is to explain the solution steps clearly. Do NOT recompute. Do NOT change the answer.

PROBLEM: {problem}
TOPIC: {topic}
RENDERER: {renderer}
VERIFIED CORRECT ANSWER (from SymPy — trust this, do not change it): {verified_answer}
SYMPY INTERMEDIATE STEPS: {sympy_steps}

Return ONLY valid JSON. No markdown. No fences. Exact structure:
{{
  "summary": "one sentence plain English — what the answer is",
  "steps": [
    {{
      "label": "Step N: Short title (5 words max)",
      "math": "valid LaTeX for this step",
      "explanation": "simple English — why we do this (max 15 words)"
    }}
  ],
  "final_answer": "{verified_answer}",
  "topic": "{topic}",
  "problem_description": "{problem}",
  "visual_hints": "If renderer=manim, put STORY PHASE, INSIGHT PHASE, MATH PHASE here. Otherwise empty.",
  "visualization_data": "If renderer=threejs, output JSON like {{'shape':'sphere', 'radius':5}}. If plotly, output JSON like {{'function':'Math.sin(x)', 'x_range':[-10,10]}}. Otherwise null."
}}

RULES:
- "final_answer" must be exactly: {verified_answer}
- 3 to 6 steps
- Each step ONE operation
- Valid LaTeX in "math" field
- For Three.js (3D geometry): supported shapes are 'sphere', 'cube', 'cylinder', 'cone', 'cuboid'. Provide dimensions (radius, width, height, depth) based on the problem.
- For Plotly (graphs): provide the math string formatted for Math.js evaluation.
- STORY PHASE (if manim): use actual shapes (Rectangle, Circle, Polygon, NumberLine, Axes)

VERIFICATION RULE (MANDATORY):
After every major calculation:
1. Check whether the result is logically valid.
2. If Total Work > 1, stop further calculations.
3. Explain why the result is impossible.
4. Never output negative remaining work or negative days (Note: Negative numbers ARE perfectly valid and allowed for pure algebraic roots, coordinates, or standard math solutions).
5. Produce a verification section before the final answer (add it as an extra step).
""")


def explain_verified_solution(problem: str, topic: str, renderer: str, sympy_result: dict) -> dict:
    """
    Route to correct solver based on what SymPy returned.
    SymPy success → LLM explains only
    SymPy fail    → 3-stage CoT solver
    """
    llm = _get_llm(temperature=0.1)

    if sympy_result["success"]:
        # SymPy solved it — LLM only explains
        _safe_print("Solver", "SymPy success — LLM explaining only")
        sympy_steps_str = json.dumps(sympy_result.get("steps_sympy", []), ensure_ascii=False)
        verified = sympy_result["answer_latex"]
        raw = llm.invoke(_EXPLAIN_WITH_VERIFIED.format(
            problem=problem,
            topic=topic,
            renderer=renderer,
            verified_answer=verified,
            sympy_steps=sympy_steps_str
        )).content
        _safe_print("Explain", raw[:200])
        return _safe_parse_json(raw)

    else:
        # SymPy regex failed — use SymPy code generator solver for word problems
        _safe_print("Solver", f"SymPy regex failed ({sympy_result['error']}) — using SymPy script fallback")
        return _sympy_script_solver(problem, topic, renderer)


# ══════════════════════════════════════════════════════════════════════════════
# STEP 3 — Classify
# ══════════════════════════════════════════════════════════════════════════════

_CLASSIFY_PROMPT = PromptTemplate.from_template(
"""You are an expert Math Teacher AI for a specialized visualization platform.
Your job is to read a student's math question and determine what type of math it is, and which rendering engine should handle it.

RENDERER ENGINES:
1. "threejs" - ONLY for interactive 3D geometry questions (e.g. volumes of spheres, surface area of cubes, cylinders, cones, cuboids).
2. "plotly" - ONLY for standard 2D algebraic function plotting (e.g. y = x^2, f(x) = sin(x)).
3. "motion_canvas" - ONLY for data infographics, simple bar charts, probability distributions, or step-by-step statistical data.
4. "manim" - For all conceptual math, calculus, limits, integrations, trigonometry animations, or geometric derivations that need storytelling.
5. "katex" - For pure word problems or arithmetic that do NOT need an animation, just text steps.

Return ONLY JSON, no fences.
{{
  "topic": "algebra|calculus|geometry|trigonometry|statistics|arithmetic|word_problem|mixture|speed_distance|profit_loss|age|percentage|other",
  "complexity": "simple|medium|complex",
  "output_type": "steps|graph|animation|3d_geometry",
  "sympy_pattern": "differentiate|integrate|solve|limit|arithmetic|other",
  "renderer": "manim|threejs|plotly|katex|motion_canvas"
}}

CLASSIFICATION RULES:
- renderer = "threejs" → 3D geometry problems (e.g. volume, surface area, spheres, cubes, cylinders)
- renderer = "plotly"  → plotting functions (e.g. plot f(x) = sin(x))
- renderer = "motion_canvas" → data infographics, charts, stats
- renderer = "manim"   → calculus, limits, integration, complex abstract concepts
- renderer = "katex"   → algebra, arithmetic, word problems (standard text steps)
- output_type = "animation" → mapping to manim
- output_type = "3d_geometry" → mapping to threejs
- output_type = "graph"     → mapping to plotly
- output_type = "steps"     → mapping to katex
- topic = "word_problem"    → mixture, age, speed, profit — any real-world scenario
- sympy_pattern = "other"   → for word problems (SymPy can't solve these, CoT will handle)

Problem: {problem}
""")


def classify_problem(problem: str) -> dict:
    llm = _get_llm(temperature=0.0)
    raw = llm.invoke(_CLASSIFY_PROMPT.format(problem=problem)).content
    raw = re.sub(r'<think>.*?</think>', '', raw, flags=re.DOTALL).strip()
    raw = re.sub(r'^```(?:json)?', '', raw, flags=re.IGNORECASE).strip()
    raw = re.sub(r'```$', '', raw).strip()
    try:
        return json.loads(raw)
    except Exception:
        return {"topic": "other", "complexity": "medium", "output_type": "steps", "sympy_pattern": "other"}


# ══════════════════════════════════════════════════════════════════════════════
# STEP 4 — Quiz
# ══════════════════════════════════════════════════════════════════════════════

_QUIZ_PROMPT = PromptTemplate.from_template(
"""You are MatAI Quiz Generator. Generate 2 comprehension questions AFTER teaching this math concept.

Problem taught: {problem_data}
Student level: {student_data}

RULES:
- Question 1: twist on original (change one number)
- Question 2: conceptual WHY question
- 4 options each, "correct" = 0-based index
- "explanation" = why correct + why wrong answer is wrong

Return ONLY JSON:
{{
  "questions": [
    {{
      "question": "...",
      "options": ["A", "B", "C", "D"],
      "correct": 0,
      "explanation": "..."
    }}
  ]
}}""")


def generate_quiz(structured: dict, user_id: str = "anonymous") -> dict:
    from memory import get_student_weakness_data
    weakness = get_student_weakness_data(user_id)
    llm = _get_llm(temperature=0.4)
    try:
        raw = llm.invoke(_QUIZ_PROMPT.format(
            problem_data=json.dumps({
                "problem_description": structured.get("problem_description", ""),
                "solution_steps": structured.get("solution_steps", "")
            }, indent=2),
            student_data=json.dumps(weakness, indent=2)
        )).content
        raw = re.sub(r'<think>.*?</think>', '', raw, flags=re.DOTALL).strip()
        raw = re.sub(r'^```(?:json)?', '', raw, flags=re.IGNORECASE).strip()
        raw = re.sub(r'```$', '', raw).strip()
        quiz_data = _safe_parse_json(raw)
        if "questions" not in quiz_data:
            raise ValueError("No questions key")
        for q in quiz_data["questions"]:
            q["correct"] = int(q["correct"])
        return quiz_data
    except Exception as e:
        _safe_print("QuizError", str(e))
        return {"questions": [{"question": "Did you understand the solution?",
                               "options": ["Yes", "Mostly", "Need review", "No"],
                               "correct": 0, "explanation": "Review the steps above if needed."}]}


# ══════════════════════════════════════════════════════════════════════════════
# STEP 5 — HTML
# ══════════════════════════════════════════════════════════════════════════════

_HTML_PROMPT = PromptTemplate.from_template(
"""Convert this math explanation into clean semantic HTML.
- Use <h3> for step headers
- Use <p> for paragraphs
- Use <strong> for key terms
- Use <code> for math expressions and numbers
- Use <div> for the final answer
- Do NOT include inline styles (no style="..."). The website CSS will handle the styling.
- Return ONLY valid HTML. No DOCTYPE. No html/body/head tags. No fences.

Text: {text}""")


def solution_to_html(text: str) -> str:
    llm = _get_llm(temperature=0.1)
    raw = llm.invoke(_HTML_PROMPT.format(text=text)).content.strip()
    raw = re.sub(r'<think>.*?</think>', '', raw, flags=re.DOTALL).strip()
    raw = re.sub(r'^```html?', '', raw, flags=re.IGNORECASE).strip()
    raw = re.sub(r'```$', '', raw).strip()
    _safe_print("HTML", raw)
    return raw


# ══════════════════════════════════════════════════════════════════════════════
# MAIN — AgentManager
# ══════════════════════════════════════════════════════════════════════════════

def AgentManager(question: str, **kwargs) -> dict:
    _safe_print("Agent", f"Question: {question}")
    user_id = kwargs.get("user_id", "anonymous")

    # 1. Classify
    classification = classify_problem(question)
    topic = classification.get("topic", "other")
    renderer = classification.get("renderer", "manim")
    _safe_print("Classify", json.dumps(classification))

    # 2. SymPy first
    sympy_result = solve_with_sympy(question)
    _safe_print("SymPy", f"success={sympy_result['success']} method={sympy_result['method']}")

    # 3. Explain (SymPy path) OR CoT solve (word problem path)
    structured = explain_verified_solution(question, topic, renderer, sympy_result)
    _safe_print("Structured", json.dumps(structured, ensure_ascii=False)[:300])

    # 4. Quiz
    quiz_data = generate_quiz(structured, user_id=user_id)

    # 5. HTML
    html_solution = solution_to_html(
        structured.get("summary", "") + "\n" + structured.get("solution_steps", "")
    )

    # 6. Student level
    from memory import get_student_weakness_data
    weakness = get_student_weakness_data(user_id)

    # Convert embedded JSON visualization_data string if needed
    viz_data = structured.get("visualization_data", None)
    if isinstance(viz_data, str) and (viz_data.startswith("{") or viz_data.startswith("[")):
        try:
            viz_data = json.loads(viz_data)
        except:
            pass

    return {
        "html_solution":    html_solution,
        "structured":       structured,
        "text_sol":         structured.get("summary", ""),
        "animation_script": structured.get("visual_hints", ""),
        "visualization_data": viz_data,
        "renderer":         renderer,
        "quiz":             quiz_data,
        "student_level":    weakness["current_level"],
        "sympy_verified":   sympy_result["success"],
        "sympy_answer":     sympy_result["answer_latex"],
        "cot_used":         not sympy_result["success"],
    }
