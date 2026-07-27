"""
Stage 2b — Validator Agent (Pre-Solve Validation)
Pure logic — no LLM needed. Runs validation checks on parsed data before solving.
"""

async def run_validator_agent(parsed_data: dict) -> tuple:
    """
    Validates parsed math data before it reaches the Solver.
    Returns (is_valid: bool, message: str)
    """
    errors = []

    # Check 1: Must have original question
    if not parsed_data.get("original_question"):
        errors.append("Missing original question text.")

    # Check 2: Must have something to find
    if not parsed_data.get("find"):
        errors.append("No target variable identified. What should we solve for?")

    # Check 3: Must have variables or workers
    has_vars = bool(parsed_data.get("variables"))
    has_workers = bool(parsed_data.get("workers"))
    has_equation = bool(parsed_data.get("equation"))
    if not (has_vars or has_workers or has_equation):
        errors.append("No numerical data extracted from the question.")

    # Check 4: Worker days must be positive (Time & Work problems)
    for worker in parsed_data.get("workers", []):
        days = worker.get("days")
        if days is not None:
            try:
                if float(days) <= 0:
                    errors.append(f"Worker '{worker.get('name', '?')}' has invalid days: {days}. Days must be positive.")
            except ValueError:
                pass  # not a valid number, let solver handle it

    # Check 5: Look for divide-by-zero risk
    for var in parsed_data.get("variables", []):
        val = var.get("value")
        if val == 0 or val == "0":
            errors.append(f"Variable '{var.get('name', '?')}' is zero — potential divide-by-zero.")

    if errors:
        return False, " | ".join(errors)
    
    return True, "Validation passed."
