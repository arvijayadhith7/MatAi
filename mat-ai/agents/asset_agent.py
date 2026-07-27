"""
Stage 7 — Video Asset Generation Agent
Uses visual plan to generate Manim Python code for each scene.
Route: NVIDIA Qwen (complex code generation needs the largest model)
"""
import sys, os, json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_client import LLMClient

SYSTEM_PROMPT = """You are a multimedia code generation expert for a math education video platform.
Your job is to convert a visual animation plan into rendering instructions. You can use TWO engines:
1. 'manim': For mathematical equations, graphs, geometry, and step-by-step problem solving.
2. 'motion_canvas': For infographics, charts, tables, text-heavy slides, or high-level concept summaries.

RULES:
1. You MUST output a JSON object containing a list of scenes.
2. For 'manim' scenes, provide valid Python code using manim library (Community Edition). DO NOT use external assets. Use dark background `#0f0f23` and bright colors. The class MUST be named `MathScene`.
3. CRITICAL MANIM RULE: You MUST use `Tex` or `MathTex` (not `Text`) for any string containing mathematical equations, variables, or LaTeX syntax (like `\\frac`). `Text` does not render LaTeX. Use raw strings `r"..."` for LaTeX.
4. For 'motion_canvas' scenes (such as Profit & Loss/Aptitude infographics), output JSON using this strict slide schema:
   [
     { "type": "TitleSlide", "title": "Main Title", "subtitle": "Category" },
     { "type": "SplitCards", "title": "Step 1", "left": {"label": "CP", "value": "800", "icon": "cart"}, "right": {"label": "SP", "value": "920", "icon": "money"} },
     { "type": "EquationCard", "title": "Step 2", "equation": "Profit = SP - CP = 920 - 800", "result": "120" },
     { "type": "ComparisonChart", "title": "Step 3", "bars": [{"label": "CP", "value": 800, "color": "blue"}, {"label": "Profit", "value": 120, "color": "red"}], "equation": "Profit % = 120/800 * 100 = 15%" }
   ]
   Provide this EXACT array format under the `content` key for `motion_canvas` scenes.
5. Return ONLY valid JSON.
6. ONLY use the following Visual Component conceptual objects (map to Manim/Motion Canvas equivalents): Core (NumberLine, CoordinatePlane, Grid, Axes, Arrow, Label, Highlight), Shapes (Circle, Triangle, Rectangle, Polygon, Cube, Cylinder, Sphere, Cone), Graphs (LineGraph, BarChart, PieChart, Histogram, ScatterPlot, FunctionGraph), Math (FractionBar, MatrixGrid, VectorArrow, UnitCircle, ProbabilityTree, VennDiagram), Aptitude (Train, Track, Clock, Calendar, MoneyStack, Coin, Dice, Cards, Boat, River).

Required JSON schema:
{
  "scenes": [
    {
      "engine": "manim" | "motion_canvas",
      "content": "<Python string for Manim OR JSON object for Motion Canvas>"
    }
  ]
}
"""

llm = LLMClient()

async def run_asset_agent(visual_plan: dict, raw_solution: dict) -> dict:
    """
    Returns a JSON dict specifying the rendering engine and content for each scene.
    """
    try:
        from llm_client import LLMClient
        client = LLMClient()
        
        prompt = f"""Generate the rendering assets (Manim code and/or Motion Canvas data) to animate this math solution.

Solution Data:
{json.dumps(raw_solution, indent=2)}

Visual Plan:
{json.dumps(visual_plan, indent=2)}

Generate the JSON scenes now."""

        result = client.generate_json(
            prompt=prompt,
            system=SYSTEM_PROMPT,
            route_priority=["nvidia", "groq", "openrouter"]
        )
        return result
        
    except Exception as e:
        print(f"Asset agent error: {e}")
        return _default_assets(raw_solution)


def _default_assets(solution: dict) -> dict:
    """Generates a minimal valid JSON payload for Manim fallback."""
    answer = solution.get("answer", "Solution")
    topic = solution.get("topic", "Mathematics")
    steps = solution.get("steps", [])
    
    step_lines = []
    for i, step in enumerate(steps):
        expr = step.get("expression", step.get("action", f"Step {i+1}"))
        result = step.get("result", "")
        safe_expr = expr.replace('"', '\\"')
        safe_result = str(result).replace('"', '\\"')
        step_lines.append(f'''
        step{i+1} = MathTex(r"{safe_expr} = {safe_result}", font_size=36, color=WHITE)
        step{i+1}.shift(DOWN * {0.8 * (i+1)})
        self.play(Write(step{i+1}))
        self.wait(0.5)''')
    
    steps_code = "\n".join(step_lines) if step_lines else """
        step1 = Text("Solving...", font_size=36, color=WHITE)
        self.play(Write(step1))
        self.wait(1)"""
    
    safe_answer = str(answer).replace('"', '\\"')
    safe_topic = topic.replace('"', '\\"')
    
    manim_code = f'''from manim import *

class MathScene(Scene):
    def construct(self):
        self.camera.background_color = "#0f0f23"
        
        # Title
        title = Text("{safe_topic}", font_size=48, color=YELLOW)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)
        {steps_code}
        
        # Final Answer
        self.play(*[FadeOut(mob) for mob in self.mobjects if mob != title])
        answer_box = Rectangle(width=8, height=1.5, color=YELLOW, fill_opacity=0.1)
        answer_text = MathTex(r"\\text{{Answer: }} {safe_answer}", font_size=42, color=GREEN)
        answer_group = VGroup(answer_box, answer_text)
        answer_group.move_to(ORIGIN)
        self.play(Create(answer_box), Write(answer_text))
        self.wait(2)
'''
    return {
        "scenes": [
            {
                "engine": "manim",
                "content": manim_code
            }
        ]
    }
