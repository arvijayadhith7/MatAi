from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        question = Text("Mixture Problems: Find the remaining milk after 3 replacements.", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("We have a vessel with 60 litres of milk and we need to find the remaining milk after 3 replacements.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(question), Write(narration))
        self.wait(2)
        self.play(FadeOut(question), FadeOut(narration))

        # Scene 2: Given Data
        given_data = Text("Initial milk quantity: 60 litres, Replacement fraction: 1/3, Number of replacements: 3", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Given data for the problem.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(given_data), Write(narration))
        self.wait(2)
        self.play(FadeOut(given_data), FadeOut(narration))

        # Scene 3: Find
        find = Text("Find the remaining milk after 3 replacements.", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("We need to find the remaining milk after 3 replacements.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(find), Write(narration))
        self.wait(2)
        self.play(FadeOut(find), FadeOut(narration))

        # Scene 4: Formula
        formula = Text("Remaining Milk = Q(1−R/Q)^n", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("The formula to find the remaining milk.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(formula), Write(narration))
        self.wait(2)
        self.play(FadeOut(formula), FadeOut(narration))

        # Scene 5: Substitution
        substitution = Text("Q = 60 litres, R = 20 litres, n = 3", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Substitute the given values into the formula.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(substitution), Write(narration))
        self.wait(2)
        self.play(FadeOut(substitution), FadeOut(narration))

        # Scene 6: Calculation
        calculation = Text("Remaining Milk = 60 * (2/3)^3", font_size=20, color=GREEN).to_edge(UP, buff=0.3)
        narration = Text("Calculate the remaining milk.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation), Write(narration))
        self.wait(2)
        self.play(FadeOut(calculation), FadeOut(narration))

        # Scene 7: Verification
        verification = Text("Verify the calculation: 60 * (2/3)^3 = 160/9 litres", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Verify the calculation.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(verification), Write(narration))
        self.wait(2)
        self.play(FadeOut(verification), FadeOut(narration))

        # Scene 8: Final Answer
        final_answer = Text("160/9 litres", font_size=20, color=GREEN).to_edge(UP, buff=0.3)
        surrounding_rectangle = SurroundingRectangle(final_answer, color=GREEN, buff=0.2)
        narration = Text("The final answer is 160/9 litres.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(final_answer), Write(narration), Create(surrounding_rectangle))
        self.wait(2)
        self.play(FadeOut(final_answer), FadeOut(surrounding_rectangle), FadeOut(narration))

        # Scene 9: Common Mistakes
        common_mistakes = Text("Common mistakes: incorrect substitution, incorrect calculation", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Common mistakes to avoid.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(common_mistakes), Write(narration))
        self.wait(2)
        self.play(FadeOut(common_mistakes), FadeOut(narration))

        # Scene 10: Quick Tip
        quick_tip = Text("Always verify your calculations to ensure accuracy.", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("A quick tip to keep in mind.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(quick_tip), Write(narration))
        self.wait(2)
        self.play(FadeOut(quick_tip), FadeOut(narration))