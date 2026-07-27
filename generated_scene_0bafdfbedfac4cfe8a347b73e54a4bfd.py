from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        question = Text("Work and Time Problem", font_size=24, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("A can do a work in 10 days, B in 15 days, C in 20 days. Find the work done by A, B, and C in 7 days.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(question), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(question), FadeOut(narration))

        # Scene 2: Given Data
        given_data = Text("A: 10 days, B: 15 days, C: 20 days", font_size=24, color=YELLOW).move_to(ORIGIN)
        narration = Text("Given data: A, B, and C's work rates.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(given_data), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(given_data), FadeOut(narration))

        # Scene 3: Find
        find = Text("Work done by A, B, and C in 7 days", font_size=24, color=YELLOW).move_to(ORIGIN)
        narration = Text("We need to find the work done by A, B, and C in 7 days.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(find), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(find), FadeOut(narration))

        # Scene 4: Formula
        formula = Text("Rate = 1 / Time", font_size=24, color=YELLOW).move_to(ORIGIN)
        narration = Text("The formula to calculate the rate is: Rate = 1 / Time.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(formula), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(formula), FadeOut(narration))

        # Scene 5: Substitution
        substitution = Text("A's rate = 1/10, B's rate = 1/15, C's rate = 1/20", font_size=24, color=YELLOW).move_to(ORIGIN)
        narration = Text("Substitute the given values into the formula.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(substitution), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(substitution), FadeOut(narration))

        # Scene 6: Calculation
        calculation = Text("A's rate = 0.1, B's rate = 0.0667, C's rate = 0.05", font_size=24, color=YELLOW).move_to(ORIGIN)
        narration = Text("Calculate the individual rates.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(calculation), FadeIn(narration))
        self.wait(1)
        calculation2 = Text("Combined rate = 0.1 + 0.0667 + 0.05 = 0.2167", font_size=24, color=YELLOW).next_to(calculation, DOWN)
        self.play(FadeIn(calculation2))
        self.wait(1)
        calculation3 = Text("Work done in 7 days = 0.2167 * 7 = 1.5168", font_size=24, color=YELLOW).next_to(calculation2, DOWN)
        self.play(FadeIn(calculation3))
        self.wait(1)
        self.play(FadeOut(calculation), FadeOut(calculation2), FadeOut(calculation3), FadeOut(narration))

        # Scene 7: Verification
        verification = Text("Combined rate = 0.2167", font_size=24, color=YELLOW).move_to(ORIGIN)
        narration = Text("Verify the combined rate.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(verification), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(verification), FadeOut(narration))

        # Scene 8: Final Answer
        final_answer = Text("0.65", font_size=24, color=GREEN).move_to(ORIGIN)
        surround = SurroundingRectangle(final_answer, color=GREEN, buff=0.2)
        narration = Text("The final answer is the work done by C in the remaining time.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(final_answer), FadeIn(surround), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(final_answer), FadeOut(surround), FadeOut(narration))

        # Scene 9: Common Mistakes
        common_mistakes = Text("Forgetting to calculate individual rates", font_size=24, color=YELLOW).move_to(ORIGIN)
        narration = Text("A common mistake is forgetting to calculate individual rates.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(common_mistakes), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(common_mistakes), FadeOut(narration))

        # Scene 10: Quick Tip
        quick_tip = Text("Calculate combined rate first", font_size=24, color=YELLOW).move_to(ORIGIN)
        narration = Text("A quick tip is to calculate the combined rate first.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(quick_tip), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(quick_tip), FadeOut(narration))