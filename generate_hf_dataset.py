import os
import json
import random
import uuid

from llm_client import NvidiaNimLLM
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()

PROMPT = PromptTemplate.from_template("""You are MAT AI, the world's most advanced pedagogical AI for mathematics.
Your job is to solve a math problem and produce a highly detailed JSON structure that represents a complete teaching plan, storyboard, and animation schema.

Follow this exact JSON structure (No markdown, no markdown formatting blocks, just raw JSON):

{{
  "id": "will_be_replaced",
  "question": "{question}",
  "subject": "Mathematics",
  "topic": "{topic}",
  "subtopic": "",
  "difficulty": "Easy|Medium|Hard",
  "problem_type": "WordProblem",
  "given": {{}},
  "formula": [],
  "concepts": [],
  "solution": {{
    "steps": [],
    "final_answer": ""
  }},
  "verification": {{
    "method": "",
    "result": ""
  }},
  "teaching_plan": {{
    "objective": "",
    "key_takeaway": "",
    "common_mistakes": []
  }},
  "storyboard": [
    {{
      "scene": 1,
      "type": "problem",
      "duration": 5
    }}
  ],
  "visualization": {{
    "template": "",
    "objects": []
  }},
  "narration": [],
  "animation_plan": {{
    "transitions": [],
    "camera": []
  }},
  "estimated_video_duration": 30,
  "tags": []
}}

Rules for Visualization templates:
Must be one of: moving_train, equation_balance, unit_circle, sine_wave, cosine_wave, ratio_bars, money_stack, pie_chart, number_line, probability_tree, dynamic_triangle, circle_geometry, graph_plot, factorization_blocks, quadratic_curve.

Rules for Scene types:
Must be one of: problem, given_values, diagram, formula, substitution, calculation, proof, verification, answer, summary.

Question to process: {question}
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

def append_to_jsonl(file_path, data):
    with open(file_path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(data) + "\\n")

def main(num_samples=5):
    print(f"Generating {num_samples} samples for the MAT AI V1 Hugging Face dataset...")
    llm = NvidiaNimLLM(temperature=0.3)
    load_templates()
    
    os.makedirs('mat-ai-dataset', exist_ok=True)
    
    for i in range(num_samples):
        question, topic = generate_random_question()
        if not question:
            continue
            
        print(f"[{i+1}/{num_samples}] Generating: {question}")
        try:
            raw_response = llm.invoke(PROMPT.format(question=question, topic=topic)).content
            clean_json_text = _clean_json(raw_response)
            data = json.loads(clean_json_text)
            
            data["id"] = f"MATAI-{uuid.uuid4().hex[:8].upper()}"
            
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
