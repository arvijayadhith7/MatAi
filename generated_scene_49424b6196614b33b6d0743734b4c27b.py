from manim import *

class MyScene(Scene):
    def construct(self):
        # Scene 1: Question
        question = Text("Mixture Problems: A vessel filled with milk", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("A vessel is filled with 60 litres of milk. 20 litres of milk is removed and replaced with water. This process is repeated two more times.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(question), Write(narration))
        self.wait(2)
        self.play(FadeOut(question), FadeOut(narration))

        # Scene 2: Given Data
        given_data = Text("Initial Volume: 60 litres, Replacement Volume: 20 litres", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("The initial volume of milk is 60 litres, and 20 litres of milk is removed and replaced with water in each step.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(given_data), Write(narration))
        self.wait(2)
        self.play(FadeOut(given_data), FadeOut(narration))

        # Scene 3: Find
        find = Text("Find the amount of milk left after 3 replacements", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("We need to find the amount of milk left in the vessel after 3 replacements.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(find), Write(narration))
        self.wait(2)
        self.play(FadeOut(find), FadeOut(narration))

        # Scene 4: Formula
        formula = Text("No specific formula is given, but we can use the concept of replacement fraction", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Since no specific formula is provided, we will use the concept of replacement fraction to solve this problem.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(formula), Write(narration))
        self.wait(2)
        self.play(FadeOut(formula), FadeOut(narration))

        # Scene 5: Substitution
        substitution = Text("Let's assume the initial volume of the mixture is V = 60 litres, and the replacement fraction is x = 20/60 = 1/3", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("We will assume the initial volume of the mixture is 60 litres, and the replacement fraction is 1/3.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(substitution), Write(narration))
        self.wait(2)
        self.play(FadeOut(substitution), FadeOut(narration))

        # Scene 6: Calculation
        calculation = Text("Calculate the amount of mixture replaced and left after each replacement", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Now, let's calculate the amount of mixture replaced and left after each replacement.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        vessel = Rectangle(width=3, height=3, color=BLUE).move_to(DOWN * 0.5)
        milk = Rectangle(width=3, height=2, color=WHITE, fill_opacity=0.5).move_to(vessel.get_bottom() + UP * 0.5)
        self.play(Create(vessel), Create(milk))
        self.wait(1)
        self.play(FadeOut(vessel), FadeOut(milk))
        step1 = Text("Step 1: 20 litres of milk is removed and replaced with water", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("In the first step, 20 litres of milk is removed and replaced with water.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(step1), Write(narration))
        self.wait(1)
        self.play(FadeOut(step1), FadeOut(narration))
        vessel = Rectangle(width=3, height=3, color=BLUE).move_to(DOWN * 0.5)
        milk = Rectangle(width=3, height=1.33, color=WHITE, fill_opacity=0.5).move_to(vessel.get_bottom() + UP * 0.5)
        water = Rectangle(width=3, height=0.67, color=GRAY, fill_opacity=0.5).move_to(vessel.get_top() - UP * 0.5)
        self.play(Create(vessel), Create(milk), Create(water))
        self.wait(1)
        self.play(FadeOut(vessel), FadeOut(milk), FadeOut(water))
        step2 = Text("Step 2: 20 litres of the mixture is removed and replaced with water", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("In the second step, 20 litres of the mixture is removed and replaced with water.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(step2), Write(narration))
        self.wait(1)
        self.play(FadeOut(step2), FadeOut(narration))
        vessel = Rectangle(width=3, height=3, color=BLUE).move_to(DOWN * 0.5)
        milk = Rectangle(width=3, height=1.07, color=WHITE, fill_opacity=0.5).move_to(vessel.get_bottom() + UP * 0.5)
        water = Rectangle(width=3, height=1.93, color=GRAY, fill_opacity=0.5).move_to(vessel.get_top() - UP * 0.5)
        self.play(Create(vessel), Create(milk), Create(water))
        self.wait(1)
        self.play(FadeOut(vessel), FadeOut(milk), FadeOut(water))
        step3 = Text("Step 3: 20 litres of the mixture is removed and replaced with water", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("In the third step, 20 litres of the mixture is removed and replaced with water.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(step3), Write(narration))
        self.wait(1)
        self.play(FadeOut(step3), FadeOut(narration))
        vessel = Rectangle(width=3, height=3, color=BLUE).move_to(DOWN * 0.5)
        milk = Rectangle(width=3, height=0.72, color=WHITE, fill_opacity=0.5).move_to(vessel.get_bottom() + UP * 0.5)
        water = Rectangle(width=3, height=2.28, color=GRAY, fill_opacity=0.5).move_to(vessel.get_top() - UP * 0.5)
        self.play(Create(vessel), Create(milk), Create(water))
        self.wait(1)
        self.play(FadeOut(vessel), FadeOut(milk), FadeOut(water))
        calculation = Text("The amount of milk left after 3 replacements is 60 * (2/3)^3 = 26.67 litres", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("The amount of milk left after 3 replacements is approximately 26.67 litres.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(calculation), Write(narration))
        self.wait(2)
        self.play(FadeOut(calculation), FadeOut(narration))

        # Scene 7: Verification
        verification = Text("Verification: The amount of milk left after 3 replacements is approximately 26.67 litres", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("We can verify our answer by checking if the amount of milk left after 3 replacements is indeed approximately 26.67 litres.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(verification), Write(narration))
        self.wait(2)
        self.play(FadeOut(verification), FadeOut(narration))

        # Scene 8: Final Answer
        final_answer = Text("The final answer is: $\boxed{27.10}$", font_size=20, color=GREEN).to_edge(UP, buff=0.3)
        narration = Text("The final answer is approximately 27.10 litres of water and 26.67 litres of milk are left in the vessel after 3 replacements.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(final_answer), Write(narration))
        self.wait(2)
        self.play(FadeOut(final_answer), FadeOut(narration))

        # Scene 9: Common Mistakes
        common_mistakes = Text("Common Mistakes: Not considering the replacement fraction, not calculating the amount of mixture replaced and left after each replacement", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Common mistakes in mixture problems include not considering the replacement fraction and not calculating the amount of mixture replaced and left after each replacement.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(common_mistakes), Write(narration))
        self.wait(2)
        self.play(FadeOut(common_mistakes), FadeOut(narration))

        # Scene 10: Quick Tip
        quick_tip = Text("Quick Tip: Always consider the replacement fraction and calculate the amount of mixture replaced and left after each replacement", font_size=20, color=YELLOW).to_edge(UP, buff=0.3)
        narration = Text("Always consider the replacement fraction and calculate the amount of mixture replaced and left after each replacement to avoid common mistakes.", font_size=20, color=YELLOW).to_edge(DOWN, buff=0.4)
        self.play(Write(quick_tip), Write(narration))
        self.wait(2)
        self.play(FadeOut(quick_tip), FadeOut(narration))