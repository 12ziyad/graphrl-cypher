import os, time, torch
from datasets import load_dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    BitsAndBytesConfig,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling,
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

MODEL_ID = "Qwen/Qwen2.5-Coder-3B-Instruct"
TRAIN_FILE = "data/sft/train_20k.jsonl"
OUT_DIR = "outputs/sft-20k"

if not torch.cuda.is_available():
    raise RuntimeError("This 4-bit QLoRA training script requires a CUDA GPU.")

os.makedirs(OUT_DIR, exist_ok=True)

print("Loading training data:", TRAIN_FILE)
ds = load_dataset("json", data_files=TRAIN_FILE, split="train")

print("Rows:", len(ds))
print("Loading model:", MODEL_ID)

bnb = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
    bnb_4bit_use_double_quant=True,
)

tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    quantization_config=bnb,
    device_map="auto",
)

model.config.use_cache = False
model = prepare_model_for_kbit_training(model)

lora = LoraConfig(
    r=16,
    lora_alpha=32,
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
    target_modules=[
        "q_proj", "k_proj", "v_proj", "o_proj",
        "gate_proj", "up_proj", "down_proj"
    ],
)

model = get_peft_model(model, lora)
model.print_trainable_parameters()

MAX_LEN = 1536

def tokenize(batch):
    return tokenizer(
        batch["text"],
        truncation=True,
        max_length=MAX_LEN,
        padding=False,
    )

tok_ds = ds.map(tokenize, batched=True, remove_columns=ds.column_names)

args = TrainingArguments(
    output_dir=OUT_DIR,
    per_device_train_batch_size=1,
    gradient_accumulation_steps=8,
    num_train_epochs=1,
    learning_rate=2e-4,
    logging_steps=5,
    save_steps=50,
    save_total_limit=2,
    report_to="none",
    optim="paged_adamw_8bit",
    fp16=not torch.cuda.is_bf16_supported(),
    bf16=torch.cuda.is_bf16_supported(),
    gradient_checkpointing=True,
    warmup_ratio=0.03,
    lr_scheduler_type="cosine",
)

collator = DataCollatorForLanguageModeling(
    tokenizer=tokenizer,
    mlm=False,
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tok_ds,
    data_collator=collator,
)

start = time.time()
trainer.train()
elapsed = time.time() - start

final_dir = os.path.join(OUT_DIR, "final_adapter")
trainer.save_model(final_dir)
tokenizer.save_pretrained(final_dir)

print("\nTRAINING_DONE")
print("Saved adapter:", final_dir)
print("Elapsed minutes:", round(elapsed / 60, 2))
print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "NO GPU")
print("Max GPU memory GB:", round(torch.cuda.max_memory_allocated() / 1024**3, 2))
