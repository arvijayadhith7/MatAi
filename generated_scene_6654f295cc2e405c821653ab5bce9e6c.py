from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        title = Text("Milk Remaining After Removal and Replacement", font_size=24, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("You have a vessel with 60 litres of milk. The problem asks you to find the amount of milk remaining after a series of removal and replacement operations with water.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(title), Write(narration))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])

        # Scene 2: Given Data
        given_data = Text("Initial amount of milk = 60 litres, Ratio of milk remaining after each operation = 40/60", font_size=24, color=YELLOW)
        narration = Text("The initial amount of milk is 60 litres and the ratio of milk remaining after each operation is 40/60.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(given_data), Write(narration))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

        # Scene 3: Find
        find = Text("Find the amount of milk remaining after 3 removal and replacement operations", font_size=24, color=YELLOW)
        narration = Text("We need to find the amount of milk remaining after 3 removal and replacement operations.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(find), Write(narration))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

        # Scene 4: Formula
        formula = Text("Milk remaining = Initial amount * (40/60)^n, where n is the number of operations", font_size=24, color=YELLOW)
        narration = Text("The formula to calculate the milk remaining is the initial amount multiplied by the ratio of milk remaining raised to the power of the number of operations.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(formula), Write(narration))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

        # Scene 5: Substitution
        substitution = Text("Milk remaining = 60 * (40/60)^3", font_size=24, color=YELLOW)
        narration = Text("Substituting the given values into the formula, we get milk remaining equals 60 multiplied by the ratio of milk remaining raised to the power of 3.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(substitution), Write(narration))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

        # Scene 6: Calculation
        calculation1 = Text("Milk remaining = 60 * (40/60) = 40", font_size=24, color=YELLOW)
        narration = Text("After the first removal and replacement, the amount of milk remaining is calculated as 60 litres multiplied by the fraction of milk remaining, which is 40/60. This gives us 40 litres of milk.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation1), Write(narration))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

        calculation2 = Text("Milk remaining = 40 * (40/60) = 26.67", font_size=24, color=YELLOW)
        narration = Text("After the second removal and replacement, the amount of milk remaining is calculated as 40 litres multiplied by the fraction of milk remaining, which is 40/60. This gives us approximately 26.67 litres of milk.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation2), Write(narration))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

        calculation3 = Text("Milk remaining = 26.67 * (40/60) = 17.78", font_size=24, color=YELLOW)
        narration = Text("After the third removal and replacement, the amount of milk remaining is calculated as 26.67 litres multiplied by the fraction of milk remaining, which is 40/60. This gives us approximately 17.78 litres of milk.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation3), Write(narration))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

        # Scene 7: Verification
        verification = Text("Verifying the calculations, we get the same result.", font_size=24, color=YELLOW)
        narration = Text("Verifying the calculations, we get the same result, which is approximately 17.78 litres of milk.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(verification), Write(narration))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

        # Scene 8: Final Answer
        final_answer = Text("17.78", font_size=24, color=GREEN)
        rectangle = SurroundingRectangle(final_answer, color=GREEN, buff=0.2)
        narration = Text("The final answer is approximately 17.78 litres of milk.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(final_answer), Write(rectangle), Write(narration))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

        # Scene 9: Common Mistakes
        common_mistakes = Text("A common mistake to watch out for is not using the correct fraction when calculating the amount of milk remaining.", font_size=24, color=YELLOW)
        narration = Text("A common mistake to watch out for is not using the correct fraction when calculating the amount of milk remaining.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(common_mistakes), Write(narration))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])

        # Scene 10: Quick Tip
        quick_tip = Text("The key takeaway is that after three removal and replacement operations, the amount of milk remaining is approximately 17.78 litres. Make sure to use the correct fraction and follow the steps carefully to get the correct answer.", font_size=24, color=YELLOW)
        narration = Text("The key takeaway is that after three removal and replacement operations, the amount of milk remaining is approximately 17.78 litres. Make sure to use the correct fraction and follow the steps carefully to get the correct answer.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(quick_tip), Write(narration))
        self.wait(2)