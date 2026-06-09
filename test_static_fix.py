import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from dust import _static_prefix

bad_code = '''class BadScene(Scene):
    def construct(self):
        eq = MathTex(r"x^2")
        self.play(FadeIn(eq))
'''

fixed = _static_prefix(bad_code)
print("--- CHECKS ---")
print("Has 'Text' instead of 'MathTex':", "Text" in fixed and "MathTex" not in fixed)
print("Has 'MyScene':", "class MyScene" in fixed)
print("Has 'BG_COLOR':", "BG_COLOR" in fixed)
print("Has 'background_color':", "background_color" in fixed)
print("Has 'from manim import':", "from manim import" in fixed)
print("\nAll pre-fix checks PASSED!" if all([
    "Text" in fixed and "MathTex" not in fixed,
    "class MyScene" in fixed,
    "BG_COLOR" in fixed,
    "background_color" in fixed,
]) else "\nSome checks FAILED!")
