import os
from unsloth import FastLanguageModel
import torch
from trl import SFTTrainer
from transformers import TrainingArguments
from datasets import load_dataset

def main():
    print("Initializing Unsloth Fine-Tuning for MatAI...")
    max_seq_length = 2048 # Supports RoPE scaling automatically
    dtype = None # Auto-detection (Float16/Bfloat16)
    load_in_4bit = True # Use 4bit quantization to fit on 16GB VRAM

    # 1. Load Model & Tokenizer
    print("Loading base model: unsloth/Mistral-Nemo-Instruct-2407-bnb-4bit (NVIDIA 12B)")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name = "unsloth/Mistral-Nemo-Instruct-2407-bnb-4bit",
        max_seq_length = max_seq_length,
        dtype = dtype,
        load_in_4bit = load_in_4bit,
    )

    # 2. Add LoRA Adapters
    print("Attaching LoRA adapters...")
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
    print("Loading compiled dataset: numina_finetune_sample.jsonl")
    dataset_path = "numina_finetune_sample.jsonl"
    if not os.path.exists(dataset_path):
        print(f"ERROR: Dataset not found at {dataset_path}.")
        print("Please run `python prepare_finetuning_dataset.py` first.")
        return

    dataset = load_dataset("json", data_files=dataset_path, split="train")

    # Formatter helper to structure dataset into ChatML or Instruct formats
    def formatting_prompts_func(examples):
        convs = examples["messages"]
        texts = []
        for conv in convs:
            text = tokenizer.apply_chat_template(conv, tokenize=False, add_generation_prompt=False)
            texts.append(text)
        return { "text" : texts }

    print("Formatting dataset to match Instruct template...")
    dataset = dataset.map(formatting_prompts_func, batched=True)

    # 4. Configure SFTTrainer
    print("Configuring SFTTrainer...")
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
            gradient_accumulation_steps = 8,  # Increased for larger 12B model footprint
            warmup_steps = 100,
            num_train_epochs = 1, # Train over the entire dataset
            learning_rate = 2e-4,
            fp16 = not torch.cuda.is_bf16_supported(),
            bf16 = torch.cuda.is_bf16_supported(),
            logging_steps = 10,
            optim = "adamw_8bit",
            weight_decay = 0.01,
            lr_scheduler_type = "linear",
            seed = 3407,
            output_dir = "outputs",
        ),
    )

    # 5. Execute Training
    print("Starting Training...")
    trainer_stats = trainer.train()
    print("Training Completed:", trainer_stats)

    # 6. Save Model
    save_dir = "matai_lora_model"
    print(f"Saving merged model to {save_dir}...")
    model.save_pretrained_merged(save_dir, tokenizer, save_method="merged_16bit")
    
    # Optional GGUF export if needed:
    # print("Exporting to GGUF format...")
    # model.save_pretrained_gguf("matai_model_gguf", tokenizer, quantization_method="q4_k_m")
    
    print("Fine-tuning pipeline completed successfully!")

if __name__ == "__main__":
    main()
