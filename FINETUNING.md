# MatAI Fine-Tuning Guide (Unsloth + LoRA)

This guide documents how to fine-tune a lightweight LLM (e.g. `Llama-3-8B-Instruct` or `Mistral-7B-v0.3`) to act as the primary explainer agent for **MatAI** using your compiled dataset.

---

## 1. Curation & Data Setup
Run the prep script to compile the training records from **NuminaMath** and **Hendrycks Math**:
```bash
python prepare_finetuning_dataset.py
```
This generates `numina_finetune_sample.jsonl` in your project root, containing training examples formatted into the exact LaTeX explainer instruction structure.

---

## 2. Training with Unsloth (LoRA)
We recommend using **Unsloth** because it speeds up training by 2x-5x and reduces VRAM usage by 60%, allowing you to train a 7B/8B model on a single free Google Colab T4 GPU.

### Unsloth Notebook Setup Script
Create a Python script or notebook cell with the following setup:

```python
from unsloth import FastLanguageModel
import torch
from trl import SFTTrainer
from transformers import TrainingArguments
from datasets import load_dataset

max_seq_length = 2048 # Supports RoPE scaling automatically
dtype = None # Auto-detection (Float16/Bfloat16)
load_in_4bit = True # Use 4bit quantization to fit on 16GB VRAM

# 1. Load Model & Tokenizer
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "unsloth/llama-3-8b-Instruct-bnb-4bit", # Or mistralai/Mistral-7B-Instruct-v0.3
    max_seq_length = max_seq_length,
    dtype = dtype,
    load_in_4bit = load_in_4bit,
)

# 2. Add LoRA Adapters
model = FastLanguageModel.get_peft_model(
    model,
    r = 16, # Choose any number > 0 (suggested 8, 16, 32, 64)
    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj",
                      "gate_proj", "up_proj", "down_proj"],
    lora_alpha = 16,
    lora_dropout = 0, # Optimized to 0
    bias = "none",    # Optimized to "none"
    use_gradient_checkpointing = "unsloth", # Saves 30% VRAM
    random_state = 3407,
    use_rslora = False,
    loftq_config = None,
)

# 3. Load Dataset
# Load the compiled jsonl file directly
dataset = load_dataset("json", data_files="numina_finetune_sample.jsonl", split="train")

# Formatter helper to structure dataset into ChatML or Instruct formats
def formatting_prompts_func(examples):
    convs = examples["messages"]
    texts = []
    for conv in convs:
        # Standard tokenizer chat template formatting
        text = tokenizer.apply_chat_template(conv, tokenize=False, add_generation_prompt=False)
        texts.append(text)
    return { "text" : texts }

dataset = dataset.map(formatting_prompts_func, batched=True)

# 4. Configure SFTTrainer
trainer = SFTTrainer(
    model = model,
    tokenizer = tokenizer,
    train_dataset = dataset,
    dataset_text_field = "text",
    max_seq_length = max_seq_length,
    dataset_num_proc = 2,
    packing = False, # Can make training 5x faster for short sequences
    args = TrainingArguments(
        per_device_train_batch_size = 2,
        gradient_accumulation_steps = 4,
        warmup_steps = 5,
        max_steps = 60, # Increase for full dataset
        learning_rate = 2e-4,
        fp16 = not torch.cuda.is_bf16_supported(),
        bf16 = torch.cuda.is_bf16_supported(),
        logging_steps = 1,
        optim = "adamw_8bit",
        weight_decay = 0.01,
        lr_scheduler_type = "linear",
        seed = 3407,
        output_dir = "outputs",
    ),
)

# 5. Execute Training
trainer_stats = trainer.train()
```

---

## 3. Saving and Exporting
After training completes, export the model to GGUF format or standard Hugging Face Hug to deploy locally or integrate into the system:

```python
# Save model locally
model.save_pretrained_merged("matai_lora_model", tokenizer, save_method="merged_16bit")

# Export to GGUF (for local runners like Ollama/Llama.cpp)
model.save_pretrained_gguf("matai_model_gguf", tokenizer, quantization_method="q4_k_m")
```

Once exported, you can host the model locally (using Ollama or llama.cpp) and update `llm_client.py` to point to your custom local model endpoint for ultra-fast, high-quality, offline math explanations!
