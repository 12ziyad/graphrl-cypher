---
base_model: Qwen/Qwen2.5-Coder-3B-Instruct
library_name: peft
pipeline_tag: text-generation
datasets:
  - neo4j/text2cypher-2025v1
license: other
license_name: qwen-research
license_link: https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/blob/main/LICENSE
tags:
  - peft
  - lora
  - qlora
  - text2cypher
  - cypher
  - neo4j
---

# GraphRL-Cypher SFT-20k adapter

**Improved using Qwen.**

This directory contains a PEFT LoRA adapter produced by supervised fine-tuning
Qwen2.5-Coder-3B-Instruct on 20,000 examples from
`neo4j/text2cypher-2025v1`. It is not a standalone model and must be loaded with
the named base model.

## Intended use

Research and evaluation of schema-conditioned natural-language-to-Cypher
generation. Generated queries require validation before execution. This artifact
is not established as production-ready and should not receive write-capable
database credentials.

## Training configuration

- Method: 4-bit NF4 QLoRA, supervised fine-tuning
- LoRA: rank 16, alpha 32, dropout 0.05
- Target modules: q/k/v/o and gate/up/down projections
- Trainable parameters: 29,933,568 (0.9607% of loaded parameters)
- Examples: 20,000; one epoch
- Max sequence length: 1,536
- Learning rate: 2e-4
- Device batch size: 1; gradient accumulation: 8
- Optimizer: paged AdamW 8-bit
- Recorded hardware: NVIDIA A10G
- Recorded elapsed time: 4 h 22 m 42 s
- Recorded aggregate training loss: 0.09105

## Evaluation

On the 20-example deterministic comparison in
`reports/evaluation/base_vs_sft20k_20.jsonl`,
normalized character-sequence similarity increased from 0.3204 to 0.6674. This
is not database execution accuracy or semantic equivalence. Exact matches were
0/20 for both systems, two adapter cases regressed, and six adapter generations
contained extreme `LIMIT` values. See the root README and the raw evaluation file
for the full limitations.

## Load the adapter

```python
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

base_model_id = "Qwen/Qwen2.5-Coder-3B-Instruct"
adapter_path = "sft20k_adapter"

quantization = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=(
        torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    ),
    bnb_4bit_use_double_quant=True,
)

tokenizer = AutoTokenizer.from_pretrained(adapter_path)
base_model = AutoModelForCausalLM.from_pretrained(
    base_model_id,
    quantization_config=quantization,
    device_map="auto",
)
model = PeftModel.from_pretrained(base_model, adapter_path)
model.eval()
```

## Integrity and provenance

- `adapter_model.safetensors` contains 504 F32 LoRA tensors.
- SHA-256: `6AD6BB12B3278C6F03E378B26DD0AAF066B0CC26C5F160B9834857D61691A380`
- PEFT version recorded in `adapter_config.json`: 0.19.1
- The exact original dependency lockfile and dataset revision were not retained.

This is a modified, Qwen-derived artifact. Distribution and use are subject to
the Qwen Research License, including its non-commercial-use restriction. The
agreement and required attribution are in the repository's `NOTICE` and
`THIRD_PARTY_LICENSES/QWEN_RESEARCH_LICENSE.txt` files.
