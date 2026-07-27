import sys
import os
import ast
import traceback
from langchain_core.prompts import PromptTemplate
from llm_client import FusionLLM

_SYMPY_PROMPT = PromptTemplate.from_template(
"""You are a Python SymPy code generator.
Write a Python script that uses SymPy to solve the following math problem.
The code must print the final numerical or symbolic answer clearly.
Do not use `input()`. Do not include plotting. Do not write markdown blocks around the code.

Rules:
- Print the final answers simply (e.g. print("x =", root1) or print(final_value))
- Keep the code concise and correct.
- Assume 'import sympy' is already done, but you can import it if you want.

Question:
{question}

Return ONLY valid python code.
""")

def _strip_fences(raw):
    raw = raw.strip()
    if raw.startswith("```python"):
        raw = raw[9:]
    elif raw.startswith("```"):
        raw = raw[3:]
    if raw.endswith("```"):
        raw = raw[:-3]
    return raw.strip()

def solve_with_sympy(question, temperature=0.1):
    try:
        llm = FusionLLM(temperature=temperature)
        raw_code = llm.invoke(_SYMPY_PROMPT.format(question=question)).content
        code = _strip_fences(raw_code)
        
        # Execute the code safely
        import io
        from contextlib import redirect_stdout
        
        f = io.StringIO()
        with redirect_stdout(f):
            from services.security.sandbox import safe_execute_code
            local_env = safe_execute_code(code, timeout_seconds=5.0)
            
        output = f.getvalue().strip()
        if output:
            return output
        return "SymPy solved successfully but printed no output."
    except Exception as e:
        # If sympy execution fails, return the error so we can fall back to normal LLM
        return f"SymPy Verification Failed: {str(e)}"

if __name__ == "__main__":
    test_q = "Solve x^2 - 5x + 6 = 0"
    print("Testing SymPy with:", test_q)
    print("Output:", solve_with_sympy(test_q))
