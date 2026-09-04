from datasets import load_dataset
import json, os

OUT_DIR = "data/sft"
os.makedirs(OUT_DIR, exist_ok=True)

ds = load_dataset("neo4j/text2cypher-2025v1")

def make_prompt(row):
    return f"""### Task
Generate a Neo4j Cypher query from the given graph schema and question.

### Schema
{row['schema']}

### Question
{row['question']}

### Cypher
{row['cypher']}"""

train = ds["train"].shuffle(seed=42).select(range(1000))
test = ds["test"].shuffle(seed=42).select(range(100))

with open(f"{OUT_DIR}/train_1k.jsonl", "w") as f:
    for row in train:
        f.write(json.dumps({"text": make_prompt(row)}) + "\n")

with open(f"{OUT_DIR}/test_100.jsonl", "w") as f:
    for row in test:
        f.write(json.dumps({
            "question": row["question"],
            "schema": row["schema"],
            "gold_cypher": row["cypher"],
            "database_reference_alias": row["database_reference_alias"]
        }) + "\n")

print("Saved:", f"{OUT_DIR}/train_1k.jsonl")
print("Saved:", f"{OUT_DIR}/test_100.jsonl")
print("Train examples:", len(train))
print("Test examples:", len(test))
print("\nSample training text:\n")
print(make_prompt(train[0])[:1500])
