import os
import json
import random
import uuid

from llm_client import NvidiaNimLLM
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()

PROMPT_SPEC = PromptTemplate.from_template("""You are MAT AI, the world's most advanced pedagogical AI for mathematics.
Your job is to solve a math problem and produce a highly detailed JSON structure that represents a complete teaching plan, storyboard, and Manim intermediate scene specification.

Follow this exact JSON structure (No markdown, no markdown formatting blocks, just raw JSON):

{{
  "id": "will_be_replaced",
  "question": "{question}",
  "topic": "{topic}",
  "difficulty": "Easy|Medium|Hard",
  "visualization": "<one_of_the_allowed_labels>",
  "storyboard": [
    {{
      "scene": 1,
      "type": "problem",
      "duration": 5
    }}
  ],
  "scene_spec": {{
    "scene_type": "<same_as_visualization>",
    "objects": [
      {{ "type": "equation", "value": "..." }}
    ],
    "animations": [
      {{ "action": "write", "target": "equation" }}
    ]
  }}
}}

Allowed Visualization / Scene Spec Labels:
equation_balance, moving_train, unit_circle, sine_wave, cosine_wave, graph_plot, factorization, money_stack, ratio_bars, probability_tree, number_line, circle_geometry, triangle_geometry, dynamic_area, quadratic_curve.

Question to process: {question}
""")

PROMPT_MANIM = PromptTemplate.from_template("""You are an expert Manim (Python) developer. 
Given the following intermediate `scene_spec`, generate the COMPLETE, ERROR-FREE Python Manim code for this scene.

Do NOT output any markdown blocks like ```python. Output ONLY the raw python text.
Include `from manim import *` at the top. Use standard ManimCE.
CRITICAL RULE: You MUST use `Tex` or `MathTex` (not `Text`) for any string containing mathematical equations, variables, or LaTeX syntax. `Text` does not render LaTeX. Use raw strings `r"..."` for LaTeX.

Scene Specification (JSON):
{scene_spec}
""")

TOPICS = [
    {
        "topic": "Time Speed Distance",
        "file": "mat-ai-dataset/templates/train_problems.json",
        "vars": lambda: {
            "speed": random.randint(40, 120),
            "time": random.randint(5, 20),
            "length": random.randint(100, 400),
            "man_speed": random.randint(2, 10),
            "bridge_length": random.randint(50, 500)
        }
    },
    {
        "topic": "Algebra",
        "file": "mat-ai-dataset/templates/algebra.json",
        "vars": lambda: {
            "a": random.randint(2, 10),
            "b": random.randint(2, 20),
            "c": random.randint(10, 100),
            "sum": random.randint(10, 100)
        }
    }
]

def load_templates():
    for t in TOPICS:
        if os.path.exists(t["file"]):
            with open(t["file"], 'r', encoding='utf-8') as f:
                t["templates"] = json.load(f)
        else:
            t["templates"] = []

def generate_random_question():
    topic = random.choice(TOPICS)
    if not topic["templates"]:
        return None, None
    template = random.choice(topic["templates"])
    question = template.format(**topic["vars"]())
    return question, topic["topic"]

def _clean_json(text):
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def _clean_code(text):
    text = text.strip()
    if text.startswith("```python"):
        text = text[9:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def append_to_jsonl(file_path, data):
    with open(file_path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(data) + "\\n")

def main(num_samples=5):
    print(f"Generating {num_samples} samples for the MAT AI V2 Manim dataset...")
    llm = NvidiaNimLLM(temperature=0.2)
    load_templates()
    
    os.makedirs('mat-ai-dataset', exist_ok=True)
    
    for i in range(num_samples):
        question, topic = generate_random_question()
        if not question:
            continue
            
        print(f"[{i+1}/{num_samples}] Generating for: {question}")
        try:
            # Stage 1: Generate Spec
            raw_spec = llm.invoke(PROMPT_SPEC.format(question=question, topic=topic)).content
            clean_spec = _clean_json(raw_spec)
            data = json.loads(clean_spec)
            
            # Stage 2: Generate Manim Code
            scene_spec_json = json.dumps(data.get("scene_spec", {}), indent=2)
            raw_code = llm.invoke(PROMPT_MANIM.format(scene_spec=scene_spec_json)).content
            clean_manim = _clean_code(raw_code)
            
            data["id"] = f"MATAI-{uuid.uuid4().hex[:8].upper()}"
            data["manim_code"] = clean_manim
            
            # Split logic (80% Train, 10% Val, 10% Test)
            rand_val = random.random()
            if rand_val < 0.8:
                split_file = "mat-ai-dataset/train.jsonl"
            elif rand_val < 0.9:
                split_file = "mat-ai-dataset/validation.jsonl"
            else:
                split_file = "mat-ai-dataset/test.jsonl"
                
            append_to_jsonl(split_file, data)
            print(f"  -> Success. Saved to {split_file}")
            
        except Exception as e:
            print(f"  -> Error: {e}")

if __name__ == "__main__":
    import sys
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    main(count)
