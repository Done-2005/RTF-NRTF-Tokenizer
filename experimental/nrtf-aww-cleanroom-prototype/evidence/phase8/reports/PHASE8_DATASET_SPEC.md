# Phase 8 Dataset Spec

- Version: `nrtf-phase8-synthetic-001`
- Seed: `20261203`
- SHA-256 (canonical payload): `2abe504bb94901d96b32f9554780fa4772c71f53ff8cd1ee36020050f26fb73b`
- Counts: {'total': 600, 'train': 480, 'val': 60, 'test': 60}
- Generator: `evidence/phase8/scripts/prepare_dataset.py`
- Rights/safety: synthetic, locally generated, no RTF research data, no external corpus.

## Sample records
```json
[
  {
    "id": "ex-0000",
    "split": "train",
    "text": "First gamma requires alpha; then sigma requires 87; finally مرحبا follows gamma. Note rare311 appears here. Extra: beta sigma 9787."
  },
  {
    "id": "ex-0001",
    "split": "train",
    "text": "Sequence 570: eta theta gamma; stable bright; likes 世界."
  },
  {
    "id": "ex-0002",
    "split": "train",
    "text": "The quick kappa transforms the quiet gamma."
  },
  {
    "id": "ex-0003",
    "split": "train",
    "text": "Rule 282: dense omega -> bright theta (282)."
  },
  {
    "id": "ex-0004",
    "split": "train",
    "text": "eta and beta precedes 767 omega tokens."
  },
  {
    "id": "ex-0480",
    "split": "val",
    "text": "First delta mentions eta; then epsilon mentions 108; finally naïve follows delta."
  },
  {
    "id": "ex-0481",
    "split": "val",
    "text": "The bright gamma precedes the slow beta. Note rare142 appears here."
  },
  {
    "id": "ex-0598",
    "split": "test",
    "text": "First beta likes omega; then epsilon likes 455; finally 世界 follows beta."
  },
  {
    "id": "ex-0599",
    "split": "test",
    "text": "Q385: does gamma transforms theta? A: yes, eta does."
  }
]
```
