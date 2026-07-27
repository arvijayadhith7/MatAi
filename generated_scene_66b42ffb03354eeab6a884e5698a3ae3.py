from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        question = Text("What is the speed of a car that travels 240 kilometers in 4 hours?", font_size=24, color=YELLOW)
        question.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(question))
        self.wait(2)
        self.play(FadeOut(question))

        # Scene 2: Given Data
        given_data = Text("Distance = 240 km, Time = 4 hours", font_size=24, color=YELLOW)
        given_data.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(given_data))
        self.wait(2)
        self.play(FadeOut(given_data))

        # Scene 3: Find
        find = Text("Find the speed of the car", font_size=24, color=YELLOW)
        find.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(find))
        self.wait(2)
        self.play(FadeOut(find))

        # Scene 4: Formula
        formula = Text("Speed = Distance ÷ Time", font_size=28, color=WHITE)
        formula.move_to(ORIGIN)
        self.play(FadeIn(formula))
        self.wait(2)
        self.play(FadeOut(formula))

        # Scene 5: Substitution
        substitution = Text("Speed = 240 km ÷ 4 hours", font_size=28, color=YELLOW)
        substitution.move_to(ORIGIN)
        self.play(FadeIn(substitution))
        self.wait(2)
        self.play(FadeOut(substitution))

        # Scene 6: Calculation
        calculation1 = Text("Speed = 240 km ÷ 4 hours", font_size=28, color=YELLOW)
        calculation1.move_to(ORIGIN + UP * 0.5)
        calculation2 = Text("Speed = 60 km/h", font_size=28, color=YELLOW)
        calculation2.move_to(ORIGIN + DOWN * 0.5)
        self.play(FadeIn(calculation1))
        self.wait(1)
        self.play(FadeIn(calculation2))
        self.wait(2)
        self.play(FadeOut(calculation1), FadeOut(calculation2))

        # Scene 7: Verification
        verification = Text("Verify the calculation: 60 km/h × 4 hours = 240 km", font_size=24, color=YELLOW)
        verification.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(verification))
        self.wait(2)
        self.play(FadeOut(verification))

        # Scene 8: Final Answer
        final_answer = Text("60 km/h", font_size=32, color=GREEN)
        final_answer.move_to(ORIGIN)
        final_box = SurroundingRectangle(final_answer, color=GREEN, buff=0.2)
        self.play(FadeIn(final_answer))
        self.play(Create(final_box))
        self.wait(3)
        self.play(FadeOut(final_answer), FadeOut(final_box))

        # Scene 9: Common Mistakes
        common_mistakes = Text("Common mistake: forgetting to convert units", font_size=24, color=YELLOW)
        common_mistakes.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(common_mistakes))
        self.wait(2)
        self.play(FadeOut(common_mistakes))

        # Scene 10: Quick Tip
        quick_tip = Text("Always check your units when calculating speed", font_size=24, color=YELLOW)
        quick_tip.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(quick_tip))
        self.wait(3)