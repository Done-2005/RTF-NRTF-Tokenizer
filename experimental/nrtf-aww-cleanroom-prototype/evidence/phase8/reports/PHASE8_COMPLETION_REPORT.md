# Phase 8 Completion Report

## Final status
`PHASE8_COMPLETE_BOTH_TOKENIZERS_VALIDATED`

## Scope
Bounded synthetic, real-model, dual-tokenizer validation using exact installed wheels in separate clean venvs. No RTF publication/authorization/canonicalization claim.

## Key evidence
- Protected hashes unchanged pre/post: original AWW `4195c8685e1e59fb70d21671db5a2b96fd80c7ed1a8bea417df257acea501e84`; frozen RTF `e1ffdb9bbf8e62897508259ba26e4df0806aafb70e196a3f1118698a30204b64`.
- Wheels: NRTF clean-room `ce475cd380e04beaf452455b0790f353ae75675678816135b0bdfc6232f98c17`; RTF frozen `e1ffdb9bbf8e62897508259ba26e4df0806aafb70e196a3f1118698a30204b64`.
- Dataset: `nrtf-phase8-synthetic-001` sha256 `2abe504bb94901d96b32f9554780fa4772c71f53ff8cd1ee36020050f26fb73b` counts {'total': 600, 'train': 480, 'val': 60, 'test': 60}.
- NRTF/AWW: test loss 2.806898, token acc 0.390654, perplexity 16.558468, checkpoint reload True.
- RTF atoms: test loss 0.900634, token acc 0.758406, perplexity 2.461163, checkpoint reload True.

## Defects / limitations
- P8-D01: initial RTF import used wrong module name `relational_token_framework` (RC 1); corrected to `import rtf` (resolved).
- P8-D02: workspace-root import can shadow `rtf` to source tree `<workspace>/rtf`; adapters assert site-packages and workflow ran with PYTHONPATH cleared from phase8 cwd (mitigated).
- P8-D03: torch 2.15 mask semantics caused NaN in initial TinyLM; fixed and rerun (resolved).
- P8-D04: first AWW run compared reload to best checkpoint but reported against final metrics; fixed to reload final checkpoint (resolved).
- P8-D05: report generator timed out while hashing large evidence tree including venv; manifests generated with venv excluded (resolved/mitigated).
- Tokenization units differ (word vs RTF atoms); loss/perplexity/accuracy are not cross-tokenizer comparable.
- Synthetic bounded run only; no real-corpus, production-readiness, semantic quality, tokenizer equivalence, original AWW equivalence, RTF release authorization, or legal-rights claim.

## Required artifacts
All required artifacts listed in the Phase 8 checklist are present under `evidence/phase8`, except environment venv contents are intentionally excluded from hash manifests due size; venv paths and install logs are included.
