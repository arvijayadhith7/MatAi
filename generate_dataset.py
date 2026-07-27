import os
import json
import csv
import random

from llm_client import NvidiaNimLLM
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()

PROMPT = PromptTemplate.from_template("""You are MAT AI.
Your job is NOT to simply solve questions.
Your job is to teach mathematics visually.

For every user question:
STEP 1: Identify the topic.
STEP 2: Extract all given values.
STEP 3: Identify the formula.
STEP 4: Generate step-by-step solution.
STEP 5: Generate educational storyboard.
STEP 6: Choose the best visualization.

Rules:
- Never return long paragraphs.
- Use short educational statements.
- One concept per scene.
- Maximum 12 words per narration line.
- Every scene must have a visual purpose.
- Show calculations progressively.
- Use animations instead of text whenever possible.
- Think like a teacher, not a calculator.

Return ONLY a raw JSON object matching the following structure exactly (no markdown, no code blocks):
{{
  "problem_analysis": {{
    "topic": "<e.g., train, profit_and_loss>",
    "difficulty": "<e.g., medium>",
    "visualization": "<e.g., moving_train, equation_balance>"
  }},
  "solution": {{
    "given": ["<fact 1>", "<fact 2>"],
    "formula": "<formula string>",
    "steps": ["<step 1 calculation>", "<step 2...>"],
    "final_answer": "<final answer>"
  }},
  "storyboard": {{
    "problem_type": "<topic string>",
    "difficulty": "<difficulty string>",
    "duration": 45,
    "scenes": [
      {{
        "id": 1,
        "type": "problem",
        "text": "<short text to show>",
        "animation": "<e.g., show_problem>",
        "narration": "<max 12 words narration>"
      }}
    ]
  }}
}}

Question: {question}
""")

TOPICS = [
    {
        "topic": "Train Speed & Distance",
        "templates": [
            "A train travels at {speed} km/hr and crosses a pole in {time} seconds. Find the train length.",
            "A {length}m long train crosses a platform in {time} seconds running at {speed} km/hr. Find the length of the platform."
        ]
    },
    {
        "topic": "Profit & Loss",
        "templates": [
            "A person buys an item for ${cp} and sells it for ${sp}. Find the profit percentage.",
            "An item is sold at a loss of {loss}% for ${sp}. Find its cost price."
        ]
    },
    {
        "topic": "Ratio",
        "templates": [
            "Divide ${amount} between A and B in the ratio {r1}:{r2}.",
            "The ratio of two numbers is {r1}:{r2}. If their sum is {sum}, what are the numbers?"
        ]
    },
    {
        "topic": "Algebra",
        "templates": [
            "Solve for x: {a}x + {b} = {c}",
            "If x + y = {sum} and x - y = {diff}, find x and y."
        ]
    }
]

def generate_random_question():
    topic = random.choice(TOPICS)
    template = random.choice(topic["templates"])
    return template.format(
        speed=random.randint(40, 120),
        time=random.randint(5, 20),
        length=random.randint(100, 400),
        cp=random.randint(50, 500),
        sp=random.randint(50, 600),
        loss=random.randint(5, 30),
        amount=random.randint(100, 1000) * 10,
        r1=random.randint(1, 5),
        r2=random.randint(2, 7),
        sum=random.randint(10, 100),
        diff=random.randint(2, 20),
        a=random.randint(2, 10),
        b=random.randint(1, 20),
        c=random.randint(20, 100)
    )

def _clean_json(text):
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def main(num_samples=5):
    print(f"Generating {num_samples} samples for the MAT AI dataset...")
    llm = NvidiaNimLLM(temperature=0.3)
    
    output_file = 'matai_dataset.csv'
    file_exists = os.path.isfile(output_file)
    
    with open(output_file, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["question", "topic", "formula", "steps", "storyboard", "animation_type"])
        
        for i in range(num_samples):
            question = generate_random_question()
            print(f"[{i+1}/{num_samples}] Generating for: {question}")
            
            try:
                # Using invoke with proper input formatting
                raw_response = llm.invoke(PROMPT.format(question=question)).content
                clean_json_text = _clean_json(raw_response)
                data = json.loads(clean_json_text)
                
                topic = data.get("problem_analysis", {}).get("topic", "")
                animation_type = data.get("problem_analysis", {}).get("visualization", "")
                formula = data.get("solution", {}).get("formula", "")
                steps = json.dumps(data.get("solution", {}).get("steps", []))
                storyboard = json.dumps(data.get("storyboard", {}))
                
                writer.writerow([question, topic, formula, steps, storyboard, animation_type])
                print(f"  -> Success. Topic: {topic}, Animation: {animation_type}")
            except Exception as e:
                print(f"  -> Error parsing/generating: {e}")

if __name__ == "__main__":
    import sys
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    main(count)
