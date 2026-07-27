from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        question = Text("What is the speed of the train?", font_size=24, color=BLUE)
        question.to_edge(UP, buff=0.3)
        narration1 = Text("We need to find the speed of the train...", font_size=20, color=YELLOW)
        narration1.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(question), FadeIn(narration1))
        self.wait(2)
        self.play(FadeOut(question), FadeOut(narration1))

        # Scene 2: Given Data
        given_data = Text("Distance = 180m, Time = 12s", font_size=24, color=BLUE)
        given_data.to_edge(UP, buff=0.3)
        narration2 = Text("We know the distance and time taken by the train...", font_size=20, color=YELLOW)
        narration2.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(given_data), FadeIn(narration2))
        self.wait(2)
        self.play(FadeOut(given_data), FadeOut(narration2))

        # Scene 3: Find
        find = Text("Find the speed of the train", font_size=24, color=BLUE)
        find.to_edge(UP, buff=0.3)
        narration3 = Text("We need to calculate the speed of the train...", font_size=20, color=YELLOW)
        narration3.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(find), FadeIn(narration3))
        self.wait(2)
        self.play(FadeOut(find), FadeOut(narration3))

        # Scene 4: Formula
        formula = Text("Speed = Distance ÷ Time", font_size=24, color=BLUE)
        formula.to_edge(UP, buff=0.3)
        narration4 = Text("We will use the formula: Speed = Distance ÷ Time...", font_size=20, color=YELLOW)
        narration4.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(formula), FadeIn(narration4))
        self.wait(2)
        self.play(FadeOut(formula), FadeOut(narration4))

        # Scene 5: Substitution
        substitution = Text("Speed = 180m ÷ 12s", font_size=24, color=BLUE)
        substitution.to_edge(UP, buff=0.3)
        narration5 = Text("Substitute the given values into the formula...", font_size=20, color=YELLOW)
        narration5.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(substitution), FadeIn(narration5))
        self.wait(2)
        self.play(FadeOut(substitution), FadeOut(narration5))

        # Scene 6: Calculation
        calculation = Text("Speed = 15 m/s", font_size=24, color=BLUE)
        calculation.to_edge(UP, buff=0.3)
        narration6 = Text("Now, let's calculate the speed...", font_size=20, color=YELLOW)
        narration6.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(calculation), FadeIn(narration6))
        self.wait(2)
        self.play(FadeOut(calculation), FadeOut(narration6))

        # Scene 7: Verification
        verification = Text("Verify the answer", font_size=24, color=BLUE)
        verification.to_edge(UP, buff=0.3)
        narration7 = Text("Let's verify our answer...", font_size=20, color=YELLOW)
        narration7.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(verification), FadeIn(narration7))
        self.wait(2)
        self.play(FadeOut(verification), FadeOut(narration7))

        # Scene 8: Final Answer
        final_answer = Text("15 m/s", font_size=32, color=GREEN)
        final_answer.to_edge(UP, buff=0.3)
        final_box = SurroundingRectangle(final_answer, color=GREEN, buff=0.2)
        narration8 = Text("The final answer is 15 m/s...", font_size=20, color=YELLOW)
        narration8.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(final_answer), Create(final_box), FadeIn(narration8))
        self.wait(3)
        self.play(FadeOut(final_answer), FadeOut(final_box), FadeOut(narration8))

        # Scene 9: Common Mistakes
        common_mistakes = Text("Common mistakes: incorrect units or calculation", font_size=24, color=BLUE)
        common_mistakes.to_edge(UP, buff=0.3)
        narration9 = Text("Be careful not to make common mistakes...", font_size=20, color=YELLOW)
        narration9.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(common_mistakes), FadeIn(narration9))
        self.wait(2)
        self.play(FadeOut(common_mistakes), FadeOut(narration9))

        # Scene 10: Quick Tip
        quick_tip = Text("Always check your units and calculations", font_size=24, color=BLUE)
        quick_tip.to_edge(UP, buff=0.3)
        narration10 = Text("Remember to always check your units and calculations...", font_size=20, color=YELLOW)
        narration10.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(quick_tip), FadeIn(narration10))
        self.wait(3)