from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        question = Text("Mixture and Replacement Problem", font_size=24, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("A vessel contains 100 litres of milk. 10 litres of milk is removed and replaced with water. This process is repeated 3 times.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(question), Write(narration))
        self.wait(2)
        self.play(FadeOut(question), FadeOut(narration))

        # Scene 2: Given Data
        given_data = Text("Initial milk = 100 litres", font_size=24, color=WHITE)
        given_data2 = Text("Removed each time = 10 litres", font_size=24, color=WHITE).next_to(given_data, DOWN, buff=0.5)
        given_data3 = Text("Replaced with water = 10 litres", font_size=24, color=WHITE).next_to(given_data2, DOWN, buff=0.5)
        given_data4 = Text("Process repeated = 3 times", font_size=24, color=WHITE).next_to(given_data3, DOWN, buff=0.5)
        narration = Text("Given data for the problem", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(given_data), Write(given_data2), Write(given_data3), Write(given_data4), Write(narration))
        self.wait(2)
        self.play(FadeOut(given_data), FadeOut(given_data2), FadeOut(given_data3), FadeOut(given_data4), FadeOut(narration))

        # Scene 3: Find
        find = Text("Find the amount of milk remaining after 3 replacements", font_size=24, color=WHITE)
        narration = Text("We need to calculate the remaining milk after each replacement", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(find), Write(narration))
        self.wait(2)
        self.play(FadeOut(find), FadeOut(narration))

        # Scene 4: Formula
        formula = Text("Remaining Milk = Q(1 - R/Q)^n", font_size=24, color=WHITE)
        narration = Text("We will use the formula for mixture and replacement problems", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(formula), Write(narration))
        self.wait(2)
        self.play(FadeOut(formula), FadeOut(narration))

        # Scene 5: Substitution
        substitution = Text("Q = 100 litres, R = 10 litres, n = 3", font_size=24, color=WHITE)
        narration = Text("Substitute the given values into the formula", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(substitution), Write(narration))
        self.wait(2)
        self.play(FadeOut(substitution), FadeOut(narration))

        # Scene 6: Calculation
        calculation = Text("Remaining Milk = 100(1 - 10/100)^3", font_size=24, color=WHITE)
        calculation2 = Text("= 100(9/10)^3", font_size=24, color=WHITE).next_to(calculation, DOWN, buff=0.5)
        calculation3 = Text("= 100 * 729/1000", font_size=24, color=WHITE).next_to(calculation2, DOWN, buff=0.5)
        calculation4 = Text("= 100 * 0.729", font_size=24, color=WHITE).next_to(calculation3, DOWN, buff=0.5)
        calculation5 = Text("= 72.90 litres", font_size=24, color=WHITE).next_to(calculation4, DOWN, buff=0.5)
        narration = Text("Calculate the remaining milk after 3 replacements", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation), Write(narration))
        self.wait(1)
        self.play(Write(calculation2))
        self.wait(1)
        self.play(Write(calculation3))
        self.wait(1)
        self.play(Write(calculation4))
        self.wait(1)
        self.play(Write(calculation5))
        self.wait(2)
        self.play(FadeOut(calculation), FadeOut(calculation2), FadeOut(calculation3), FadeOut(calculation4), FadeOut(calculation5), FadeOut(narration))

        # Scene 7: Verification
        verification = Text("Step-by-Step Method:", font_size=24, color=WHITE)
        verification2 = Text("After 1st replacement: 100 * 90/100 = 90.00 litres", font_size=24, color=WHITE).next_to(verification, DOWN, buff=0.5)
        verification3 = Text("After 2nd replacement: 90 * 90/100 = 81.00 litres", font_size=24, color=WHITE).next_to(verification2, DOWN, buff=0.5)
        verification4 = Text("After 3rd replacement: 81 * 90/100 = 72.90 litres", font_size=24, color=WHITE).next_to(verification3, DOWN, buff=0.5)
        narration = Text("Verify the answer using the step-by-step method", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(verification), Write(narration))
        self.wait(1)
        self.play(Write(verification2))
        self.wait(1)
        self.play(Write(verification3))
        self.wait(1)
        self.play(Write(verification4))
        self.wait(2)
        self.play(FadeOut(verification), FadeOut(verification2), FadeOut(verification3), FadeOut(verification4), FadeOut(narration))

        # Scene 8: Final Answer
        final_answer = Text("Milk remaining = 72.90 litres", font_size=24, color=GREEN)
        final_answer2 = Text("Water present = 100 - 72.90 = 27.10 litres", font_size=24, color=WHITE).next_to(final_answer, DOWN, buff=0.5)
        narration = Text("The final answer is", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(final_answer), Write(final_answer2), Write(narration))
        self.wait(2)
        self.play(FadeOut(final_answer), FadeOut(final_answer2), FadeOut(narration))

        # Scene 9: Common Mistakes
        common_mistakes = Text("Common mistakes: not using the correct formula or not verifying the answer", font_size=24, color=WHITE)
        narration = Text("Be careful to avoid common mistakes", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(common_mistakes), Write(narration))
        self.wait(2)
        self.play(FadeOut(common_mistakes), FadeOut(narration))

        # Scene 10: Quick Tip
        quick_tip = Text("Always verify your answer using the step-by-step method", font_size=24, color=WHITE)
        narration = Text("Quick tip for solving mixture and replacement problems", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(quick_tip), Write(narration))
        self.wait(2)