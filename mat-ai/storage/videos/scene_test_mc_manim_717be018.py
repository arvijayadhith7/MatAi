from manim import *
class MathScene(Scene):
    def construct(self):
        title = Text("Test Manim", font_size=48, color=YELLOW)
        self.play(Write(title))
        self.wait(1)