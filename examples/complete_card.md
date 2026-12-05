---
license: apache-2.0
language: [en, de, fr]
pipeline_tag: text-generation
---

# Example 9B (base)

A dense decoder-only transformer with 36 layers, trained as a research
foundation for downstream fine-tuning. Context length: 256k tokens.

## Intended use

Base-model research and fine-tuning experiments. It is not an assistant.

## Limitations

Not instruction-tuned or safety-filtered. Performance is uneven across
languages and strongest in high-resource ones. Knowledge cutoff end of 2025.

## Evaluation results

| Benchmark | Score |
|-----------|-------|
| Multilingual average | 61.4% |
| English average | 58.2% |

## Training data

Trained on roughly 10 trillion tokens of public web text, code, and math,
covering 35 languages.

## Safety

Known bias risks mirror the training mix; evaluate for harm before any
user-facing deployment.

## Usage

```python
from transformers import AutoModelForCausalLM
model = AutoModelForCausalLM.from_pretrained("example/example-9b")
```
