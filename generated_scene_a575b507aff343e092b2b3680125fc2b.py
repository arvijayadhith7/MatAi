from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        title = Text("Milk Remaining After Removal and Replacement", font_size=24, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("You have a vessel with 60 litres of milk. Now, you need to find out how much milk remains after a series of removal and replacement operations with water.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(title), Write(narration))
        self.wait(3)

        # Scene 2: Given Data
        if self.mobjects: self.play(*[FadeOut(m) for m in self.mobjects])
        given_data = Text("Initial amount of milk = 60 litres, Ratio of milk remaining after each operation = 40/60 or 2/3", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Given data for the problem", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(given_data), Write(narration))
        self.wait(2)

        # Scene 3: Find
        if self.mobjects: self.play(*[FadeOut(m) for m in self.mobjects])
        find = Text("Find the amount of milk remaining after 3 removal and replacement operations", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("We need to find the amount of milk remaining after 3 operations", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(find), Write(narration))
        self.wait(2)

        # Scene 4: Formula
        if self.mobjects: self.play(*[FadeOut(m) for m in self.mobjects])
        formula = Text("Milk remaining after each operation = (Initial amount of milk) * (Ratio of milk remaining)^Number of operations", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("The formula to calculate the milk remaining after each operation", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(formula), Write(narration))
        self.wait(2)

        # Scene 5: Substitution
        if self.mobjects: self.play(*[FadeOut(m) for m in self.mobjects])
        substitution = Text("Milk remaining after 3 operations = 60 * (2/3)^3", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Substitute the given values into the formula", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(substitution), Write(narration))
        self.wait(2)

        # Scene 6: Calculation
        if self.mobjects: self.play(*[FadeOut(m) for m in self.mobjects])
        calculation = Text("Calculate the remaining milk after each replacement", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        step1 = Text("40 * (2/3)^2 = 17.78", font_size=20, color=YELLOW).to_edge(UP, buff=0.7)
        narration = Text("Calculate the remaining milk after each replacement", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation), Write(step1), Write(narration))
        self.wait(2)

        # Scene 7: Verification
        if self.mobjects: self.play(*[FadeOut(m) for m in self.mobjects])
        verification = Text("Verify the calculation", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Verify the calculation to ensure accuracy", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(verification), Write(narration))
        self.wait(2)

        # Scene 8: Final Answer
        if self.mobjects: self.play(*[FadeOut(m) for m in self.mobjects])
        final_answer = Text("17.78", font_size=24, color=GREEN).to_edge(UP, buff=0.3)
        rectangle = SurroundingRectangle(final_answer, color=GREEN, buff=0.2)
        narration = Text("The final answer is 17.78 litres", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(final_answer), Create(rectangle), Write(narration))
        self.wait(2)

        # Scene 9: Common Mistakes
        if self.mobjects: self.play(*[FadeOut(m) for m in self.mobjects])
        common_mistakes = Text("A common mistake is not considering the ratio of milk to water during each removal and replacement operation", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Be aware of common mistakes when solving this type of problem", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(common_mistakes), Write(narration))
        self.wait(2)

        # Scene 10: Quick Tip
        if self.mobjects: self.play(*[FadeOut(m) for m in self.mobjects])
        quick_tip = Text("Remember to consider the ratio of milk to water during each operation to avoid common mistakes", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("A quick tip to keep in mind when solving this type of problem", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(quick_tip), Write(narration))
        self.wait(2)