from manim import *

class MyScene(Scene):
    def construct(self):
        # ── ACT 1: STORY SCENE ──
        flowerbed1 = Rectangle(width=1, height=0.5, color=BLUE, fill_opacity=0.8).shift(LEFT * 2)
        flowerbed2 = Rectangle(width=1, height=0.5, color=BLUE, fill_opacity=0.8).shift(RIGHT * 2)
        seed1 = Circle(radius=0.1, color=WHITE, fill_opacity=1).next_to(flowerbed1, DOWN, buff=-0.1)
        seed2 = Circle(radius=0.1, color=WHITE, fill_opacity=1).next_to(flowerbed2, DOWN, buff=-0.1)
        label1 = Text("x - 2", font_size=20, color=BLUE).next_to(flowerbed1, UP)
        label2 = Text("x - 3", font_size=20, color=BLUE).next_to(flowerbed2, UP)

        narration1 = Text("Imagine two flowerbeds that need the same amount of water to grow.", font_size=20, color=YELLOW)
        narration1.to_edge(DOWN, buff=0.4)

        self.play(FadeIn(flowerbed1), FadeIn(flowerbed2), FadeIn(seed1), FadeIn(seed2), FadeIn(label1), FadeIn(label2), FadeIn(narration1))
        self.wait(3)

        # ── ACT 2: INSIGHT SCENE ──
        self.play(FadeOut(narration1))
        water_level = Line(start=LEFT * 6.5, end=RIGHT * 6.5, color=BLUE).shift(DOWN * 0.5)
        flower1 = Circle(radius=0.2, color=GREEN, fill_opacity=1).next_to(flowerbed1, DOWN, buff=-0.1)
        flower2 = Circle(radius=0.2, color=GREEN, fill_opacity=1).next_to(flowerbed2, DOWN, buff=-0.1)

        equation = Text("x² - 5x + 6 = 0", font_size=24, color=WHITE)
        equation.move_to(ORIGIN + UP * 1.5)

        narration2 = Text("Just like the flowers need the right amount of water, the equation needs the right values to be true.", font_size=20, color=YELLOW)
        narration2.to_edge(DOWN, buff=0.4)

        self.play(Create(water_level), FadeIn(flower1), FadeIn(flower2), FadeIn(equation), FadeIn(narration2))
        self.wait(2)

        # ── ACT 3: MATH SCENE ──
        story_group = VGroup(flowerbed1, flowerbed2, seed1, seed2, label1, label2, water_level, flower1, flower2, equation, narration2)
        self.play(FadeOut(story_group))

        narration3 = Text("Now you can see a quadratic equation in the form of ax² + bx + c = 0. Your task is to solve for x.", font_size=20, color=YELLOW)
        narration3.to_edge(DOWN, buff=0.4)

        equation = Text("x² - 5x + 6 = 0", font_size=28, color=WHITE)
        equation.move_to(ORIGIN)

        self.play(FadeIn(equation), FadeIn(narration3))
        self.wait(1)

        self.play(FadeOut(narration3))
        narration4 = Text("To solve this equation, we first try to factor it. Notice how x² - 5x + 6 can be factored into (x - 2)(x - 3) = 0.", font_size=20, color=YELLOW)
        narration4.to_edge(DOWN, buff=0.4)

        factored_equation = Text("(x - 2)(x - 3) = 0", font_size=28, color=YELLOW)
        factored_equation.move_to(ORIGIN + DOWN * 0.5)

        self.play(FadeIn(factored_equation), FadeIn(narration4))
        self.wait(1)

        self.play(FadeOut(narration4))
        narration5 = Text("Now, we set each factor equal to zero to find the values of x. This gives us two equations: x - 2 = 0 and x - 3 = 0.", font_size=20, color=YELLOW)
        narration5.to_edge(DOWN, buff=0.4)

        equation1 = Text("x - 2 = 0", font_size=24, color=BLUE)
        equation1.move_to(ORIGIN + DOWN * 1)
        equation2 = Text("x - 3 = 0", font_size=24, color=BLUE)
        equation2.move_to(ORIGIN + DOWN * 1.5)

        self.play(FadeIn(equation1), FadeIn(equation2), FadeIn(narration5))
        self.wait(1)

        self.play(FadeOut(narration5))
        narration6 = Text("Solving these equations for x gives us x = 2 and x = 3. These are the solutions to the quadratic equation.", font_size=20, color=YELLOW)
        narration6.to_edge(DOWN, buff=0.4)

        solution1 = Text("x = 2", font_size=24, color=GREEN)
        solution1.move_to(ORIGIN + DOWN * 2)
        solution2 = Text("x = 3", font_size=24, color=GREEN)
        solution2.move_to(ORIGIN + DOWN * 2.5)

        self.play(FadeIn(solution1), FadeIn(solution2), FadeIn(narration6))
        self.wait(1)

        self.play(FadeOut(narration6))
        narration7 = Text("Remember, when factoring, it's easy to miss a negative sign. Always double-check your work.", font_size=20, color=YELLOW)
        narration7.to_edge(DOWN, buff=0.4)

        self.play(FadeIn(narration7))
        self.wait(1)

        self.play(FadeOut(narration7))
        narration8 = Text("So, the key takeaway is that by factoring the quadratic equation x² - 5x + 6 = 0, we find the solutions x = 2 and x = 3.", font_size=20, color=YELLOW)
        narration8.to_edge(DOWN, buff=0.4)

        self.play(FadeIn(narration8))
        self.wait(1)

        final_box1 = SurroundingRectangle(solution1, color=GREEN, buff=0.2)
        final_box2 = SurroundingRectangle(solution2, color=GREEN, buff=0.2)

        self.play(Create(final_box1), Create(final_box2))
        self.wait(3)