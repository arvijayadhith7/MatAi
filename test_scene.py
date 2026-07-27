from manim import *
class MyScene(Scene):
    def construct(self):
        t = Text("Hello")
        self.play(FadeIn(t))
        self.wait(1)
