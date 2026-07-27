from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        title = Text("Mixture Problems", font_size=24, color=YELLOW).to_edge(UP, buff=0.3)
        question = Text("Find the fraction of milk left after 2 replacements", font_size=20, color=YELLOW).next_to(title, DOWN, buff=0.5)
        narration = Text("Milk vessel initially.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(title), Write(question), Write(narration))
        self.wait(2)
        self.play(FadeOut(question), FadeOut(narration))

        # Scene 2: Given Data
        given_data = Text("Initial mixture = 10 liters, Replacement volume = 2 liters, Initial milk fraction = 0.8", font_size=20, color=YELLOW)
        given_data.next_to(title, DOWN, buff=0.5)
        narration = Text("Given data for the problem.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(given_data), Write(narration))
        self.wait(2)
        self.play(FadeOut(given_data), FadeOut(narration))

        # Scene 3: Find
        find = Text("Find the fraction of milk left after 2 replacements", font_size=20, color=YELLOW).next_to(title, DOWN, buff=0.5)
        narration = Text("We need to find the fraction of milk left after 2 replacements.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(find), Write(narration))
        self.wait(2)
        self.play(FadeOut(find), FadeOut(narration))

        # Scene 4: Formula
        formula = Text("Fraction left = (Initial fraction) * ((Initial volume - Replacement volume) / Initial volume)^Number of replacements", font_size=20, color=YELLOW)
        formula.next_to(title, DOWN, buff=0.5)
        narration = Text("The formula to calculate the fraction of milk left.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(formula), Write(narration))
        self.wait(2)
        self.play(FadeOut(formula), FadeOut(narration))

        # Scene 5: Substitution
        substitution = Text("Fraction left = (0.8) * ((10 - 2) / 10)^2", font_size=20, color=YELLOW).next_to(title, DOWN, buff=0.5)
        narration = Text("Substitute the given values into the formula.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(substitution), Write(narration))
        self.wait(2)
        self.play(FadeOut(substitution), FadeOut(narration))

        # Scene 6: Calculation
        calculation = Text("Fraction left = (0.8) * ((8) / 10)^2", font_size=20, color=YELLOW).next_to(title, DOWN, buff=0.5)
        narration = Text("Calculate the fraction of milk left.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation), Write(narration))
        self.wait(1)
        self.play(FadeOut(calculation), FadeOut(narration))

        calculation = Text("Fraction left = (0.8) * (0.8)^2", font_size=20, color=YELLOW).next_to(title, DOWN, buff=0.5)
        narration = Text("Continue calculating the fraction of milk left.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation), Write(narration))
        self.wait(1)
        self.play(FadeOut(calculation), FadeOut(narration))

        calculation = Text("Fraction left = (0.8) * 0.64", font_size=20, color=YELLOW).next_to(title, DOWN, buff=0.5)
        narration = Text("Continue calculating the fraction of milk left.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation), Write(narration))
        self.wait(1)
        self.play(FadeOut(calculation), FadeOut(narration))

        calculation = Text("Fraction left = 0.512", font_size=20, color=YELLOW).next_to(title, DOWN, buff=0.5)
        narration = Text("The final calculation of the fraction of milk left.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation), Write(narration))
        self.wait(2)
        self.play(FadeOut(calculation), FadeOut(narration))

        # Scene 7: Verification
        verification = Text("Verify the calculation.", font_size=20, color=YELLOW).next_to(title, DOWN, buff=0.5)
        narration = Text("Verify the calculation to ensure accuracy.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(verification), Write(narration))
        self.wait(2)
        self.play(FadeOut(verification), FadeOut(narration))

        # Scene 8: Final Answer
        final_answer = Text("0.512", font_size=24, color=GREEN).next_to(title, DOWN, buff=0.5)
        surround = SurroundingRectangle(final_answer, color=GREEN, buff=0.2)
        narration = Text("The final answer is 0.512.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(final_answer), Write(narration), Create(surround))
        self.wait(2)
        self.play(FadeOut(final_answer), FadeOut(surround), FadeOut(narration))

        # Scene 9: Common Mistakes
        common_mistakes = Text("Forgetting to account for the initial fraction of milk in subsequent replacements.", font_size=20, color=YELLOW).next_to(title, DOWN, buff=0.5)
        narration = Text("A common mistake to watch out for.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(common_mistakes), Write(narration))
        self.wait(2)
        self.play(FadeOut(common_mistakes), FadeOut(narration))

        # Scene 10: Quick Tip
        quick_tip = Text("Always calculate the fraction of the substance left after each replacement.", font_size=20, color=YELLOW).next_to(title, DOWN, buff=0.5)
        narration = Text("A quick tip to keep in mind.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(quick_tip), Write(narration))
        self.wait(2)
        self.play(FadeOut(quick_tip), FadeOut(narration), FadeOut(title))