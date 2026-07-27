import sympy as sp
import re
import sys
from llm_client import NvidiaNimLLM

llm = NvidiaNimLLM(temperature=0.1)

def sympy_solve_question(question: str) -> dict:
    """
    Translates a natural language math question into a SymPy execution script,
    runs it safely, and returns the resolved math variables.
    """
    prompt = f"""You are a SymPy Python code generation assistant.
Convert the user's math question into a executable Python snippet using SymPy.
The code MUST:
1. Define the necessary symbols (e.g., x = sp.Symbol('x') or similar).
2. Compute the solution, derivative, integral, or limit.
3. Assign the final result to a variable named `result` (can be a list of solutions, an expression, or a single value).
4. Assign the primary formula used to a variable named `formula`.
5. Assign a list of step-by-step intermediate expressions to a variable named `steps` (list of strings representing equations/steps).

Return ONLY the executable Python block. Do not include markdown code fences (```python or ```). Do not include any explanations.

Example 1:
Question: Solve x^2 - 5x + 6 = 0
Code:
x = sp.Symbol('x')
eq = sp.Eq(x**2 - 5*x + 6, 0)
result = sp.solve(eq, x)
formula = "x^2 - 5x + 6 = 0"
steps = ["x^2 - 5x + 6 = 0", "(x - 2)(x - 3) = 0", "x = 2 or x = 3"]

Example 2:
Question: Find the derivative of x^2 * sin(x)
Code:
x = sp.Symbol('x')
expr = x**2 * sp.sin(x)
result = sp.diff(expr, x)
formula = "d/dx [x^2 * sin(x)]"
steps = ["d/dx [x^2 * sin(x)]", "x^2 * d/dx[sin(x)] + sin(x) * d/dx[x^2]", "x^2 * cos(x) + 2*x * sin(x)"]

Question: {question}
Code:"""

    try:
        response = llm.invoke(prompt)
        code_content = response.content.strip()
        
        # Clean potential markdown fences
        code_content = re.sub(r"^```python", "", code_content, flags=re.IGNORECASE).strip()
        code_content = re.sub(r"^```", "", code_content).strip()
        code_content = re.sub(r"```$", "", code_content).strip()

        # Execute code safely inside AST sandbox
        from services.security.sandbox import safe_execute_code
        local_context = safe_execute_code(code_content, timeout_seconds=5.0, initial_local_vars={"sp": sp, "sp_result": None})

        result = local_context.get("result", "")
        formula = local_context.get("formula", "")
        steps = local_context.get("steps", [])

        # Format outputs as strings
        return {
            "success": True,
            "result": str(result),
            "formula": str(formula),
            "steps": [str(s) for s in steps],
            "raw_code": code_content
        }
    except Exception as e:
        print(f"[SymPy Solver Error] {e}")
        return {
            "success": False,
            "error": str(e),
            "result": "",
            "formula": "",
            "steps": []
        }
