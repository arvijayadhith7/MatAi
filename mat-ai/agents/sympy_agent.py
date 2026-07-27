import sys, os, json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import logging
import sympy

logger = logging.getLogger("SymPyAgent")

async def run_sympy_agent(parsed_data: dict, intent: dict, feedback: str = None) -> dict:
    """
    Solves symbolic problems deterministically using SymPy, completely bypassing LLM text generation.
    """
    try:
        equation_str = parsed_data.get("equation")
        var_to_solve = parsed_data.get("variable_to_solve")
        
        if not equation_str or not var_to_solve:
            return _fallback_error("Missing equation or variable in parsed data.")
            
        logger.info(f"SymPy executing: solve {equation_str} for {var_to_solve}")
        
        # Handle equations with '='
        if "=" in equation_str:
            left, right = equation_str.split("=", 1)
            # Standardize by moving right side to left: left - (right) = 0
            expr_str = f"({left}) - ({right})"
        else:
            expr_str = equation_str
            
        # Replace common LLM parser formats (e.g. ^ to **)
        expr_str = expr_str.replace("^", "**")
            
        # Create sympy symbol
        sym_var = sympy.Symbol(var_to_solve.strip())
        
        # Parse expression safely
        expr = sympy.sympify(expr_str)
        
        # Solve
        solution = sympy.solve(expr, sym_var)
        
        # Format solution for JSON output
        if isinstance(solution, list):
            result_str = ", ".join(str(s) for s in solution)
        else:
            result_str = str(solution)
            
        logger.info(f"SymPy solution: {result_str}")
        
        return {
            "topic": intent.get("topic", "Algebra"),
            "given": [{"label": "Equation", "value": equation_str}],
            "find": var_to_solve,
            "formula": [{"name": "SymPy Computer Algebra System", "expression": expr_str}],
            "steps": [
                {
                    "step": 1,
                    "action": f"Solve equation for {var_to_solve}",
                    "expression": expr_str,
                    "result": result_str
                }
            ],
            "answer": f"{var_to_solve} = {result_str}",
            "verification": {
                "method": "SymPy Deterministic Evaluation",
                "check": "System executed successfully.",
                "confirmed": True
            }
        }
    except Exception as e:
        logger.error(f"SymPy execution failed: {str(e)}")
        return _fallback_error(f"SymPy Error: {str(e)}")


def _fallback_error(error_msg: str) -> dict:
    return {
        "topic": "Error",
        "given": [],
        "find": "Error",
        "formula": [],
        "steps": [],
        "answer": error_msg,
        "verification": {
            "method": "Failed",
            "check": "Failed",
            "confirmed": False
        }
    }
