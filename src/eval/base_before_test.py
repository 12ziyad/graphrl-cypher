import json, os, time
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

MODEL_ID = "Qwen/Qwen2.5-Coder-3B-Instruct"
TEST_FILE = "data/sft/test_100.jsonl"
OUT_FILE = "outputs/base_before_3.jsonl"
N = 3

if not torch.cuda.is_available():
    raise RuntimeError("This 4-bit evaluation script requires a CUDA GPU.")

os.makedirs("outputs", exist_ok=True)

def prompt(row):
    return f"""### Task
Generate only a Neo4j Cypher query from the graph schema and question.

### Schema
{row['schema']}

### Question
{row['question']}

### Cypher
"""

print("Loading base model:", MODEL_ID)
start = time.time()

bnb = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_use_double_quant=True,
)

tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    quantization_config=bnb,
    device_map="auto",
)
model.eval()

rows = []
with open(TEST_FILE) as f:
    for i, line in enumerate(f):
        if i >= N:
            break
        rows.append(json.loads(line))

with open(OUT_FILE, "w") as out:
    for i, row in enumerate(rows, 1):
        inputs = tokenizer(
            prompt(row),
            return_tensors="pt",
            truncation=True,
            max_length=4096,
        ).to(model.device)

        with torch.no_grad():
            gen = model.generate(
                **inputs,
                max_new_tokens=160,
                do_sample=False,
                pad_token_id=tokenizer.eos_token_id,
            )

        text = tokenizer.decode(gen[0], skip_special_tokens=True)
        pred = text.split("### Cypher")[-1].strip()

        result = {
            "idx": i,
            "question": row["question"],
            "gold_cypher": row["gold_cypher"],
            "base_prediction": pred,
        }
        out.write(json.dumps(result) + "\n")

        print("\n" + "="*70)
        print("EXAMPLE", i)
        print("QUESTION:", row["question"])
        print("\nGOLD CYPHER:\n", row["gold_cypher"])
        print("\nBASE MODEL OUTPUT:\n", pred[:1200])

print("\nSaved:", OUT_FILE)
print("Elapsed seconds:", round(time.time() - start, 2))
print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "NO GPU")
print("Max GPU memory GB:", round(torch.cuda.max_memory_allocated() / 1024**3, 2))
