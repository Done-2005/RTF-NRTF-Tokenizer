# Phase 8 Comparison Report

| dimension | NRTF AWW clean-room | RTF frozen atoms |
|---|---|---|
| wheel | nrtf-aww-cleanroom-prototype 0.1.0 | relational-token-framework 0.2.2rc1 |
| import | nrtf_aww_cleanroom (site-packages) | rtf (site-packages) |
| vocab | 597 | 457 |
| test token acc | 0.390654 | 0.758406 |
| test perplexity | 16.558468 | 2.461163 |
| checkpoint reload | True | True |
| reload deterministic outputs | True | True |
| val/test unk rate | 0.106719/0.114019 | 0.034075/0.028020 |

## Interpretation limits
- No tokenizer superiority claim. Different token units make loss/perplexity/accuracy non-comparable.
- No real-corpus, semantic, production, or equivalence claim.
