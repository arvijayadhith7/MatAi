from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Problem
        title = Text("Speed, Distance & Time", font_size=36, color=BLUE)
        title.to_edge(UP, buff=0.3)
        problem = Text("A train travels 240 meters in 16 seconds. What is its speed?", font_size=24, color=YELLOW)
        problem.next_to(title, DOWN, buff=0.5)
        narration1 = Text("A train is traveling at an unknown speed...", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(title), FadeIn(problem), FadeIn(narration1))
        self.wait(2)
        self.play(FadeOut(title), FadeOut(problem), FadeOut(narration1))

        # Scene 2: Given Values
        given_values = Text("Distance = 240m, Time = 16s", font_size=24, color=YELLOW)
        given_values.move_to(ORIGIN)
        narration2 = Text("We know the distance traveled and the time taken...", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(given_values), FadeIn(narration2))
        self.wait(2)
        self.play(FadeOut(given_values), FadeOut(narration2))

        # Scene 3: Formula
        formula = Text("Speed = Distance ÷ Time", font_size=28, color=WHITE)
        formula.move_to(ORIGIN)
        narration3 = Text("To find the speed, we use the formula: Speed = Distance ÷ Time", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(formula), FadeIn(narration3))
        self.wait(2)
        self.play(FadeOut(formula), FadeOut(narration3))

        # Scene 4: Substitution
        substitution = Text("Speed = 240 ÷ 16", font_size=28, color=YELLOW)
        substitution.move_to(ORIGIN)
        narration4 = Text("Now, we substitute the given values into the formula...", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(substitution), FadeIn(narration4))
        self.wait(2)
        self.play(FadeOut(substitution), FadeOut(narration4))

        # Scene 5: Calculation
        calculation1 = Text("240 ÷ 16 = ?", font_size=28, color=YELLOW)
        calculation1.move_to(ORIGIN)
        narration5 = Text("Now, let's perform the calculation...", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(calculation1), FadeIn(narration5))
        self.wait(1)
        calculation2 = Text("240 ÷ 16 = 15", font_size=28, color=YELLOW)
        calculation2.move_to(ORIGIN)
        self.play(Transform(calculation1, calculation2))
        self.wait(2)
        self.play(FadeOut(calculation1), FadeOut(narration5))

        # Scene 6: Verification
        verification = Text("Speed = 15 m/s", font_size=28, color=YELLOW)
        verification.move_to(ORIGIN)
        narration6 = Text("So, the speed of the train is 15 meters per second...", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(verification), FadeIn(narration6))
        self.wait(2)
        self.play(FadeOut(verification), FadeOut(narration6))

        # Scene 7: Final Answer
        final_answer = Text("15 m/s", font_size=32, color=GREEN)
        final_answer.move_to(ORIGIN)
        final_box = SurroundingRectangle(final_answer, color=GREEN, buff=0.2)
        narration7 = Text("The final answer is 15 meters per second...", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(final_answer), Create(final_box), FadeIn(narration7))
        self.wait(3)
        self.play(FadeOut(final_answer), FadeOut(final_box), FadeOut(narration7))

        # Scene 8: Summary
        summary = Text("To find speed, we divide distance by time.", font_size=24, color=YELLOW)
        summary.move_to(ORIGIN)
        narration8 = Text("In summary, to find the speed of an object, we divide the distance traveled by the time taken...", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(summary), FadeIn(narration8))
        self.wait(3)