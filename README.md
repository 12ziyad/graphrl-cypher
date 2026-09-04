# GraphRL-Cypher

**Improved using Qwen.**

GraphRL-Cypher is a documented research artifact for adapting
[Qwen2.5-Coder-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct)
to generate Neo4j Cypher from a natural-language question and graph schema. This
repository includes the training and evaluation code, the trained QLoRA adapter,
the complete training log, raw before/after predictions, and a Streamlit artifact
viewer.

> [!IMPORTANT]
> Despite the historical project name, the completed model stage is **supervised
> fine-tuning (SFT)**. No reinforcement-learning or GRPO training is implemented
> in this release.

## What is included

- QLoRA training code for 1,000- and 20,000-example runs.
- A real 20,000-example adapter with 29,933,568 trainable parameters.
- The complete 2,500-step NVIDIA A10G training log.
- A deterministic base-model versus adapter evaluation script.
- All 20 raw held-out predictions used in the published comparison.
- A model card, tokenizer files, and SHA-256 checksums.
- A CUDA Streamlit interface for real base/adapter generation and benchmark
  inspection, plus a lightweight deterministic artifact viewer.
- A historical Colab notebook showing adapter loading and optional Neo4j use.

## Recorded training run

| Item | Recorded value |
|---|---:|
| Base model | Qwen2.5-Coder-3B-Instruct |
| Dataset | neo4j/text2cypher-2025v1 |
| Training rows | 20,000 |
| Method | 4-bit NF4 QLoRA / supervised fine-tuning |
| LoRA rank / alpha / dropout | 16 / 32 / 0.05 |
| Max sequence length | 1,536 tokens |
| Device batch / gradient accumulation | 1 / 8 |
| Epochs / learning rate | 1 / 2e-4 |
| Trainable parameters | 29,933,568 of 3,115,872,256 (0.9607%) |
| Final aggregate training loss | 0.09105 |
| Hardware | NVIDIA A10G |
| Elapsed time | 4 h 22 m 42 s |
| Maximum allocated GPU memory | 6.39 GiB |

The source of these values is
[`reports/training/train_sft_20k.log`](reports/training/train_sft_20k.log).
Training loss is not an accuracy score and should not be read as proof of correct
Cypher.

## Evaluation result and its limits

The comparison uses the first 20 rows of a seed-42 shuffle of the dataset's test
split. Generation is deterministic (`do_sample=False`). The score is Python
`difflib.SequenceMatcher` similarity after lowercasing and whitespace
normalization.

| Model | Rows | Mean normalized character-sequence similarity | Exact matches |
|---|---:|---:|---:|
| Base Qwen | 20 | 0.3204 | 0/20 |
| SFT-20k adapter | 20 | 0.6674 | 0/20 |

The adapter improved on 18 of 20 rows and regressed on 2. The mean similarity
change was +0.3470. This is **not execution accuracy, semantic equivalence, or a
production benchmark**. The queries were not executed against the source Neo4j
databases. Six adapter outputs also contain extreme generated `LIMIT` values, and
other outputs retain syntax or semantic errors. The script's `validish` field is
only a weak keyword check and is not a Cypher parser.

Evidence:

- [`reports/evaluation/benchmark_report.md`](reports/evaluation/benchmark_report.md)
  — selected readable examples and documented limitations.
- [`reports/evaluation/benchmark_summary.csv`](reports/evaluation/benchmark_summary.csv)
  — aggregate values produced by the original reporting script.
- [`reports/evaluation/base_vs_sft20k_20.jsonl`](reports/evaluation/base_vs_sft20k_20.jsonl)
  — all prompts, reference queries, generations, and row-level scores.

## Reproduce the pipeline

The recorded run used Python 3.12 and a CUDA GPU. The full package-version lockfile
was not retained, so `requirements.txt` records known direct dependencies rather
than claiming a byte-for-byte environment reconstruction.

```bash
python -m pip install -r requirements.txt

# Recreate local data files from the public dataset
python src/sft/prepare_20k.py
python src/sft/prepare_sft_data.py

# Train the 20k adapter (CUDA GPU required)
python src/sft/train_sft_20k.py

# Evaluate the published adapter
python src/eval/base_vs_sft20k.py
python src/eval/make_benchmark_report.py
```

The original training code did not pin the Hugging Face dataset revision. The
seed and selection procedure are recorded, but a future dataset update could
change the regenerated rows. The training and test JSONL files are therefore not
presented here as an exact snapshot.

## Run the interfaces

For real base-versus-adapter generation on a CUDA machine:

```bash
streamlit run src/ui/app.py
```

The live UI loads the published adapter. Its third tab deliberately uses an
in-memory Pandas fixture to illustrate result presentation; it does not execute
the generated Cypher.

For a lightweight project walkthrough that does not load a model:

```bash
streamlit run graphrl_streamlit_app.py
```

The root Streamlit interface is an **in-memory artifact viewer**. It uses
deterministic Python data and illustrative query templates; it does not load the
adapter or execute queries against Neo4j. The distinction is shown in the UI so
its demo checks cannot be mistaken for model evaluation.
`notebooks/colab_live_demo.ipynb` is a separate, sanitized Colab workflow that
loads the real adapter and contains an optional read-only Neo4j connectivity check
requiring the user's own secrets.

## Repository map

```text
graphrl-cypher/
|-- src/
|   |-- sft/                         # data preparation and QLoRA training
|   |-- eval/                        # deterministic comparison and reports
|   `-- ui/app.py                    # real CUDA model-generation interface
|-- sft20k_adapter/                  # PEFT adapter + tokenizer (Git LFS)
|-- reports/
|   |-- evaluation/                  # raw comparison, report, and summary
|   `-- training/                    # complete 2,500-step training log
|-- graphrl_streamlit_app.py         # lightweight deterministic viewer
`-- notebooks/colab_live_demo.ipynb  # sanitized historical Colab workflow
```

## Artifact integrity

The published adapter is a valid safetensors file containing 504 `F32` LoRA
tensors. Verify all shipped artifacts with:

```bash
sha256sum -c SHA256SUMS.txt
```

## Licenses and attribution

- Project source code is licensed under Apache-2.0; see [`LICENSE`](LICENSE).
- The [Neo4j Text2Cypher dataset](https://huggingface.co/datasets/neo4j/text2cypher-2025v1)
  is identified by its publisher as Apache-2.0.
- The adapter and bundled tokenizer derive from Qwen2.5-Coder-3B-Instruct and are
  subject to the **Qwen Research License**, including its non-commercial-use
  restriction. See
  [`THIRD_PARTY_LICENSES/QWEN_RESEARCH_LICENSE.txt`](THIRD_PARTY_LICENSES/QWEN_RESEARCH_LICENSE.txt)
  and [`NOTICE`](NOTICE). The repository's Apache-2.0 license does not override
  those terms for Qwen-derived artifacts.

Do not execute generated Cypher against important data without parsing,
allow-listing, least-privilege database credentials, and human or programmatic
verification.
