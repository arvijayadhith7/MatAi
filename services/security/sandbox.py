import ast
import math
import sympy as sp
import sys
import threading
import queue
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger("SecuritySandbox")

class SecurityValidationError(ValueError):
    """Exception raised when code fails security validation checks."""
    pass

class ExecutionTimeoutError(TimeoutError):
    """Exception raised when code execution exceeds timeout threshold."""
    pass

class SafeASTVisitor(ast.NodeVisitor):
    """AST Visitor that verifies python source code against security policies."""
    ALLOWED_MODULES = {'math', 'sympy', 'sp'}
    
    PROHIBITED_NODES = (
        ast.Global,
        ast.Nonlocal,
        ast.Delete,
    )
    
    PROHIBITED_NAMES = {
        'eval', 'exec', 'open', '__import__', 'compile', 'globals', 'locals',
        'getattr', 'setattr', 'delattr', 'breakpoint', 'input', 'raw_input',
        'file', 'execfile', 'reload', 'memoryview', 'super', 'type',
        'os', 'sys', 'subprocess', 'shutil', 'socket', 'urllib', 'requests',
        'builtins', '__builtins__'
    }

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            if alias.name not in self.ALLOWED_MODULES:
                raise SecurityValidationError(f"Forbidden module import: '{alias.name}'")

    def visit_ImportFrom(self, node: ast.ImportFrom):
        if node.module not in self.ALLOWED_MODULES:
            raise SecurityValidationError(f"Forbidden module import: '{node.module}'")
    
    def generic_visit(self, node: ast.AST):
        if isinstance(node, self.PROHIBITED_NODES):
            raise SecurityValidationError(f"Forbidden statement type detected: {type(node).__name__}")
        super().generic_visit(node)
        
    def visit_Attribute(self, node: ast.Attribute):
        if node.attr.startswith("__") and node.attr.endswith("__"):
            raise SecurityValidationError(f"Dunder attribute access forbidden: '.{node.attr}'")
        self.generic_visit(node)
        
    def visit_Name(self, node: ast.Name):
        if node.id.startswith("__") and node.id.endswith("__"):
            raise SecurityValidationError(f"Dunder identifier forbidden: '{node.id}'")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        # Check direct call by name (e.g. eval(...))
        if isinstance(node.func, ast.Name):
            if node.func.id in self.PROHIBITED_NAMES:
                raise SecurityValidationError(f"Call to prohibited function forbidden: '{node.func.id}()'")
        # Check attribute call (e.g. os.system(...))
        elif isinstance(node.func, ast.Attribute):
            if node.func.attr in self.PROHIBITED_NAMES:
                raise SecurityValidationError(f"Call to prohibited attribute method forbidden: '.{node.func.attr}()'")
        self.generic_visit(node)


def validate_python_code(code_str: str) -> None:
    """Parses and AST-validates Python source code for security compliance."""
    if not code_str or not code_str.strip():
        return
        
    try:
        tree = ast.parse(code_str)
    except SyntaxError as e:
        raise SecurityValidationError(f"Syntax error in code: {e}")
        
    visitor = SafeASTVisitor()
    visitor.visit(tree)


def safe_import(name, *args, **kwargs):
    root_name = name.split('.')[0]
    if root_name not in {'math', 'sympy', 'sp'}:
        raise SecurityValidationError(f"Forbidden module import: '{name}'")
    return __import__(name, *args, **kwargs)

def get_safe_builtins() -> Dict[str, Any]:
    """Constructs a strict minimal builtins dictionary for safe execution."""
    safe_builtins = {
        '__import__': safe_import,
        'abs': abs,
        'all': all,
        'any': any,
        'bool': bool,
        'divmod': divmod,
        'enumerate': enumerate,
        'float': float,
        'format': format,
        'int': int,
        'isinstance': isinstance,
        'issubclass': issubclass,
        'len': len,
        'list': list,
        'map': map,
        'max': max,
        'min': min,
        'pow': pow,
        'range': range,
        'repr': repr,
        'reversed': reversed,
        'round': round,
        'set': set,
        'sorted': sorted,
        'str': str,
        'sum': sum,
        'tuple': tuple,
        'zip': zip,
        'dict': dict,
        'True': True,
        'False': False,
        'None': None,
        'Exception': Exception,
        'ValueError': ValueError,
        'TypeError': TypeError,
        'ZeroDivisionError': ZeroDivisionError,
        'ArithmeticError': ArithmeticError,
    }
    return safe_builtins


def safe_execute_code(code_str: str, timeout_seconds: float = 5.0, initial_local_vars: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Validates Python source code via AST analysis, then safely executes it
    in a sandboxed global/local environment with strict builtins and a timeout guard.
    
    Returns the resulting dictionary of local variables.
    """
    validate_python_code(code_str)

    exec_builtins = get_safe_builtins()
    global_env = {
        "__builtins__": exec_builtins,
        "math": math,
        "sympy": sp,
        "sp": sp,
    }
    
    local_env = dict(initial_local_vars) if initial_local_vars else {}

    res_queue = queue.Queue()

    def worker():
        try:
            exec(code_str, global_env, local_env)
            res_queue.put(("success", local_env))
        except Exception as err:
            res_queue.put(("error", err))

    t = threading.Thread(target=worker, daemon=True)
    t.start()
    t.join(timeout=timeout_seconds)

    if t.is_alive():
        logger.error(f"[Sandbox] Code execution timed out after {timeout_seconds}s")
        raise ExecutionTimeoutError(f"Execution timed out after {timeout_seconds} seconds")

    if res_queue.empty():
        raise RuntimeError("Code execution thread terminated unexpectedly without output.")

    status, val = res_queue.get()
    if status == "error":
        raise val

    return val
