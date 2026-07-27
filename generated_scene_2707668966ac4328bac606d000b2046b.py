from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        question = Text("Mixture and Replacement Problem", font_size=24, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("A vessel contains 80 litres of milk. 20 litres of milk is removed and replaced with water. This process is repeated 3 times. How much milk is left?", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(question), Write(narration))
        self.wait(2)
        self.play(FadeOut(question), FadeOut(narration))

        # Scene 2: Given Data
        given_data = Text("Initial milk = 80 litres, Removed each time = 20 litres, Replaced with water = 20 litres, Process repeated = 3 times", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Given data", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(given_data), Write(narration))
        self.wait(2)
        self.play(FadeOut(given_data), FadeOut(narration))

        # Scene 3: Find
        find = Text("Find the amount of milk left after 3 replacements", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("We need to find the amount of milk left", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(find), Write(narration))
        self.wait(2)
        self.play(FadeOut(find), FadeOut(narration))

        # Scene 4: Formula
        formula = Text("Remaining Milk = Q(1 - R/Q)^n", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("We will use the formula for mixture and replacement", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(formula), Write(narration))
        self.wait(2)
        self.play(FadeOut(formula), FadeOut(narration))

        # Scene 5: Substitution
        substitution = Text("= 80(1 - 20/80)^3", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Substitute the given values into the formula", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(substitution), Write(narration))
        self.wait(2)
        self.play(FadeOut(substitution), FadeOut(narration))

        # Scene 6: Calculation
        calculation = Text("= 80(3/4)^3 = 80 * 27/64 = 2160/64 = 33.75 litres", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Calculate the amount of milk left", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation), Write(narration))
        self.wait(2)
        self.play(FadeOut(calculation), FadeOut(narration))

        # Scene 7: Verification
        verification = Text("Step-by-Step Method: After 1st replacement: 60 litres, After 2nd replacement: 45 litres, After 3rd replacement: 33.75 litres", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Verify the result using the step-by-step method", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(verification), Write(narration))
        self.wait(2)
        self.play(FadeOut(verification), FadeOut(narration))

        # Scene 8: Final Answer
        final_answer = Text("Milk remaining = 33.75 litres", font_size=20, color=GREEN).to_edge(UP, buff=0.3)
        surrounding_rectangle = SurroundingRectangle(final_answer, color=GREEN, buff=0.2)
        narration = Text("The final answer is", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(final_answer), Write(narration))
        self.play(Create(surrounding_rectangle))
        self.wait(2)
        self.play(FadeOut(final_answer), FadeOut(surrounding_rectangle), FadeOut(narration))

        # Scene 9: Common Mistakes
        common_mistakes = Text("Common mistakes: not using the correct formula, not substituting the values correctly", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Be aware of common mistakes", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(common_mistakes), Write(narration))
        self.wait(2)
        self.play(FadeOut(common_mistakes), FadeOut(narration))

        # Scene 10: Quick Tip
        quick_tip = Text("Always use the correct formula and substitute the values carefully", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Quick tip", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(quick_tip), Write(narration))
        self.wait(2)
        self.play(FadeOut(quick_tip), FadeOut(narration))