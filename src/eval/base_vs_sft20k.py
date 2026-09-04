import json, os, re, time, difflib, torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel

MODEL_ID = "Qwen/Qwen2.5-Coder-3B-Instruct"
ADAPTER = os.environ.get("GRAPHRL_ADAPTER", "sft20k_adapter")
TEST_FILE = "data/sft/test_100.jsonl"

N = 20
OUT_JSONL = "reports/evaluation/base_vs_sft20k_20.jsonl"
SUMMARY = "reports/evaluation/benchmark_summary.csv"
REPORT = "reports/evaluation/benchmark_samples.md"

if not torch.cuda.is_available():
    raise RuntimeError("This 4-bit evaluation script requires a CUDA GPU.")

def get_gold(row):
    return row.get("gold_cypher") or row.get("cypher") or ""

def make_prompt(row):
    return f"""### Task
Generate only a Neo4j Cypher query from the graph schema and question.

### Schema
{row["schema"]}

### Question
{row["question"]}

### Cypher
"""

def clean(s):
    s = s.strip()
    s = re.sub(r"```(?:cypher)?", "", s, flags=re.I).replace("```", "")
    s = s.split("###")[0].strip()
    return s.strip()

def norm(s):
    s = clean(s)
    s = s.replace("\\n", "\n")
    return re.sub(r"\s+", " ", s).strip().lower()

def sim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()

def exact(a, b):
    return int(norm(a) == norm(b))

def validish(s):
    t = norm(s)
    return int(("match" in t or "return" in t) and "```" not in s)

def generate(model, tok, row, max_new_tokens=180):
    p = make_prompt(row)
    inputs = tok(p, return_tensors="pt", truncation=True, max_length=4096)
    inputs = {k: v.to(model.device) for k, v in inputs.items()}
    with torch.no_grad():
        gen = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tok.eos_token_id,
        )
    new_tokens = gen[0, inputs["input_ids"].shape[1]:]
    return clean(tok.decode(new_tokens, skip_special_tokens=True))

os.makedirs("reports/evaluation", exist_ok=True)

rows = []
with open(TEST_FILE, "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if i >= N:
            break
        rows.append(json.loads(line))

print("Loading tokenizer:", MODEL_ID)
tok = AutoTokenizer.from_pretrained(MODEL_ID)
if tok.pad_token is None:
    tok.pad_token = tok.eos_token

bnb = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
    bnb_4bit_use_double_quant=True,
)

print("Loading base model...")
base = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    quantization_config=bnb,
    device_map="auto",
)
base.eval()

items = []
start = time.time()

print("\n=== BASE QWEN TEST ===")
for i, row in enumerate(rows, 1):
    pred = generate(base, tok, row)
    gold = get_gold(row)
    items.append({
        "idx": i,
        "question": row["question"],
        "schema": row["schema"],
        "gold": gold,
        "base": pred,
    })
    print(f"Base {i}/{N} sim={sim(pred, gold):.3f}")

print("\nAttaching SFT-20K adapter...")
sft = PeftModel.from_pretrained(base, ADAPTER)
sft.eval()

print("\n=== SFT-20K TEST ===")
for item in items:
    row = {
        "question": item["question"],
        "schema": item["schema"],
    }
    pred = generate(sft, tok, row)
    item["sft20k"] = pred
    item["base_similarity"] = round(sim(item["base"], item["gold"]), 4)
    item["sft_similarity"] = round(sim(item["sft20k"], item["gold"]), 4)
    item["base_exact"] = exact(item["base"], item["gold"])
    item["sft_exact"] = exact(item["sft20k"], item["gold"])
    item["base_validish"] = validish(item["base"])
    item["sft_validish"] = validish(item["sft20k"])
    print(f"SFT {item['idx']}/{N} sim={item['sft_similarity']:.3f}")

with open(OUT_JSONL, "w", encoding="utf-8", newline="\n") as f:
    for item in items:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")

base_sim = sum(x["base_similarity"] for x in items) / len(items)
sft_sim = sum(x["sft_similarity"] for x in items) / len(items)
base_exact = sum(x["base_exact"] for x in items) / len(items)
sft_exact = sum(x["sft_exact"] for x in items) / len(items)
base_valid = sum(x["base_validish"] for x in items) / len(items)
sft_valid = sum(x["sft_validish"] for x in items) / len(items)

with open(SUMMARY, "w", encoding="utf-8", newline="\n") as f:
    f.write(
        "model,test_rows,avg_normalized_character_similarity,"
        "exact_match_rate,weak_cypher_keyword_rate\n"
    )
    f.write(f"base_qwen,{len(items)},{base_sim:.4f},{base_exact:.4f},{base_valid:.4f}\n")
    f.write(f"sft20k_adapter,{len(items)},{sft_sim:.4f},{sft_exact:.4f},{sft_valid:.4f}\n")

with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
    f.write("# Base Qwen vs SFT-20k Text2Cypher Benchmark\n\n")
    f.write(f"- Test examples: {len(items)}\n")
    f.write(f"- Base mean normalized character similarity: {base_sim:.4f}\n")
    f.write(f"- SFT-20k mean normalized character similarity: {sft_sim:.4f}\n")
    f.write(f"- Base exact-match rate: {base_exact:.4f}\n")
    f.write(f"- SFT-20k exact-match rate: {sft_exact:.4f}\n")
    f.write(f"- Base weak keyword rate: {base_valid:.4f}\n")
    f.write(f"- SFT-20k weak keyword rate: {sft_valid:.4f}\n\n")
    f.write(
        "> These text-level metrics are not Cypher execution accuracy or "
        "semantic equivalence. The weak keyword rate is not a parser.\n\n"
    )

    for x in items[:8]:
        f.write(f"## Example {x['idx']}\n\n")
        f.write(f"**Question:** {x['question']}\n\n")
        f.write("**Gold**\n```cypher\n" + x["gold"] + "\n```\n\n")
        f.write("**Base Qwen**\n```cypher\n" + x["base"] + "\n```\n\n")
        f.write("**SFT-20k Adapter**\n```cypher\n" + x["sft20k"] + "\n```\n\n")
        f.write(f"Base similarity: {x['base_similarity']} | SFT similarity: {x['sft_similarity']}\n\n")

print("\nDONE")
print("Saved:", OUT_JSONL)
print("Saved:", SUMMARY)
print("Saved:", REPORT)
print("Base avg similarity:", round(base_sim, 4))
print("SFT avg similarity:", round(sft_sim, 4))
print("Elapsed minutes:", round((time.time() - start) / 60, 2))
