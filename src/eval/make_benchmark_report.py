import json
import re
from pathlib import Path

IN_FILE = "reports/evaluation/base_vs_sft20k_20.jsonl"
OUT_MD = "reports/evaluation/benchmark_report.md"
OUT_CSV = "reports/evaluation/benchmark_summary.csv"

def clean_text(s):
    if not s:
        return ""
    s = s.replace("\\n", "\n")
    s = re.sub(r"\n{3,}", "\n\n", s)
    return "\n".join(line.rstrip() for line in s.splitlines()).strip()

def short_bad_patterns(s):
    problems = []
    if "100000000000" in s:
        problems.append("over-generated large LIMIT")
    if "RETURNp" in s:
        problems.append("minor spacing issue")
    if "!" in s and "STARTS WITH" not in s:
        problems.append("possible punctuation leakage")
    return ", ".join(problems) if problems else "none"

rows = []
with open(IN_FILE, "r", encoding="utf-8") as f:
    for line in f:
        rows.append(json.loads(line))

base_avg = sum(float(x["base_similarity"]) for x in rows) / len(rows)
sft_avg = sum(float(x["sft_similarity"]) for x in rows) / len(rows)
base_valid = sum(int(x["base_validish"]) for x in rows) / len(rows)
sft_valid = sum(int(x["sft_validish"]) for x in rows) / len(rows)
base_exact = sum(int(x["base_exact"]) for x in rows)
sft_exact = sum(int(x["sft_exact"]) for x in rows)
improved = [x["idx"] for x in rows if x["sft_similarity"] > x["base_similarity"]]
regressed = [x["idx"] for x in rows if x["sft_similarity"] < x["base_similarity"]]
large_limits = [x["idx"] for x in rows if "100000000000" in x["sft20k"]]
punctuation = [
    x["idx"]
    for x in rows
    if "!" in x["sft20k"] and "STARTS WITH" not in x["sft20k"]
]

with open(OUT_CSV, "w", encoding="utf-8", newline="\n") as f:
    f.write(
        "model,test_rows,avg_normalized_character_similarity,"
        "exact_match_rate,weak_cypher_keyword_rate\n"
    )
    f.write(
        f"base_qwen,{len(rows)},{base_avg:.4f},"
        f"{base_exact / len(rows):.4f},{base_valid:.4f}\n"
    )
    f.write(
        f"sft20k_adapter,{len(rows)},{sft_avg:.4f},"
        f"{sft_exact / len(rows):.4f},{sft_valid:.4f}\n"
    )

with open(OUT_MD, "w", encoding="utf-8", newline="\n") as f:
    f.write("# GraphRL-Cypher: Base Qwen vs SFT-20k Adapter Benchmark\n\n")
    f.write("## Summary\n\n")
    f.write(
        "| Model | Test examples | Mean normalized character similarity | "
        "Exact matches |\n"
    )
    f.write("|---|---:|---:|---:|\n")
    f.write(
        f"| Base Qwen2.5-Coder-3B-Instruct | {len(rows)} | "
        f"{base_avg:.4f} | {base_exact}/{len(rows)} |\n"
    )
    f.write(
        f"| Fine-tuned SFT-20k LoRA Adapter | {len(rows)} | "
        f"{sft_avg:.4f} | {sft_exact}/{len(rows)} |\n\n"
    )
    f.write("## Interpretation\n\n")
    f.write(
        "The fine-tuned Text2Cypher adapter improved mean normalized "
        f"character-sequence similarity from **{base_avg:.4f}** to "
        f"**{sft_avg:.4f}** on {len(rows)} held-out examples. "
    )
    f.write(
        f"The adapter improved on {len(improved)} rows and regressed on "
        f"{len(regressed)}. The base model often repeated Cypher blocks or used "
        "incorrect relationships or properties. The adapter usually produced "
        "text closer to the reference, but several generations retain "
        "over-generation, syntax problems, or semantic errors.\n\n"
    )

    f.write("## Scope and limitations\n\n")
    f.write(
        "- Similarity is Python `difflib.SequenceMatcher` after lowercasing and "
        "whitespace normalization. It is not accuracy or semantic equivalence.\n"
    )
    f.write(
        "- The generated queries were not executed against the source Neo4j "
        "databases.\n"
    )
    f.write(
        f"- Exact matches were {base_exact}/{len(rows)} for the base model and "
        f"{sft_exact}/{len(rows)} for the adapter.\n"
    )
    f.write(f"- Regressions occurred on rows {regressed}.\n")
    f.write(
        f"- Extreme generated `LIMIT` values occurred on rows {large_limits}; "
        f"punctuation leakage was detected on rows {punctuation}.\n"
    )
    f.write(
        "- The CSV's `weak_cypher_keyword_rate` only checks for `MATCH` or "
        "`RETURN`; it is not a parser, compiler, or execution test.\n"
    )
    f.write(
        "- This sample is too small to support a production-quality claim. "
        "Execution-based and semantic evaluation remain future work.\n\n"
    )

    f.write("## Selected Examples\n\n")
    selected = rows[:10] + [x for x in rows[10:] if x["idx"] in regressed]
    for x in selected:
        f.write(f"### Example {x['idx']}\n\n")
        f.write(f"**Question:** {clean_text(x['question'])}\n\n")
        f.write(f"**Base similarity:** {x['base_similarity']}\n\n")
        f.write(f"**SFT-20k similarity:** {x['sft_similarity']}\n\n")
        f.write(f"**SFT notes:** {short_bad_patterns(x['sft20k'])}\n\n")

        f.write("**Gold Cypher**\n")
        f.write("```cypher\n" + clean_text(x["gold"]) + "\n```\n\n")

        f.write("**Base Qwen Output**\n")
        f.write("```cypher\n" + clean_text(x["base"])[:1200] + "\n```\n\n")

        f.write("**Fine-tuned SFT-20k Output**\n")
        f.write("```cypher\n" + clean_text(x["sft20k"])[:1200] + "\n```\n\n")

report_path = Path(OUT_MD)
report_text = report_path.read_text(encoding="utf-8").rstrip() + "\n"
with report_path.open("w", encoding="utf-8", newline="\n") as f:
    f.write(report_text)

print("Saved:", OUT_MD)
print("Saved:", OUT_CSV)
print("Base avg:", round(base_avg, 4))
print("SFT avg:", round(sft_avg, 4))
