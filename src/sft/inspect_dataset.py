from datasets import load_dataset
import json, os

print("Loading real Neo4j Text2Cypher dataset...")
ds = load_dataset("neo4j/text2cypher-2025v1")

print("\nDATASET:")
print(ds)

split = "train" if "train" in ds else list(ds.keys())[0]
print("\nUSING SPLIT:", split)
print("\nCOLUMNS:")
print(ds[split].column_names)

print("\nFIRST ROW:")
print(json.dumps(ds[split][0], indent=2)[:3000])

os.makedirs("data", exist_ok=True)
with open("data/sample_rows.json", "w") as f:
    json.dump([ds[split][i] for i in range(min(5, len(ds[split])))], f, indent=2)

print("\nSaved sample rows to data/sample_rows.json")
