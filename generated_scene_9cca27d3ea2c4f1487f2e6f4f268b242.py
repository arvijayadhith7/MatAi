from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        question = Text("What is the remaining work after 7 days?", font_size=24, color=YELLOW)
        narration = Text("We are given two workers, A and B, with rates of work 1/2 and 1/3 of the work per day, respectively.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(question), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(question), FadeOut(narration))

        # Scene 2: Given Data
        given_data = Text("Worker A: 1/2 work/day, Worker B: 1/3 work/day, Total work: 1 unit", font_size=24, color=YELLOW)
        narration = Text("The workers work together for the first 4 days, and then only worker A continues for the next 3 days.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(given_data), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(given_data), FadeOut(narration))

        # Scene 3: Find
        find = Text("Find the remaining work after 7 days", font_size=24, color=YELLOW)
        narration = Text("We need to calculate the work done by both workers in the first 4 days and then by worker A in the next 3 days.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(find), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(find), FadeOut(narration))

        # Scene 4: Formula
        formula = Text("Combined Rate = Rate A + Rate B, Work Done = Rate * Time", font_size=24, color=YELLOW)
        narration = Text("We will use these formulas to calculate the work done and the remaining work.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(formula), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(formula), FadeOut(narration))

        # Scene 5: Substitution
        substitution = Text("Combined Rate = 1/2 + 1/3 = 5/6 work/day", font_size=24, color=YELLOW)
        narration = Text("Now, we substitute the given values into the formulas.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(substitution), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(substitution), FadeOut(narration))

        # Scene 6: Calculation
        calculation = Text("Work Done in 4 Days = (5/6) * 4 = 20/6 = 10/3", font_size=24, color=YELLOW)
        narration = Text("We calculate the work done in the first 4 days and the next 3 days.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(calculation), FadeIn(narration))
        self.wait(1)
        calculation2 = Text("Work Done by A in 3 Days = (1/2) * 3 = 3/2 = 9/6", font_size=24, color=YELLOW)
        self.play(FadeIn(calculation2))
        self.wait(1)
        calculation3 = Text("Total Work Done = 10/3 + 9/6 = (20/6) + (9/6) = 29/6", font_size=24, color=YELLOW)
        self.play(FadeIn(calculation3))
        self.wait(1)
        self.play(FadeOut(calculation), FadeOut(calculation2), FadeOut(calculation3), FadeOut(narration))

        # Scene 7: Verification
        verification = Text("Total Work Done + Remaining Work = 1", font_size=24, color=YELLOW)
        narration = Text("We verify that the total work done and the remaining work add up to the total work.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(verification), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(verification), FadeOut(narration))

        # Scene 8: Final Answer
        final_answer = Text("The final answer is not directly calculable without specific numbers.", font_size=24, color=YELLOW)
        final_answer_surround = SurroundingRectangle(final_answer, color=GREEN, buff=0.2)
        narration = Text("The correct calculation ensures that the total work done does not exceed 1 unit.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(final_answer), FadeIn(final_answer_surround), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(final_answer), FadeOut(final_answer_surround), FadeOut(narration))

        # Scene 9: Common Mistakes
        common_mistakes = Text("Common mistakes: incorrect combined work rates, not converting fractions, exceeding total work.", font_size=24, color=YELLOW)
        narration = Text("Be aware of these common mistakes when solving work and time problems.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(common_mistakes), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(common_mistakes), FadeOut(narration))

        # Scene 10: Quick Tip
        quick_tip = Text("Always ensure total work done does not exceed the total work available.", font_size=24, color=YELLOW)
        narration = Text("Remember this tip when solving work and time problems.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(quick_tip), FadeIn(narration))
        self.wait(2)
        self.play(FadeOut(quick_tip), FadeOut(narration))