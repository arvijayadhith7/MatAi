from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        narration = Text("Milk vessel initially.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        vessel = Rectangle(width=3, height=3, color=BLUE).move_to(DOWN * 0.5)
        milk = Rectangle(width=3, height=3, color=WHITE, fill_opacity=0.5).move_to(vessel)
        text = Text("60 litres milk", font_size=20, color=YELLOW).next_to(vessel, UP)
        self.play(FadeIn(vessel), FadeIn(milk), FadeIn(text), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(narration), FadeOut(vessel), FadeOut(milk), FadeOut(text))

        # Scene 2: Given Data
        narration = Text("Given data: 60 litres milk, 20 litres removed and water added.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        vessel = Rectangle(width=3, height=3, color=BLUE).move_to(DOWN * 0.5)
        milk = Rectangle(width=3, height=3, color=WHITE, fill_opacity=0.5).move_to(vessel)
        text = Text("60 litres milk", font_size=20, color=YELLOW).next_to(vessel, UP)
        text2 = Text("20 litres removed", font_size=20, color=YELLOW).next_to(text, DOWN)
        self.play(FadeIn(vessel), FadeIn(milk), FadeIn(text), FadeIn(text2), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(narration), FadeOut(vessel), FadeOut(milk), FadeOut(text), FadeOut(text2))

        # Scene 3: Find
        narration = Text("Find the remaining milk after each replacement.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        vessel = Rectangle(width=3, height=3, color=BLUE).move_to(DOWN * 0.5)
        milk = Rectangle(width=3, height=3, color=WHITE, fill_opacity=0.5).move_to(vessel)
        text = Text("Remaining milk?", font_size=20, color=YELLOW).next_to(vessel, UP)
        self.play(FadeIn(vessel), FadeIn(milk), FadeIn(text), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(narration), FadeOut(vessel), FadeOut(milk), FadeOut(text))

        # Scene 4: Formula
        narration = Text("Formula: A = (n-1/n)^p", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        formula = Text("A = (n-1/n)^p", font_size=20, color=WHITE).move_to(ORIGIN)
        self.play(FadeIn(formula), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(narration), FadeOut(formula))

        # Scene 5: Substitution
        narration = Text("Substitute values: n = 10, p = 3", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        substitution = Text("(9/10)^3", font_size=20, color=WHITE).move_to(ORIGIN)
        self.play(FadeIn(substitution), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(narration), FadeOut(substitution))

        # Scene 6: Calculation
        narration = Text("Calculate the remaining milk after each replacement.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        step1 = Text("(9/10) of milk left", font_size=20, color=WHITE).move_to(UP * 1.5)
        step2 = Text("(9/10) * (9/10) = 81/100 of milk left", font_size=20, color=WHITE).move_to(ORIGIN)
        step3 = Text("(81/100) * (9/10) = 729/1000 of milk left", font_size=20, color=WHITE).move_to(DOWN * 1.5)
        self.play(FadeIn(step1), FadeIn(narration))
        self.wait(1)
        self.play(FadeIn(step2))
        self.wait(1)
        self.play(FadeIn(step3))
        self.wait(2)
        self.play(FadeOut(narration), FadeOut(step1), FadeOut(step2), FadeOut(step3))

        # Scene 7: Verification
        narration = Text("Verify the answer.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        verification = Text("729/1000", font_size=20, color=WHITE).move_to(ORIGIN)
        self.play(FadeIn(verification), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(narration), FadeOut(verification))

        # Scene 8: Final Answer
        narration = Text("The final answer is:", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        answer = Text("729/1000", font_size=20, color=GREEN).move_to(ORIGIN)
        surround = SurroundingRectangle(answer, color=GREEN, buff=0.2)
        self.play(FadeIn(answer), FadeIn(surround), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(narration), FadeOut(answer), FadeOut(surround))

        # Scene 9: Common Mistakes
        narration = Text("Common mistake: 1/10 + 1/10 + 1/10 = 3/10", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        mistake = Text("1/10 + 1/10 + 1/10 = 3/10", font_size=20, color=RED).move_to(ORIGIN)
        self.play(FadeIn(mistake), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(narration), FadeOut(mistake))

        # Scene 10: Quick Tip
        narration = Text("Remember to account for the decreasing amount of milk after each replacement.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(narration))
        self.wait(2)