import re
import json

text = r'{"given": "M_n \cdot \frac{V}{3} \right \text{hi} \nabla \nu \beta", "valid": "\n \t \"", "steps": {"1": "dict not list"}}'
print('Original:', text)

# 1. Fix specific known LaTeX macros that happen to start with valid JSON escape chars
for macro in [r'\frac', r'\right', r'\text', r'\nabla', r'\nu', r'\beta', r'\f', r'\b', r'\r']:
    # We only replace if they are NOT already escaped. 
    # Actually, simpler: replace all literal instances of these macros with double-backslash versions
    # But ONLY if they are not preceded by another backslash. 
    # Regex: (?<!\\)\\frac -> \\frac
    text = re.sub(r'(?<!\\)' + re.escape(macro), r'\\\\' + macro[1:], text)

# 2. Fix all other unescaped backslashes that are invalid in JSON (e.g. \c in \cdot, \m, \s)
text = re.sub(r'(?<!\\)\\([^"\\/bfnrtu])', r'\\\\\1', text)

print('Fixed:   ', text)
parsed = json.loads(text)
print("Parsed JSON:", parsed)
