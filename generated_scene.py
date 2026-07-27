from manim import *

class MyScene(Scene):
    def construct(self):
        # ── ACT 1: STORY SCENE ──
        title = Text("Speed, Distance & Time", font_size=36, color=BLUE)
        title.to_edge(UP, buff=0.3)
        self.play(FadeIn(title))

        # Build the train
        train_body = Rectangle(width=4, height=0.8, color=BLUE, fill_opacity=0.8)
        wheel1 = Circle(radius=0.25, color=WHITE, fill_opacity=1).next_to(train_body, DOWN, buff=-0.1).shift(LEFT * 1.2)
        wheel2 = Circle(radius=0.25, color=WHITE, fill_opacity=1).next_to(train_body, DOWN, buff=-0.1).shift(RIGHT * 1.2)
        train = VGroup(train_body, wheel1, wheel2).shift(LEFT * 4)

        # Build the track and person
        track = DashedLine(start=LEFT * 6.5, end=RIGHT * 6.5, color=GRAY, dash_length=0.3).shift(DOWN * 0.5)
        head = Circle(radius=0.15, color=YELLOW, fill_opacity=1).shift(RIGHT * 2 + UP * 0.5)
        body_line = Line(head.get_bottom(), head.get_bottom() + DOWN * 0.6, color=YELLOW)
        person = VGroup(head, body_line)

        narration1 = Text("Observe the train moving along the track.", font_size=20, color=YELLOW)
        narration1.to_edge(DOWN, buff=0.4)

        self.play(FadeIn(track), FadeIn(person), FadeIn(narration1))
        self.play(FadeIn(train))
        self.play(train.animate.shift(RIGHT * 8), run_time=3)
        self.wait(2)

        # ── ACT 2: INSIGHT SCENE ──
        self.play(FadeOut(narration1))
        train.move_to(ORIGIN + UP * 0.5)
        self.play(FadeIn(train))

        brace = Brace(train_body, DOWN, color=GREEN)
        brace_label = Text("Distance traveled equals the train's length.", font_size=20, color=GREEN).next_to(brace, DOWN)

        narration2 = Text("The train covers its own length in a given time.", font_size=20, color=YELLOW)
        narration2.to_edge(DOWN, buff=0.4)

        self.play(Create(brace), FadeIn(brace_label), FadeIn(narration2))
        self.wait(3)

        # ── ACT 3: MATH SCENE ──
        story_group = VGroup(train, track, person, brace, brace_label, narration2)
        self.play(FadeOut(story_group))

        eq1 = Text("Speed = Distance ÷ Time", font_size=28, color=WHITE)
        eq2 = Text("Speed = Length ÷ Time", font_size=28, color=YELLOW)
        eq3 = Text("Speed = 15 m/s", font_size=32, color=GREEN)
        math_group = VGroup(eq1, eq2, eq3).arrange(DOWN, buff=0.5).move_to(ORIGIN)

        self.play(FadeIn(eq1))
        self.wait(1)
        self.play(FadeIn(eq2))
        self.wait(1)
        self.play(FadeIn(eq3))

        final_box = SurroundingRectangle(eq3, color=GREEN, buff=0.2)
        self.play(Create(final_box))
        self.wait(3)