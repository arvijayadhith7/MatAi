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
        numina_count = 50
        print(f"Loading first {numina_count} rows from 'AI-MO/NuminaMath-1.5'...")
        ds_numina = load_dataset("AI-MO/NuminaMath-1.5", split="train", streaming=True)
        for i, sample in enumerate(ds_numina.take(numina_count)):
            formatted = format_sample_for_explanation_tuning(
                sample['problem'], sample['solution'], "NuminaMath"
            )
            formatted_samples.append(formatted)
        print(f"Processed {numina_count} NuminaMath samples.")
    except Exception as e:
        print(f"[WARNING] Failed to load NuminaMath: {e}")
        
    # 2. Hendrycks Math Curation (algebra, counting_and_probability, geometry)
    subsets = ["algebra", "counting_and_probability", "geometry"]
    hendrycks_count_per_subset = 20
    
    for subset in subsets:
        try:
            print(f"Loading first {hendrycks_count_per_subset} rows from 'EleutherAI/hendrycks_math' ({subset})...")
            ds_math = load_dataset("EleutherAI/hendrycks_math", subset, split="train", streaming=True)
            for i, sample in enumerate(ds_math.take(hendrycks_count_per_subset)):
                formatted = format_sample_for_explanation_tuning(
                    sample['problem'], sample['solution'], f"HendrycksMath-{subset}"
                )
                formatted_samples.append(formatted)
            print(f"Processed {hendrycks_count_per_subset} samples from subset: {subset}")
        except Exception as e:
            print(f"[WARNING] Failed to load Hendrycks Math subset '{subset}': {e}")
            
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
