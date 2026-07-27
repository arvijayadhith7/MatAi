from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        question = Text("A 1000ml mixture has 200ml replaced 3 times. Find the final amount of milk.", font_size=20, color=YELLOW)
        question.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(question))
        self.wait(2)
        self.play(FadeOut(question))

        # Scene 2: Given Data
        given_data = Text("Given: 1000ml mixture, 200ml replaced 3 times", font_size=20, color=YELLOW)
        given_data.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(given_data))
        self.wait(2)
        self.play(FadeOut(given_data))

        # Scene 3: Find
        find = Text("Find: Final amount of milk", font_size=20, color=YELLOW)
        find.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(find))
        self.wait(2)
        self.play(FadeOut(find))

        # Scene 4: Formula
        formula = Text("F = (1 - r)^n * Initial", font_size=20, color=YELLOW)
        formula.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(formula))
        self.wait(2)
        self.play(FadeOut(formula))

        # Scene 5: Substitution
        substitution = Text("r = 200/1000, n = 3, Initial = 1000 * (milk fraction)", font_size=20, color=YELLOW)
        substitution.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(substitution))
        self.wait(2)
        self.play(FadeOut(substitution))

        # Scene 6: Calculation
        calculation = Text("F = (1 - 0.2)^3 * 1000 * (milk fraction)", font_size=20, color=YELLOW)
        calculation.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(calculation))
        self.wait(1)
        calculation2 = Text("= (0.8)^3 * 1000 * (milk fraction)", font_size=20, color=YELLOW)
        calculation2.to_edge(DOWN, buff=0.4)
        self.play(Transform(calculation, calculation2))
        self.wait(1)
        calculation3 = Text("= 0.512 * 1000 * (milk fraction)", font_size=20, color=YELLOW)
        calculation3.to_edge(DOWN, buff=0.4)
        self.play(Transform(calculation, calculation3))
        self.wait(2)
        self.play(FadeOut(calculation))

        # Scene 7: Verification
        verification = Text("Check if total volume remains 1000ml after replacements", font_size=20, color=YELLOW)
        verification.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(verification))
        self.wait(2)
        self.play(FadeOut(verification))

        # Scene 8: Final Answer
        final_answer = Text("512", font_size=40, color=GREEN)
        final_answer.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(final_answer))
        surround = SurroundingRectangle(final_answer, color=GREEN, buff=0.2)
        self.play(FadeIn(surround))
        self.wait(2)
        self.play(FadeOut(final_answer), FadeOut(surround))

        # Scene 9: Common Mistakes
        common_mistakes = Text("Forgetting to apply same fraction for all replacements", font_size=20, color=YELLOW)
        common_mistakes.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(common_mistakes))
        self.wait(2)
        self.play(FadeOut(common_mistakes))

        # Scene 10: Quick Tip
        quick_tip = Text("Use formula F = (1 - r)^n * Initial for repeated replacements", font_size=20, color=YELLOW)
        quick_tip.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(quick_tip))
        self.wait(2)
        self.play(FadeOut(quick_tip))