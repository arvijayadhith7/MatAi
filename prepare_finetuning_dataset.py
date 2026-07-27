import sys
import os
import json

try:
    from datasets import load_dataset
    print("[SUCCESS] datasets library is installed.")
except ImportError:
    print("[WARNING] datasets library not found. You can install it using: pip install datasets huggingface_hub")
    sys.exit(1)

def format_sample_for_explanation_tuning(problem, solution, source):
    """
    Format a math problem sample for fine-tuning the LaTeX Explainer Agent.
    """
    system_prompt = (
        "You are an expert math teacher. Given a problem description and solution steps, "
        "write a detailed step-by-step explanation. After the final answer, include a simple "
        "real-world analogy to make the concept intuitive. Do NOT include any visual or animation instructions.\n"
        "Use math notation with dollar signs for KaTeX rendering (e.g., $x^2$ for inline math, $$x = \\frac{-b}{2a}$$ for display math)."
    )
    
    user_prompt = f"Problem: {problem}"
    
    return {
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
            {"role": "assistant", "content": solution}
        ],
        "metadata": {
            "source": source
        }
    }

def main():
    output_file = "numina_finetune_sample.jsonl"
    formatted_samples = []
    
    # 1. NuminaMath Sample Curation
    try:
        print(f"Loading full dataset from 'AI-MO/NuminaMath-1.5'...")
        ds_numina = load_dataset("AI-MO/NuminaMath-1.5", split="train", streaming=True)
        count = 0
        for i, sample in enumerate(ds_numina):
            formatted = format_sample_for_explanation_tuning(
                sample['problem'], sample['solution'], "NuminaMath"
            )
            formatted_samples.append(formatted)
            count += 1
        print(f"Processed {count} NuminaMath samples.")
    except Exception as e:
        print(f"[WARNING] Failed to load NuminaMath: {e}")
        
    # 2. Hendrycks Math Curation (algebra, counting_and_probability, geometry)
    subsets = ["algebra", "counting_and_probability", "geometry"]
    
    for subset in subsets:
        try:
            print(f"Loading full subset from 'EleutherAI/hendrycks_math' ({subset})...")
            ds_math = load_dataset("EleutherAI/hendrycks_math", subset, split="train", streaming=True)
            count = 0
            for i, sample in enumerate(ds_math):
                formatted = format_sample_for_explanation_tuning(
                    sample['problem'], sample['solution'], f"HendrycksMath-{subset}"
                )
                formatted_samples.append(formatted)
                count += 1
            print(f"Processed {count} samples from subset: {subset}")
        except Exception as e:
            print(f"[WARNING] Failed to load Hendrycks Math subset '{subset}': {e}")
            
    # 3. GSM8K (Grade School Math)
    # 3. GSM8K (Grade School Math)
    gsm8k_subsets = ["main", "socratic"]
    for subset in gsm8k_subsets:
        try:
            print(f"Loading full subset from 'openai/gsm8k' ({subset})...")
            ds_gsm8k = load_dataset("openai/gsm8k", subset, split="train", streaming=True)
            count = 0
            for i, sample in enumerate(ds_gsm8k):
                formatted = format_sample_for_explanation_tuning(
                    sample['question'], sample['answer'], f"GSM8K-{subset}"
                )
                formatted_samples.append(formatted)
                count += 1
            print(f"Processed {count} GSM8K samples from subset: {subset}")
        except Exception as e:
            print(f"[WARNING] Failed to load GSM8K subset '{subset}': {e}")

    # 4. MathInstruct
    try:
        print(f"Loading full dataset from 'TIGER-Lab/MathInstruct'...")
        ds_mi = load_dataset("TIGER-Lab/MathInstruct", split="train", streaming=True)
        count = 0
        for i, sample in enumerate(ds_mi):
            formatted = format_sample_for_explanation_tuning(
                sample['instruction'], sample['output'], "MathInstruct"
            )
            formatted_samples.append(formatted)
            count += 1
        print(f"Processed {count} MathInstruct samples.")
    except Exception as e:
        print(f"[WARNING] Failed to load MathInstruct: {e}")
        
    # 5. Orca Math Word Problems
    try:
        print(f"Loading full dataset from 'microsoft/orca-math-word-problems-200k'...")
        ds_orca = load_dataset("microsoft/orca-math-word-problems-200k", split="train", streaming=True)
        count = 0
        for i, sample in enumerate(ds_orca):
            formatted = format_sample_for_explanation_tuning(
                sample['question'], sample['answer'], "OrcaMath"
            )
            formatted_samples.append(formatted)
            count += 1
        print(f"Processed {count} OrcaMath samples.")
    except Exception as e:
        print(f"[WARNING] Failed to load Orca Math: {e}")
        
    # 6. NaturalProofs (Local Dataset)
    try:
        np_file = os.path.join("naturalproofs", "data", "naturalproofs_proofwiki.json")
        if os.path.exists(np_file):
            print(f"Loading full dataset from NaturalProofs local file: {np_file}")
            with open(np_file, "r", encoding="utf-8") as f:
                np_data = json.load(f)
                
            np_dataset = np_data.get("dataset", {})
            theorems = np_dataset.get("theorems", [])
            
            count = 0
            for thm in theorems:
                problem = thm.get("title", "")
                solution = " ".join(thm.get("contents", []))
                if problem and solution:
                    formatted = format_sample_for_explanation_tuning(
                        f"Prove the theorem: {problem}", solution, "NaturalProofs-ProofWiki"
                    )
                    formatted_samples.append(formatted)
                    count += 1
            print(f"Processed {count} NaturalProofs samples.")
        else:
            print(f"[WARNING] NaturalProofs file not found at {np_file}. Run 'cd naturalproofs && python download.py --naturalproofs --savedir data' first.")
    except Exception as e:
        print(f"[WARNING] Failed to load NaturalProofs: {e}")

            
    # Save to JSON Lines format
    if formatted_samples:
        with open(output_file, "w", encoding="utf-8") as f:
            for item in formatted_samples:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(f"\n[SUCCESS] Saved {len(formatted_samples)} formatted training samples to: {os.path.abspath(output_file)}")
        print("You can upload this file directly to Hugging Face or OpenAI for fine-tuning.")
    else:
        print("[ERROR] No samples loaded.")

if __name__ == "__main__":
    main()
