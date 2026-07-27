# MAT AI Hugging Face Dataset

This repository contains the dataset schemas and generation scripts for MAT AI.
The dataset supports training models across a decoupled pipeline:

1. **Instruction Model**: Question -> Scene Spec (Intermediate Representation)
2. **Code Generation Model**: Scene Spec -> Manim Code

## Pipeline Schema

The dataset uses a complex multi-stage JSON schema encompassing:
1. Mathematical Problem Analysis
2. Pedagogical Teaching Plan
3. Scene-by-Scene Storyboard
4. **Intermediate Representation (Scene Spec)**
5. **Target Python Manim Code**

See the `/schemas/` folder for strict JSON-Schema definitions.

## Scene Spec Taxonomy
Controlled labels for intermediate visual translation:
- `equation_balance`
- `moving_train`
- `unit_circle`
- `sine_wave`
- `cosine_wave`
- `graph_plot`
- `factorization`
- `money_stack`
- `ratio_bars`
- `probability_tree`
- `number_line`
- `circle_geometry`
- `triangle_geometry`
- `dynamic_area`
- `quadratic_curve`
