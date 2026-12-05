# model-card-check

![model-card-check auditing a sparse model card](demo.png)

**Score a Hugging Face-style model card 0–100 in 0.056 seconds (median of 7 runs) and get the exact list of what is missing before you publish — starting with the license.**

A model card is the contract a downstream user reads before trusting your weights. When Prelude 9B topped Hacker News on 2026-12-05, its card was a model of openness: license, data mix, evaluations, limitations. A review of the same project's in-training 32B card noted the opposite failure — empty licence metadata, which means "treat it as unlicensed" no matter what the announcement says. This tool catches that class of gap mechanically: ten weighted checks, one score, one fix list.

## Quick start

```bash
git clone https://github.com/Mahgal/model-card-check.git
cd model-card-check
python3 model_card_check.py examples/sparse_card.md
```

Python 3.9+, standard library only.

## Before / after

The bundled sparse card (a name, a promise, no license) scores **0/100** and fails on the critical license check:

```
model card audit: sparse_card.md

check                                  weight  status
----------------------------------------------------------
License stated                             20  MISSING (critical)
Architecture / model type stated           10  MISSING
Context length stated                      10  MISSING
Intended use section                       10  MISSING
Limitations section                        10  MISSING
Evaluation results with numbers            15  MISSING
Training data described                    10  MISSING
Languages listed                            5  MISSING
Safety / bias notes                         5  MISSING
Usage example (code block)                  5  MISSING
----------------------------------------------------------
score: 0/100 (minimum 60)
fix before publishing:
  - License stated
  - Architecture / model type stated
  - Context length stated
  - Intended use section
  - Limitations section
  - Evaluation results with numbers
  - Training data described
  - Languages listed
  - Safety / bias notes
  - Usage example (code block)

result: FAIL (critical item missing)
```

The bundled complete card scores **100/100**:

```bash
python3 model_card_check.py examples/complete_card.md
# score: 100/100 (minimum 60)
# result: PASS
```

Exit code is 1 when the license is missing or the score is below `--min-score` (default 60), so it works as a pre-publish gate in CI.

## The ten checks

| Check | Weight | What counts |
|---|---|---|
| License stated | 20 (critical) | `license:` frontmatter or a named license in the body |
| Evaluation results with numbers | 15 | Benchmark language **and** an actual number (a bare "great results" fails) |
| Architecture / model type | 10 | Transformer/decoder/MoE/layers stated |
| Context length | 10 | e.g. `256k tokens`, `4096 tokens` |
| Intended use | 10 | Section present |
| Limitations | 10 | Section present, including out-of-scope |
| Training data | 10 | Data described, not just named |
| Languages | 5 | `language:` frontmatter or a languages statement |
| Safety / bias notes | 5 | Bias, harm, misuse, red-teaming addressed |
| Usage example | 5 | A code block a user can copy |

An empty `license:` value fails, exactly like a missing one — that is the 32B-card failure mode this tool exists to catch.

## Tests

```bash
python3 tests/test_model_card_check.py
```

16 tests cover frontmatter parsing (including unclosed frontmatter), the numbers-required evaluation rule, context-length variants, the `--min-score` gate, and CLI exit codes.

## License

MIT
