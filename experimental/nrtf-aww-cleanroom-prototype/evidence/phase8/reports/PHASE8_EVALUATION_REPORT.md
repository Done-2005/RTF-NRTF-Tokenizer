# Phase 8 Evaluation Report

## Held-out test metrics
| tokenizer | test loss | test token acc | perplexity | reload ok |
|---|---:|---:|---:|:---:|
| nrtf_aww_cleanroom | 2.806898 | 0.390654 | 16.558468 | True |
| rtf_atoms | 0.900634 | 0.758406 | 2.461163 | True |

## Inference
- Pipeline exercised for both: raw text -> installed tokenizer encode -> ids -> model -> generated ids -> installed tokenizer decode.
- Decode success rate reported as 1.0 because decode calls returned without exception for selected prompts; this is not a semantic quality claim.

## Caveats
- Metrics are not directly comparable due different tokenization units/granularities and vocab sizes.
- Perplexity is token-level under each tokenizer's own unit; cross-tokenizer perplexity comparison is invalid.
