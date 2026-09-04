from datasets import load_dataset
import json, os

OUT_DIR = "data/sft"
os.makedirs(OUT_DIR, exist_ok=True)

ds = load_dataset("neo4j/text2cypher-2025v1")


def make_text(row):
    return f"""### Task
Generate a Neo4j Cypher query from the given graph schema and question.

### Schema
{row['schema']}

### Question
{row['question']}

### Cypher
{row['cypher']}"""

train = ds["train"].shuffle(seed=42).select(range(20000))

with open(f"{OUT_DIR}/train_20k.jsonl", "w") as f:
    for row in train:
        f.write(json.dumps({"text": make_text(row)}) + "\n")

print("Saved:", f"{OUT_DIR}/train_20k.jsonl")
print("Train examples:", len(train))
